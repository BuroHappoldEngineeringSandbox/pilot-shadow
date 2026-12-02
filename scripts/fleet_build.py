"""Build the fleet in plan order on a Windows runner and record what happened.

usage: fleet_build.py <plan.json> <clones-dir> <out-dir> [<map.json>]

With a map, it is copied into results.json so the publish job can use the
map evaluated at the same heads.

Runs BHoM code: use only in a job with contents: read. Writes
<out-dir>/results.json, the only output handed on.

For each repo in plan order and each of its configurations, as the installer
does: nuget restore <Repo>.sln, then MSBuild <Repo>.sln -p:Configuration=<c>.
After each build, each solution project's assembly references are resolved
(ResolveAssemblyReferences, project references not built) so the record shows
the exact files it compiles against, with ProgramData hashes taken from before
the build. ProgramData\\BHoM is hashed
before and after each build. A repo failing is a result, not an error: the
script exits non-zero only if the harness itself breaks.
"""

import datetime
import hashlib
import json
import ntpath
import os
import re
import shutil
import subprocess
import sys
import time

PROGRAMDATA = r"C:\ProgramData\BHoM"
REFERENCE_WARNINGS = re.compile(r"\b(MSB3245|MSB3243|MSB3246|MSB3247|MSB3270|MSB3274|MSB3275|MSB3277|NU1603|NU1605|NU1701)\b")
BUILD_TIMEOUT = 45 * 60
LIST_CAP = 40


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def run(args, cwd=None, timeout=BUILD_TIMEOUT):
    started = time.monotonic()
    try:
        result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", timeout=timeout)
        code, out = result.returncode, result.stdout + result.stderr
    except subprocess.TimeoutExpired as error:
        code, out = "timeout", (error.stdout or "") if isinstance(error.stdout, str) else ""
    return code, out, round(time.monotonic() - started, 1)


def find_msbuild():
    vswhere = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                           "Microsoft Visual Studio", "Installer", "vswhere.exe")
    code, out, _ = run([vswhere, "-latest", "-requires", "Microsoft.Component.MSBuild",
                        "-find", r"MSBuild\**\Bin\MSBuild.exe"], timeout=120)
    paths = [line.strip() for line in out.splitlines() if line.strip().lower().endswith("msbuild.exe")]
    if code != 0 or not paths:
        raise RuntimeError("MSBuild not located via vswhere")
    return paths[0]


class Hasher:
    """sha256 with a cache keyed on path, size and mtime."""

    def __init__(self):
        self.cache = {}

    def __call__(self, path):
        stat = os.stat(path)
        key = (os.path.normcase(path), stat.st_size, stat.st_mtime_ns)
        if key not in self.cache:
            digest = hashlib.sha256()
            with open(path, "rb") as handle:
                for block in iter(lambda: handle.read(1 << 20), b""):
                    digest.update(block)
            self.cache[key] = digest.hexdigest()
        return self.cache[key]


def snapshot(root, hasher):
    files = {}
    if not os.path.isdir(root):
        return files
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace("\\", "/")
            files[rel] = {"sha256": hasher(path), "size": os.path.getsize(path)}
    return files


def diff(before, after):
    return {
        "added": sorted(p for p in after if p not in before),
        "changed": sorted(p for p in after if p in before and after[p]["sha256"] != before[p]["sha256"]),
        "removed": sorted(p for p in before if p not in after),
    }


def first_error(log_text, clone_root):
    lines = [l.strip() for l in log_text.splitlines() if l.strip()]
    errors = [l for l in lines if re.search(r"\berror\b", l, re.I)] or lines
    if not errors:
        return None, 0
    return relative_paths(errors[0], clone_root)[:600], len(set(errors))


def relative_paths(text, clone_root):
    return text.replace(clone_root + "\\", "").replace(clone_root, "")


