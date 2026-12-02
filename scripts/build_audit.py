"""Combine the map and a fleet build into map/build.json and map/audit.md.

usage: build_audit.py <map.json> <results.json> <out-dir> <run-url>

Runs in the publish job on validated data; executes no BHoM code. The build
sections answer, from the run's own records:
- per-repo results (pass, fail with first error, not attempted) and the
  exclusions the rule in pilot-plan section 2.2 proposes;
- whether each unresolved reference breaks the build or is unused;
- for each one-version finding, which copy ends up in ProgramData\\BHoM and what
  each consumer compiled against;
- whether declared-but-unused dependencies change the build order;
- predicted outputs (from the map) against what each repo wrote to Assemblies.
"""

import json
import os
import sys

from audit_report import render, table
from fleet_map import build_order, closure


def stem(name):
    base = name.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    return base[:-4].lower() if base.lower().endswith((".dll", ".exe", ".gha")) else base.lower()


def short(repo):
    return repo.split("/", 1)[1]


def repo_results(fleet_map, results):
    graph = {e["from"]: set() for e in fleet_map["edges"]}
    for e in fleet_map["edges"]:
        graph[e["from"]].add(e["to"])
    status = {m["repo"]: m["status"] for m in results["modules"]}
    rows, proposed = [], []
    for m in results["modules"]:
        upstream_failed = sorted(short(r) for r in closure(graph, m["repo"]) if status.get(r) != "pass")
        seconds = sum(c["restore"]["seconds"] + c["build"]["seconds"] for c in m.get("configs", []))
        error = m.get("first_error") or {}
        row = {"#": m["position"], "repo": m["module"], "result": m["status"],
               "configs": ", ".join(f"{c['config']}:{'ok' if c['restore']['exit_code'] == 0 and c['build']['exit_code'] == 0 else 'FAIL'}"
                                    for c in m.get("configs", [])),
               "minutes": round(seconds / 60, 1),
               "first error": (f"[{error['config']}, {error['stage']}] {error['error']}" if error else m.get("reason", "")),
               "failed upstream": ", ".join(upstream_failed)}
        rows.append(row)
        if m["status"] != "pass" and not upstream_failed:
            proposed.append({"repo": m["module"], "reason": "fails at a clean develop head with every upstream repo passing",
                             "first error": row["first error"]})
    return rows, proposed


def reference_records(results):
    """(module, config, project, entry) for every recorded resolved reference."""
    for m in results["modules"]:
        for c in m.get("configs", []):
            for project, res in c.get("resolution", {}).items():
                for entry in res.get("references", []):
                    yield m["module"], c["config"], project, entry


def unresolved_answers(fleet_map, results):
    by_module = {m["repo"]: m for m in results["modules"]}
    resolved = {(mod, cfg, proj, stem(e["name"])) for mod, cfg, proj, e in reference_records(results)}
    rows = []
    for item in fleet_map["checks"]["unresolved"]:
        module = by_module.get(item["repo"], {})
        config = next((c for c in module.get("configs", []) if c["config"] == item["config"]), None)
        if config is None:
            rows.append({"repo": short(item["repo"]), "config": item["config"], "reference": item["reference"],
                         "answer": "not built"})
            continue
        name = item["reference"].lower()
        warned = [w for w in config["build"]["reference_warnings"] if name in w.lower()]
        found = (module["module"], item["config"], item["project"], name) in resolved
        ok = config["restore"]["exit_code"] == 0 and config["build"]["exit_code"] == 0
        if found:
            answer = "resolved on the runner"
        elif ok:
            answer = "build passes without it" + (", MSB3245 warning" if warned else ", no warning recorded") + ": unused or stale"
        else:
            answer = f"build fails: {config['build']['first_error']}"
        rows.append({"repo": short(item["repo"]), "project": item["project"], "config": item["config"],
                     "reference": item["reference"], "answer": answer})
    return rows


def writers(results):
    """path -> [(position, module, config)] of every build that added or changed it, in order."""
    out = {}
    for m in results["modules"]:
        for c in m.get("configs", []):
            for path in c["programdata"]["added"] + c["programdata"]["changed"]:
                out.setdefault(path, []).append((m["position"], m["module"], c["config"]))
    return out


