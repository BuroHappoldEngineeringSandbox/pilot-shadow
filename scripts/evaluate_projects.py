"""Evaluate every project in the fleet's clones with MSBuild, without building.

usage: evaluate_projects.py <fleet.json> <clones-dir> <out.json> <msbuild-exe> [<jobs>]

<clones-dir>/<Repo> must hold a checkout of each repo in fleet.json. For each
repo this records the head, dependencies.txt, the main solution <Repo>.sln with
its configuration mapping, every .csproj, and committed DLLs with blob hashes.

Projects in the main solution are evaluated once per installer configuration,
using the project configuration and platform the solution maps it to, with the
Solution* properties a solution build would set. Other projects are evaluated
under Release only. A failed evaluation is recorded with its output, never
skipped. dependencies.txt of repos outside the fleet is fetched from GitHub
(needs GH_TOKEN) so the declared closure is complete.
"""

import base64
import concurrent.futures
import json
import os
import re
import subprocess
import sys

from github_api import ApiError, request

PROPERTIES = ("AssemblyName", "TargetFramework", "TargetFrameworks", "TargetFrameworkVersion",
              "OutputType", "OutputPath", "UsingMicrosoftNETSdk")
ITEMS = ("Reference", "ProjectReference", "PackageReference")
# NuGetPackageRoot is empty until a restore writes nuget.g.props; a placeholder keeps
# package-root HintPaths recognisable instead of collapsing to a relative path.
NUGET_ROOT_PLACEHOLDER = "C:\\__nuget_package_root__\\"
PROJECT_LINE = re.compile(r'^Project\("\{[^}]+\}"\)\s*=\s*"([^"]*)",\s*"([^"]+)",\s*"\{([0-9A-Fa-f-]+)\}"')
MAPPING_LINE = re.compile(r'^\{([0-9A-Fa-f-]+)\}\.([^|]+)\|([^.]+(?:\.[^.]+)*?)\.(ActiveCfg|Build\.0)\s*=\s*([^|]+)\|(.+)$')
PLATFORM_LINE = re.compile(r'^([^|=]+)\|([^=]+?)\s*=')


def parse_solution(path):
    """Projects, solution configurations and the per-project mapping of a .sln."""
    projects, solution_configs, mapping = [], [], {}
    section = None
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        for raw in handle:
            line = raw.strip()
            match = PROJECT_LINE.match(line)
            if match and match.group(2).lower().endswith(".csproj"):
                projects.append({"name": match.group(1), "path": match.group(2).replace("\\", "/"),
                                 "guid": match.group(3).upper()})
                continue
            if line.startswith("GlobalSection("):
                section = line[len("GlobalSection("):].split(")", 1)[0]
                continue
            if line == "EndGlobalSection":
                section = None
                continue
            if section == "SolutionConfigurationPlatforms":
                match = PLATFORM_LINE.match(line)
                if match:
                    solution_configs.append((match.group(1).strip(), match.group(2).strip()))
            elif section == "ProjectConfigurationPlatforms":
                match = MAPPING_LINE.match(line)
                if match:
                    guid, config, platform, kind, project_config, project_platform = match.groups()
                    entry = mapping.setdefault((guid.upper(), config.strip(), platform.strip()), {"build": False})
                    if kind == "ActiveCfg":
                        entry["config"] = project_config.strip()
                        entry["platform"] = project_platform.strip()
                    else:
                        entry["build"] = True
    return projects, solution_configs, mapping


def solution_platform(solution_configs, config):
    """The platform a command-line build of <config> picks: Any CPU if offered, else the first [A]."""
    platforms = [p for c, p in solution_configs if c == config]
    if not platforms:
        return None
    return "Any CPU" if "Any CPU" in platforms else platforms[0]


