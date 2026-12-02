"""Turn map/map.json into the fleet build plan.

usage: build_plan.py <map.json> <plan.json>

The plan lists repos in map order, each at the head the map evaluated, with
its installer configurations and, per configuration, the main-solution
projects the solution builds (with their mapped configuration and platform).
It also carries the watch list: names whose resolution the build records,
taken from the map's unresolved, one-version and restore-filled findings.
"""

import json
import sys


def watch_list(checks):
    names, packages = set(), set()
    for item in checks["unresolved"]:
        names.add(item["reference"])
    for item in checks["hint_paths_filled_by_restore"]:
        names.add(item["reference"])
    for item in checks["one_version_committed_dlls"]:
        names.add(item["dll"][:-4] if item["dll"].lower().endswith(".dll") else item["dll"])
    for item in checks["one_version_packages"]:
        packages.add(item["package"])
        names.add(item["package"])
    return sorted(names, key=str.lower), sorted(packages, key=str.lower)


def make_plan(fleet_map):
    projects = {}
    configs = {}
    for row in fleet_map["projects"]:
        configs.setdefault(row["repo"], [])
        if row["config"] not in configs[row["repo"]]:
            configs[row["repo"]].append(row["config"])
        if row["in_main_solution"] and row["built"]:
            projects.setdefault((row["repo"], row["config"]), []).append({
                "project": row["project"], "assembly": row["assembly"], "output_type": row["output_type"],
                "config": row["project_config"], "platform": (row.get("project_platform") or "Any CPU"),
                "sdk_style": row["sdk_style"]})
    names, packages = watch_list(fleet_map["checks"])
    repos = []
    for position, repo in enumerate(fleet_map["order"], 1):
        repo_configs = fleet_map["repos"][repo].get("configs") or sorted(configs.get(repo, ["Release"]),
                                                                         key=lambda c: (c != "Release", c))
        repos.append({
            "repo": repo, "module": repo.split("/", 1)[1], "position": position,
            "head": fleet_map["repos"][repo]["head"],
            "configs": [{"config": c, "projects": sorted(projects.get((repo, c), []), key=lambda p: p["project"])}
                        for c in repo_configs],
        })
    return {"installer": fleet_map["installer"], "repos": repos,
            "watch": {"names": names, "packages": packages}}


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        plan = make_plan(json.load(handle))
    with open(argv[2], "w", encoding="utf-8") as handle:
        json.dump(plan, handle, indent=1)
    print(f"{len(plan['repos'])} repos, {sum(len(r['configs']) for r in plan['repos'])} builds; "
          f"watching {len(plan['watch']['names'])} names")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