def one_version_answers(fleet_map, results):
    checks = fleet_map["checks"]
    names = set()
    for item in checks["one_version_committed_dlls"]:
        names.add(stem(item["dll"]))
    for item in checks["hint_paths_filled_by_restore"]:
        names.add(stem(item["reference"]))
    for item in checks["one_version_packages"]:
        names.add(item["package"].lower())
    final = results["programdata_final"]
    who = writers(results)
    sources = {}
    for m in results["modules"]:
        for dll in m.get("committed_dlls", []):
            sources.setdefault(dll["sha256"], set()).add(f"committed {m['module']}/{dll['path']}")
    packages = {item["package"].lower() for item in checks["one_version_packages"]}
    consumers = {}
    for module, config, project, entry in reference_records(results):
        key = stem(entry["name"])
        package = next((p for p in packages if f"\\{p}\\" in entry["path"].lower()), None)
        if package:
            names.add(key)
        if key in names:
            consumers.setdefault(key, []).append({"repo": module, "config": config, "project": project,
                                                  "compiled against": entry["path"], "kind": entry["kind"],
                                                  "sha256": (entry["sha256"] or "")[:12]})
            if entry["sha256"] and entry["kind"] != "programdata":
                sources.setdefault(entry["sha256"], set()).add(entry["path"])
    sections = []
    for name in sorted(names):
        copies = [{"programdata path": p, "sha256": h[:12],
                   "written by (in order)": "; ".join(f"{w[1]} {w[2]}" for w in who.get(p, [])) or "not written",
                   "matches": "; ".join(sorted(sources.get(h, []))) or "no recorded source"}
                  for p, h in sorted(final.items()) if stem(p) == name]
        sections.append({"name": name, "final_copies": copies,
                         "consumers": sorted(consumers.get(name, []), key=lambda c: (c["repo"], c["project"], c["config"]))})
    package_rows = []
    for m in results["modules"]:
        for c in m.get("configs", []):
            for project, packages in c.get("packages", {}).items():
                for package, version in sorted(packages.items()):
                    package_rows.append({"package": package, "repo": m["module"], "project": project,
                                         "config": c["config"], "restored version": version})
    package_rows.sort(key=lambda r: (r["package"].lower(), r["repo"], r["project"], r["config"]))
    return sections, package_rows


def overwritten_files(results):
    """ProgramData files written with different content by more than one build, last writer wins."""
    hashes = {}
    for m in results["modules"]:
        for c in m.get("configs", []):
            for path, digest in c["programdata"]["hashes"].items():
                hashes.setdefault(path, []).append((m["module"], c["config"], digest))
    final = results["programdata_final"]
    rows = []
    for path, writes in sorted(hashes.items()):
        if len({d for _, _, d in writes}) > 1:
            same_repo = len({w[0] for w in writes}) == 1
            rows.append({"programdata path": path,
                         "writes, in order": "; ".join(f"{w[0]} {w[1]} {w[2][:12]}" for w in writes),
                         "final": (final.get(path) or "removed")[:12],
                         "kind": "configurations of one repo" if same_repo else "different repos"})
    return rows


def declared_unused_answers(fleet_map, results):
    order = fleet_map["order"]
    position = {r: i for i, r in enumerate(order, 1)}
    status = {m["repo"]: m["status"] for m in results["modules"]}
    rows = []
    for item in fleet_map["checks"]["declared_but_unused"]:
        x, y = item["repo"], item["declares"]
        before = position[y] < position[x]
        rows.append({"repo": short(x), "declares": short(y), "positions": f"{position[x]} and {position[y]}",
                     "effect on map order": "none, already built first" if before else f"{short(x)} is built before {short(y)}",
                     f"{short(x)} result": status.get(x)})
    graph = {r: set() for r in order}
    for e in fleet_map["edges"]:
        graph[e["from"]].add(e["to"])
    with_declared = {r: set(graph[r]) for r in order}
    for item in fleet_map["checks"]["declared_but_unused"]:
        with_declared[item["repo"]].add(item["declares"])
    alternative = build_order(set(order), with_declared)
    moved = [{"repo": short(r), "map order": position[r], "with declarations": alternative.index(r) + 1}
             for r in order if alternative.index(r) + 1 != position[r]]
    return rows, moved


def predicted_against_actual(fleet_map, results):
    predicted = {}
    for row in fleet_map["projects"]:
        if row["in_main_solution"] and row["built"]:
            predicted.setdefault(row["repo"], set()).add(row["assembly"].lower())
    rows = []
    for m in results["modules"]:
        if m["status"] == "not_attempted":
            continue
        anywhere, assemblies = set(), set()
        for c in m.get("configs", []):
            for path in c["programdata"]["added"] + c["programdata"]["changed"]:
                if path.lower().endswith((".dll", ".exe", ".gha")):
                    anywhere.add(stem(path))
                    if path.lower().startswith("assemblies/") and path.lower().endswith(".dll"):
                        assemblies.add(stem(path))
        expected = predicted.get(m["repo"], set())
        missing, extra = sorted(expected - anywhere), sorted(assemblies - expected)
        if missing or extra:
            rows.append({"repo": m["module"], "result": m["status"], "predicted, not written": missing,
                         "written, not predicted": extra})
    return rows