def read_log(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def solution_properties(repo_dir, module):
    return {"SolutionDir": repo_dir + os.sep, "SolutionName": module, "SolutionFileName": f"{module}.sln",
            "SolutionPath": os.path.join(repo_dir, f"{module}.sln"), "SolutionExt": ".sln"}


def classify_path(path):
    lowered = path.lower().replace("/", "\\")
    if lowered.startswith(PROGRAMDATA.lower() + "\\"):
        return "programdata"
    if "\\.nuget\\packages\\" in lowered:
        return "nuget_cache"
    if "\\packages\\" in lowered:
        return "packages_folder"
    if "reference assemblies" in lowered or "\\dotnet\\packs\\" in lowered or "\\microsoft.net\\" in lowered:
        return "framework"
    return "other"


def is_watched(path, watch):
    stem = ntpath.splitext(ntpath.basename(path))[0].lower()
    lowered = path.lower()
    return stem in watch["names_lower"] or any(f"\\{p}\\" in lowered for p in watch["packages_lower"])


def parse_items(out, name):
    """Items from MSBuild's -getItem JSON, which may be followed by warnings or errors."""
    data, _ = json.JSONDecoder().raw_decode(out, out.index("{"))
    return data["Items"].get(name, [])


def resolve_references(msbuild, repo_dir, module, project, hasher, watch, before):
    """Files the project compiles against, for ProgramData and watched names.

    Queried after the build, because some repos restore per configuration inside
    their own build. A ProgramData file is hashed from the snapshot taken before
    the build, which is what the compiler saw; one this build itself changed is
    flagged.
    """
    path = os.path.join(repo_dir, project["project"])
    props = dict(solution_properties(repo_dir, module), Configuration=project["config"],
                 Platform=project["platform"].replace("Any CPU", "AnyCPU"), BuildProjectReferences="false")
    args = [msbuild, path, "-nologo", "-t:ResolveAssemblyReferences", "-getItem:ReferencePath"]
    args += [f"-p:{k}={v}" for k, v in props.items()]
    code, out, seconds = run(args, timeout=600)
    try:
        items = parse_items(out, "ReferencePath")
    except (ValueError, KeyError):
        return {"ok": False, "exit_code": code, "seconds": seconds,
                "output_tail": relative_paths("\n".join(out.strip().splitlines()[-4:]), os.path.dirname(repo_dir))}
    recorded, counts = [], {}
    for item in items:
        full = item.get("FullPath") or item.get("Identity")
        kind = classify_path(full)
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "programdata" or is_watched(full, watch):
            entry = {"name": ntpath.basename(full), "kind": kind, "path": relative_paths(full, os.path.dirname(repo_dir))}
            if kind == "programdata":
                rel = full[len(PROGRAMDATA) + 1:].replace("\\", "/")
                entry["sha256"] = (before.get(rel) or {}).get("sha256")
                entry["changed_by_this_build"] = rel not in before or before[rel]["sha256"] != state_hash(full, hasher)
            else:
                entry["sha256"] = hasher(full) if os.path.isfile(full) else None
            recorded.append(entry)
    return {"ok": code == 0, "exit_code": code, "seconds": seconds, "counts": counts, "references": recorded}


def state_hash(path, hasher):
    return hasher(path) if os.path.isfile(path) else None


def watched_packages(repo_dir, project, watch):
    obj = os.path.join(repo_dir, os.path.dirname(project["project"]), "obj")
    candidates = [os.path.join(obj, project["config"], "project.assets.json"), os.path.join(obj, "project.assets.json")]
    assets = next((c for c in candidates if os.path.isfile(c)), None)
    if assets is None:
        return None
    with open(assets, encoding="utf-8-sig") as handle:
        libraries = json.load(handle).get("libraries", {})
    found = {}
    for key in libraries:
        name, _, version = key.partition("/")
        if name.lower() in watch["packages_lower"]:
            found[name] = version
    return found


def committed_dlls(repo_dir, hasher):
    out = subprocess.run(["git", "-C", repo_dir, "ls-files"], capture_output=True, text=True, encoding="utf-8").stdout
    return [{"path": p, "sha256": hasher(os.path.join(repo_dir, p))}
            for p in out.splitlines() if p.lower().endswith(".dll") and os.path.isfile(os.path.join(repo_dir, p))]


def build_repo(entry, clones, msbuild, nuget, hasher, watch, state, logs):
    module = entry["module"]
    repo_dir = os.path.join(clones, module)
    clone_root = clones
    record = {"module": module, "repo": entry["repo"], "position": entry["position"],
              "planned_head": entry["head"], "configs": []}
    sln = os.path.join(repo_dir, f"{module}.sln")
    if not os.path.isfile(sln):
        record.update(status="not_attempted", reason="clone or main solution missing")
        return record
    head = subprocess.run(["git", "-C", repo_dir, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    record["head"] = head
    record["committed_dlls"] = committed_dlls(repo_dir, hasher)
    for config_entry in entry["configs"]:
        config = config_entry["config"]
        result = {"config": config, "started_at": now()}
        code, out, seconds = run([nuget, "restore", sln, "-Verbosity", "quiet", "-NonInteractive"])
        result["restore"] = {"exit_code": code, "seconds": seconds}
        if code != 0:
            result["restore"]["output_tail"] = relative_paths("\n".join(out.strip().splitlines()[-6:]), clone_root)[:1500]
        error_log = os.path.join(logs, f"{module}-{config}-errors.log")
        warning_log = os.path.join(logs, f"{module}-{config}-warnings.log")
        code, out, seconds = run([msbuild, sln, "-nologo", "-verbosity:minimal", f"-p:Configuration={config}",
                                  f"-flp1:logfile={error_log};errorsonly", f"-flp2:logfile={warning_log};warningsonly"])
        error, error_count = first_error(read_log(error_log), clone_root) if code != 0 else (None, 0)
        if code != 0 and not error:
            error = relative_paths("\n".join(out.strip().splitlines()[-3:]), clone_root)[:600]
        warnings = sorted({relative_paths(l.strip(), clone_root)[:400] for l in read_log(warning_log).splitlines()
                           if REFERENCE_WARNINGS.search(l)})
        result["build"] = {"exit_code": code, "seconds": seconds, "first_error": error, "error_count": error_count,
                           "reference_warnings": warnings[:LIST_CAP], "reference_warning_count": len(warnings)}
        result["resolution"] = {}
        result["packages"] = {}
        for project in config_entry["projects"]:
            result["resolution"][project["project"]] = resolve_references(msbuild, repo_dir, module, project, hasher,
                                                                          watch, state["programdata"])
            packages = watched_packages(repo_dir, project, watch)
            if packages:
                result["packages"][project["project"]] = packages
        after = snapshot(PROGRAMDATA, hasher)
        result["programdata"] = diff(state["programdata"], after)
        result["programdata"]["hashes"] = {p: after[p]["sha256"] for p in
                                           result["programdata"]["added"] + result["programdata"]["changed"]}
        state["programdata"] = after
        result["finished_at"] = now()
        record["configs"].append(result)
    failed = [c for c in record["configs"] if c["restore"]["exit_code"] != 0 or c["build"]["exit_code"] != 0]
    record["status"] = "fail" if failed else "pass"
    if failed:
        first = failed[0]
        record["first_error"] = {"config": first["config"],
                                 "stage": "restore" if first["restore"]["exit_code"] != 0 else "build",
                                 "error": first["build"]["first_error"] or first["restore"].get("output_tail")}
    return record


def main(argv):
    if len(argv) not in (4, 5):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        plan = json.load(handle)
    clones, out_dir = os.path.abspath(argv[2]), argv[3]
    os.makedirs(out_dir, exist_ok=True)
    logs = os.path.join(os.path.dirname(os.path.abspath(out_dir)), "build-logs")
    os.makedirs(logs, exist_ok=True)
    msbuild, nuget = find_msbuild(), shutil.which("nuget") or shutil.which("nuget.exe")
    if not nuget:
        raise RuntimeError("nuget.exe not on PATH")
    watch = dict(plan["watch"], names_lower={n.lower() for n in plan["watch"]["names"]},
                 packages_lower={p.lower() for p in plan["watch"]["packages"]})
    hasher = Hasher()
    started = now()
    state = {"programdata": snapshot(PROGRAMDATA, hasher)}
    initial = sorted(state["programdata"])
    modules = []
    for entry in plan["repos"]:
        print(f"::group::{entry['position']}. {entry['module']}", flush=True)
        record = build_repo(entry, clones, msbuild, nuget, hasher, watch, state, logs)
        print(json.dumps({k: record.get(k) for k in ("module", "status", "first_error")}), flush=True)
        print("::endgroup::", flush=True)
        modules.append(record)
    results = {
        "modules": modules,
        "started_at": started, "finished_at": now(),
        "installer": plan["installer"], "watch": plan["watch"],
        "runner": {"msbuild": run([msbuild, "-version", "-nologo"], timeout=120)[1].strip().splitlines()[-1],
                   "nuget": run([nuget, "help"], timeout=120)[1].strip().splitlines()[0][:120],
                   "image": os.environ.get("ImageOS", "") + " " + os.environ.get("ImageVersion", "")},
        "programdata_initial": initial,
        "programdata_final": {p: v["sha256"] for p, v in state["programdata"].items()},
        "order": plan.get("order", "map"),
    }
    if len(argv) == 5:
        with open(argv[4], encoding="utf-8") as handle:
            results["map"] = json.load(handle)
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=1)
    counts = {}
    for m in modules:
        counts[m["status"]] = counts.get(m["status"], 0) + 1
    print(f"results: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
