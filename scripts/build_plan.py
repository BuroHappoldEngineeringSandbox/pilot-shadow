"""Turn map/map.json into the fleet build plan.

usage: build_plan.py <map.json> <plan.json> [map|installer]

The plan lists build steps, each a repo at the head the map evaluated with
one or more configurations and, per configuration, the main-solution projects
the solution builds (with their mapped configuration and platform).

map order: one step per repo, dependencies first, all its configurations.
installer order: the sequence the installer build uses, one step per manifest
entry: core, adapterCore, uiCore, dependencies, include, userInterfaces,
analytics, then altConfigs at their configurations, versioning, alphaIncludes
and alphaConfigs. A repo listed twice is built twice, as the installer does.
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


INSTALLER_SEQUENCE = (
    ("core.txt", False), ("adapterCore.txt", False), ("uiCore.txt", False), ("dependencies.txt", False),
    ("include.txt", False), ("userInterfaces.txt", False), ("analytics.txt", False), ("altConfigs.txt", True),
    ("versioning.txt", False), ("alphaIncludes.txt", False), ("alphaConfigs.txt", True),
)


def installer_sequence(lists):
    """[(repo, config)] in the installer's build order."""
    steps = []
    for name, with_config in INSTALLER_SEQUENCE:
        for entry in lists.get(name, []):
            if with_config:
                owner, repo, config = entry.split("/", 2)
                steps.append((f"{owner}/{repo}", config))
            else:
                steps.append((entry, "Release"))
    return steps


def make_plan(fleet_map, order="map"):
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
    if order == "installer":
        steps = [(r, [c]) for r, c in installer_sequence(fleet_map["installer"]["lists"]) if r in fleet_map["repos"]]
    else:
        steps = [(r, fleet_map["repos"][r].get("configs") or sorted(configs.get(r, ["Release"]),
                                                                    key=lambda c: (c != "Release", c)))
                 for r in fleet_map["order"]]
    repos = []
    for position, (repo, repo_configs) in enumerate(steps, 1):
        repos.append({
            "repo": repo, "module": repo.split("/", 1)[1], "position": position,
            "head": fleet_map["repos"][repo]["head"],
            "configs": [{"config": c, "projects": sorted(projects.get((repo, c), []), key=lambda p: p["project"])}
                        for c in repo_configs],
        })
    return {"installer": fleet_map["installer"], "order": order, "repos": repos,
            "watch": {"names": names, "packages": packages}}


def main(argv):
    if len(argv) not in (3, 4) or (len(argv) == 4 and argv[3] not in ("map", "installer")):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        plan = make_plan(json.load(handle), argv[3] if len(argv) == 4 else "map")
    with open(argv[2], "w", encoding="utf-8") as handle:
        json.dump(plan, handle, indent=1)
    print(f"{plan['order']} order: {len(plan['repos'])} steps, {sum(len(r['configs']) for r in plan['repos'])} builds; "
          f"watching {len(plan['watch']['names'])} names")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