def analyse(fleet_map, results):
    rows, proposed = repo_results(fleet_map, results)
    one_version, packages = one_version_answers(fleet_map, results)
    declared, moved = declared_unused_answers(fleet_map, results)
    return {"repo_results": rows, "proposed_exclusions": proposed,
            "unresolved": unresolved_answers(fleet_map, results),
            "one_version": one_version, "package_versions": packages,
            "overwritten": overwritten_files(results),
            "declared_unused": declared, "order_with_declarations": moved,
            "predicted_against_actual": predicted_against_actual(fleet_map, results)}


def render_build(analysis, results, run_url):
    counts = {}
    for row in analysis["repo_results"]:
        counts[row["result"]] = counts.get(row["result"], 0) + 1
    minutes = round(sum(r["minutes"] for r in analysis["repo_results"]), 1)
    out = ["", "# Fleet build", "",
           f"Run: {run_url}. {results['started_at']} to {results['finished_at']}. Runner {results['runner']['image'].strip()}, "
           f"MSBuild {results['runner']['msbuild']}, {results['runner']['nuget']}. "
           "Each repo in map order at the head the map evaluated; per configuration `nuget restore` then MSBuild on the main "
           "solution, as the installer does.",
           "", "Results: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + f". Restore and build time {minutes} min.",
           "", "## Per-repo results", "", table(analysis["repo_results"]),
           "## Proposed exclusions", "",
           "Rule (plan section 2.2): a repo that fails at a clean develop head while every repo it depends on passes cannot build "
           "on a hosted runner, and is listed and excluded rather than counted as a failure. Failures with a failed upstream repo "
           "are not proposed: the upstream failure comes first.", "", table(analysis["proposed_exclusions"]),
           "## Unresolved references on the runner", "", table(analysis["unresolved"]),
           "## One-version findings after the full build", "",
           "Final copies are what `C:\\ProgramData\\BHoM` holds after the last repo. Consumers are the files each project "
           "compiled against, resolved before its build.", ""]
    for section in analysis["one_version"]:
        out += [f"### {section['name']}", "", "Final copies:", "", table(section["final_copies"]),
                "Compiled against:", "", table(section["consumers"])]
    out += ["### Package versions restored", "",
            "A meta-package such as Microsoft.Windows.Compatibility brings its DLLs through dependency packages, so it is "
            "not traced by name above; any collision it causes in ProgramData appears in the next section.", "",
            table(analysis["package_versions"]),
            "## ProgramData files overwritten during the build", "",
            "Written with different content by more than one build; the installer ships the last. Not predictable from "
            "the map: most are third-party copies that come from transitive packages.", "",
            table(analysis["overwritten"]),
            "## Declared but not reached: effect on build order", "", table(analysis["declared_unused"]),
            "Positions that change if the declarations are added as edges:", "", table(analysis["order_with_declarations"]),
            "## Predicted against actual", "",
            "Assemblies each repo's main solution should produce (map) against what its build wrote. \"Predicted, not "
            "written\" means no file of that name (.dll, .exe or .gha) was written anywhere under `ProgramData\\BHoM`. "
            "\"Written, not predicted\" lists DLLs written to `Assemblies` that no project of that repo produces, mostly "
            "third-party copies. Repos that match exactly are not listed.", "",
            table(analysis["predicted_against_actual"])]
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    if len(argv) != 5:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        fleet_map = json.load(handle)
    with open(argv[2], encoding="utf-8") as handle:
        results = json.load(handle)
    analysis = analyse(fleet_map, results)
    os.makedirs(argv[3], exist_ok=True)
    with open(os.path.join(argv[3], "build.json"), "w", encoding="utf-8") as handle:
        json.dump({"run": argv[4], "analysis": analysis, "results": results}, handle, indent=1, sort_keys=True)
    with open(os.path.join(argv[3], "audit.md"), "w", encoding="utf-8") as handle:
        handle.write(render(fleet_map) + render_build(analysis, results, argv[4]))
    print(json.dumps({k: len(v) for k, v in analysis.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