def git(repo_dir, *args):
    return subprocess.run(["git", "-C", repo_dir, *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def committed_dlls(repo_dir):
    dlls = []
    for line in git(repo_dir, "ls-files", "-s").splitlines():
        meta, path = line.split("\t", 1)
        if path.lower().endswith(".dll"):
            dlls.append({"path": path, "name": os.path.basename(path), "blob": meta.split()[1]})
    return dlls


def read_dependencies(text):
    deps = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            deps.append(line)
    return deps


def resolve(project_path, path):
    return os.path.normpath(os.path.join(os.path.dirname(project_path), path))


def evaluate(msbuild, project_path, properties, repo_dir):
    args = [msbuild, project_path, "-nologo"]
    args += [f"-p:{k}={v}" for k, v in dict(properties, NuGetPackageRoot=NUGET_ROOT_PLACEHOLDER).items()]
    args += [f"-getProperty:{p}" for p in PROPERTIES]
    args += [f"-getItem:{i}" for i in ITEMS]
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(result.stdout)
    except ValueError:
        tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
        return {"ok": False, "exit_code": result.returncode, "output_tail": tail}
    items = data.get("Items", {})
    return {
        "ok": result.returncode == 0,
        "exit_code": result.returncode,
        "properties": data.get("Properties", {}),
        "references": [
            {"include": i["Identity"], "hint_path": i.get("HintPath") or None, "private": i.get("Private") or None,
             "hint_exists": os.path.isfile(resolve(project_path, i["HintPath"])) if i.get("HintPath") else None}
            for i in items.get("Reference", [])
        ],
        "project_references": [
            dict({"include": i["Identity"]}, **locate(resolve(project_path, i["Identity"]), repo_dir))
            for i in items.get("ProjectReference", [])
        ],
        "package_references": [
            {"id": i["Identity"], "version": i.get("Version") or None}
            for i in items.get("PackageReference", [])
            if (i.get("IsImplicitlyDefined") or "").lower() != "true"
        ],
    }


def locate(path, repo_dir):
    """Where a referenced file sits: inside this repo, or under which sibling clone."""
    relative = os.path.relpath(path, repo_dir)
    if not relative.startswith(".."):
        return {"repo_path": relative.replace("\\", "/"), "other_clone": None, "exists": os.path.isfile(path)}
    clones_relative = os.path.relpath(path, os.path.dirname(repo_dir))
    first = clones_relative.replace("\\", "/").split("/", 1)[0]
    return {"repo_path": None, "other_clone": None if first == ".." else first, "exists": os.path.isfile(path)}


def plan_repo(clones, repo, configs):
    name = repo.split("/", 1)[1]
    repo_dir = os.path.join(clones, name)
    record = {"head": git(repo_dir, "rev-parse", "HEAD").strip(), "dependencies": [], "configs": list(configs),
              "committed_dlls": committed_dlls(repo_dir), "solution": None, "projects": {},
              "problems": []}
    dep_file = os.path.join(repo_dir, "dependencies.txt")
    if os.path.isfile(dep_file):
        with open(dep_file, encoding="utf-8-sig") as handle:
            record["dependencies"] = read_dependencies(handle.read())

    jobs = []
    sln = os.path.join(repo_dir, f"{name}.sln")
    in_solution = {}
    if os.path.isfile(sln):
        projects, solution_configs, mapping = parse_solution(sln)
        record["solution"] = {"path": f"{name}.sln", "configurations": sorted({c for c, _ in solution_configs})}
        solution_props = {"SolutionDir": repo_dir + os.sep, "SolutionName": name, "SolutionFileName": f"{name}.sln",
                          "SolutionPath": sln, "SolutionExt": ".sln"}
        for project in projects:
            rel = os.path.normpath(project["path"]).replace("\\", "/")
            in_solution[rel.lower()] = project
        for config in configs:
            platform = solution_platform(solution_configs, config)
            if platform is None:
                record["problems"].append(f"installer configuration {config} is not in {name}.sln")
                continue
            for project in projects:
                rel = os.path.normpath(project["path"]).replace("\\", "/")
                entry = mapping.get((project["guid"], config, platform))
                proj = record["projects"].setdefault(rel, {"in_main_solution": True, "evaluations": {}})
                if entry is None or "config" not in entry:
                    proj["evaluations"][config] = {"ok": False, "skipped": "no mapping in the solution"}
                    continue
                props = dict(solution_props, Configuration=entry["config"],
                             Platform=entry["platform"].replace("Any CPU", "AnyCPU"))
                proj["evaluations"][config] = {"solution_platform": platform, "project_config": entry["config"],
                                               "project_platform": entry["platform"], "built": entry["build"]}
                jobs.append((rel, config, os.path.join(repo_dir, rel), props, repo_dir))
    else:
        record["problems"].append(f"main solution {name}.sln missing")

    for dirpath, dirnames, filenames in os.walk(repo_dir):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for filename in filenames:
            if not filename.lower().endswith(".csproj"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, filename), repo_dir).replace("\\", "/")
            if rel.lower() in in_solution:
                continue
            record["projects"][rel] = {"in_main_solution": False, "evaluations": {"Release": {}}}
            jobs.append((rel, "Release", os.path.join(repo_dir, rel), {"Configuration": "Release"}, repo_dir))
    for rel in record["projects"]:
        if record["projects"][rel]["in_main_solution"] and not os.path.isfile(os.path.join(repo_dir, rel)):
            record["problems"].append(f"{name}.sln lists a missing project: {rel}")
    return record, [job for job in jobs if os.path.isfile(job[2])]


def fetch_outside_dependencies(fleet_repos, records):
    known = set(fleet_repos)
    pending = sorted({d for r in records.values() for d in r["dependencies"]} - known)
    outside = {}
    while pending:
        repo = pending.pop()
        if repo in outside:
            continue
        try:
            data = request("GET", f"repos/{repo}/contents/dependencies.txt")
            deps = read_dependencies(base64.b64decode(data["content"]).decode("utf-8-sig"))
            outside[repo] = {"dependencies": deps}
        except ApiError as error:
            outside[repo] = {"dependencies": [], "error": f"HTTP {error.status}"}
            deps = []
        pending.extend(d for d in deps if d not in known and d not in outside)
    return outside


def main(argv):
    if len(argv) not in (5, 6):
        print(__doc__, file=sys.stderr)
        return 2
    fleet_path, clones, out_path, msbuild = argv[1:5]
    workers = int(argv[5]) if len(argv) == 6 else os.cpu_count() or 4
    with open(fleet_path, encoding="utf-8") as handle:
        fleet = json.load(handle)

    records, jobs = {}, []
    for repo in fleet["repos"]:
        record, repo_jobs = plan_repo(clones, repo, fleet["configs"][repo])
        records[repo] = record
        jobs.extend((repo, *job) for job in repo_jobs)
    print(f"{len(jobs)} evaluations across {sum(len(r['projects']) for r in records.values())} projects")

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(evaluate, msbuild, path, props, repo_dir): (repo, rel, config)
                   for repo, rel, config, path, props, repo_dir in jobs}
        for future in concurrent.futures.as_completed(futures):
            repo, rel, config = futures[future]
            records[repo]["projects"][rel]["evaluations"][config].update(future.result())

    output = {"installer": fleet["installer"], "repos": records,
              "outside_dependencies": fetch_outside_dependencies(fleet["repos"], records),
              "msbuild": subprocess.run([msbuild, "-version", "-nologo"], capture_output=True,
                                        text=True).stdout.strip().splitlines()[-1]}
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(output, handle, indent=1, sort_keys=True)
    failed = sum(1 for r in records.values() for p in r["projects"].values()
                 for e in p["evaluations"].values() if not e.get("ok"))
    print(f"wrote {out_path}; {failed} evaluations not ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
