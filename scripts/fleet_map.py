"""Build the pre-build dependency map and run its checks.

usage: fleet_map.py <evaluation.json> <out-dir>

Reads evaluate_projects.py output and writes <out-dir>/map.json and
<out-dir>/audit.md. Producers are projects in a repo's main solution that the
solution builds in an installer configuration. A consumer edge X -> Y is a
reference from X into ProgramData\\BHoM\\Assemblies to an assembly Y produces,
or a ProjectReference from X into Y's files.
"""

import json
import os
import re
import sys

BHOM_ASSEMBLIES = re.compile(r"ProgramData[\\/]+BHoM[\\/]+Assemblies[\\/]", re.I)
BHOM_PROGRAMDATA = re.compile(r"ProgramData[\\/]+BHoM[\\/]", re.I)
NUGET_ROOT = re.compile(r"^C:[\\/]+__nuget_package_root__[\\/]", re.I)
PACKAGES_FOLDER = re.compile(r"(^|[\\/])packages[\\/]", re.I)


def reference_name(reference):
    hint = reference.get("hint_path")
    if hint:
        base = re.split(r"[\\/]", hint)[-1]
        return base[:-4] if base.lower().endswith((".dll", ".exe")) else base
    return reference["include"].split(",", 1)[0].strip()


def reference_kind(reference):
    hint = reference.get("hint_path")
    if not hint:
        return "framework_or_gac"
    if NUGET_ROOT.search(hint):
        return "nuget_package_root"
    if BHOM_ASSEMBLIES.search(hint):
        return "bhom_assemblies"
    if BHOM_PROGRAMDATA.search(hint):
        return "bhom_programdata_other"
    if PACKAGES_FOLDER.search(hint):
        return "packages_folder"
    return "hint_path_other"


def closure(graph, start):
    """Repos reachable from start through graph (start excluded)."""
    seen, stack = set(), list(graph.get(start, ()))
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(graph.get(node, ()))
    seen.discard(start)
    return seen


def strongly_connected(nodes, graph):
    """Tarjan's algorithm. Returns components with more than one node, or a self-loop."""
    index, low, on_stack, stack, result = {}, {}, set(), [], []
    counter = [0]

    def visit(node):
        index[node] = low[node] = counter[0]
        counter[0] += 1
        stack.append(node)
        on_stack.add(node)
        for target in sorted(graph.get(node, ())):
            if target not in index:
                visit(target)
                low[node] = min(low[node], low[target])
            elif target in on_stack:
                low[node] = min(low[node], index[target])
        if low[node] == index[node]:
            component = []
            while True:
                member = stack.pop()
                on_stack.discard(member)
                component.append(member)
                if member == node:
                    break
            if len(component) > 1 or node in graph.get(node, ()):
                result.append(sorted(component))

    for node in sorted(nodes):
        if node not in index:
            visit(node)
    return sorted(result)


def build_order(nodes, graph):
    """Dependencies first; ties by name. Nodes in a cycle are placed together, by name."""
    component_of = {n: (n,) for n in nodes}
    for component in strongly_connected(nodes, graph):
        for member in component:
            component_of[member] = tuple(component)
    components = set(component_of.values())
    needs = {c: set() for c in components}
    for node in nodes:
        for target in graph.get(node, ()):
            if component_of[target] != component_of[node]:
                needs[component_of[node]].add(component_of[target])
    order, done = [], set()
    while len(done) < len(components):
        ready = sorted((c for c in components if c not in done and needs[c] <= done), key=lambda c: c[0].lower())
        if not ready:
            raise AssertionError("condensation is acyclic by construction")
        done.add(ready[0])
        order.extend(ready[0])
    return order


def classify_edge(source, target, declared):
    """'declared', 'declaration_only' (in the closure, not listed) or 'build_order_risk' (outside it)."""
    if target in declared.get(source, ()):
        return "declared"
    if target in closure(declared, source):
        return "declaration_only"
    return "build_order_risk"


def build_map(evaluation):
    repos = evaluation["repos"]
    declared = {r: set(v["dependencies"]) for r, v in repos.items()}
    for r, v in evaluation.get("outside_dependencies", {}).items():
        declared[r] = set(v["dependencies"])

    producers, outside_solution_producers, evaluation_failures, old_style = {}, {}, [], []
    projects = []
    for repo, record in repos.items():
        for path, project in record["projects"].items():
            for config, ev in project["evaluations"].items():
                if not ev.get("ok"):
                    evaluation_failures.append({"repo": repo, "project": path, "config": config,
                                                "detail": ev.get("skipped") or ev.get("output_tail")})
                    continue
                props = ev["properties"]
                name = props.get("AssemblyName") or os.path.splitext(os.path.basename(path))[0]
                row = {"repo": repo, "project": path, "config": config, "assembly": name,
                       "project_config": ev.get("project_config", config),
                       "project_platform": ev.get("project_platform"),
                       "framework": props.get("TargetFramework") or props.get("TargetFrameworkVersion"),
                       "output_type": props.get("OutputType"), "output_path": props.get("OutputPath"),
                       "sdk_style": props.get("UsingMicrosoftNETSdk") == "true",
                       "in_main_solution": project["in_main_solution"], "built": ev.get("built", False)}
                projects.append(row)
                index = producers if project["in_main_solution"] and ev.get("built") else outside_solution_producers
                index.setdefault(name.lower(), set()).add(repo)
        for path, project in record["projects"].items():
            props = next((e["properties"] for e in project["evaluations"].values() if e.get("ok")), {})
            if props and props.get("UsingMicrosoftNETSdk") != "true":
                old_style.append({"repo": repo, "project": path, "in_main_solution": project["in_main_solution"]})

    committed = {}
    for repo, record in repos.items():
        for dll in record["committed_dlls"]:
            committed.setdefault(dll["name"][:-4].lower(), []).append(dict(dll, repo=repo))

    edges, own_assembly_refs, unresolved, outside_only, via_committed = {}, [], [], [], []
    missing_hint_paths, missing_project_refs, after_restore, packages = [], [], [], {}
    names = {r.split("/", 1)[1].lower(): r for r in repos}
    for repo, record in repos.items():
        for path, project in record["projects"].items():
            if not project["in_main_solution"]:
                continue
            for config, ev in project["evaluations"].items():
                if not ev.get("ok") or not ev.get("built"):
                    continue
                for ref in ev["references"]:
                    kind = reference_kind(ref)
                    name = reference_name(ref)
                    where = {"repo": repo, "project": path, "config": config, "reference": name}
                    if kind in ("nuget_package_root", "packages_folder"):
                        after_restore.append(dict(where, hint_path=ref["hint_path"], kind=kind))
                        continue
                    if kind == "hint_path_other" and not ref.get("hint_exists"):
                        missing_hint_paths.append(dict(where, hint_path=ref["hint_path"]))
                        continue
                    if kind != "bhom_assemblies":
                        continue
                    targets = producers.get(name.lower(), set())
                    if repo in targets:
                        own_assembly_refs.append(where)
                    for target in sorted(targets - {repo}):
                        edge = edges.setdefault((repo, target), {"assemblies": set(), "configs": set(), "via": set()})
                        edge["assemblies"].add(name)
                        edge["configs"].add(config)
                        edge["via"].add("ProgramData HintPath")
                    if targets:
                        continue
                    if name.lower() in outside_solution_producers:
                        outside_only.append(dict(where, producers=sorted(outside_solution_producers[name.lower()])))
                    elif name.lower() in committed:
                        via_committed.append(dict(where, committed_in=sorted({d["repo"] for d in committed[name.lower()]})))
                    else:
                        unresolved.append(where)
                for ref in ev["project_references"]:
                    if not ref["exists"]:
                        missing_project_refs.append(dict(repo=repo, project=path, config=config, reference=ref["include"]))
                    target_repo = repo if ref["repo_path"] else names.get((ref["other_clone"] or "").lower())
                    if target_repo and target_repo != repo:
                        edge = edges.setdefault((repo, target_repo), {"assemblies": set(), "configs": set(), "via": set()})
                        edge["configs"].add(config)
                        edge["via"].add("ProjectReference")
                for package in ev["package_references"]:
                    packages.setdefault(package["id"], {}).setdefault(package["version"] or "(none)", set()).add(repo)

    graph = {r: set() for r in repos}
    for source, target in edges:
        graph[source].add(target)
    edge_rows = []
    for (source, target), info in sorted(edges.items()):
        edge_rows.append({"from": source, "to": target, "status": classify_edge(source, target, declared),
                          "assemblies": sorted(info["assemblies"]), "configs": sorted(info["configs"]),
                          "via": sorted(info["via"])})
    declared_unused = [{"repo": r, "declares": d} for r in sorted(repos) for d in sorted(declared[r])
                       if d not in closure(graph, r)]

    collisions = [{"assembly": a, "repos": sorted(rs)} for a, rs in sorted(producers.items()) if len(rs) > 1]
    within_repo = {}
    for row in projects:
        if row["in_main_solution"] and row["built"]:
            within_repo.setdefault((row["repo"], row["config"], row["assembly"].lower()), set()).add(row["project"])
    within_repo_collisions = [{"repo": r, "config": c, "assembly": a, "projects": sorted(ps)}
                              for (r, c, a), ps in sorted(within_repo.items()) if len(ps) > 1]
    committed_vs_bhom = [{"dll": items[0]["name"], "committed_in": sorted({i["repo"] for i in items}),
                          "produced_by": sorted(producers[name])}
                         for name, items in sorted(committed.items()) if name in producers]
    committed_versions = [{"dll": items[0]["name"],
                           "copies": sorted(({"repo": i["repo"], "path": i["path"], "blob": i["blob"]} for i in items),
                                            key=lambda c: (c["repo"], c["path"]))}
                          for name, items in sorted(committed.items())
                          if len({i["blob"] for i in items}) > 1 and len({i["repo"] for i in items}) > 1]
    package_versions = [{"package": p, "versions": {v: sorted(rs) for v, rs in sorted(vs.items())}}
                        for p, vs in sorted(packages.items(), key=lambda kv: kv[0].lower()) if len(vs) > 1]

    return {
        "installer": evaluation["installer"],
        "msbuild": evaluation.get("msbuild"),
        "repos": {r: {"head": v["head"], "dependencies": sorted(v["dependencies"]), "configs": v.get("configs"),
                      "solution_configurations": (v["solution"] or {}).get("configurations"),
                      "problems": v["problems"]} for r, v in sorted(repos.items())},
        "projects": sorted(projects, key=lambda p: (p["repo"], p["project"], p["config"])),
        "edges": edge_rows,
        "order": build_order(set(repos), graph),
        "checks": {
            "evaluation_failures": evaluation_failures,
            "repo_problems": {r: v["problems"] for r, v in sorted(repos.items()) if v["problems"]},
            "name_collisions": collisions,
            "name_collisions_within_repo": within_repo_collisions,
            "committed_dll_same_name_as_bhom_assembly": committed_vs_bhom,
            "undeclared_build_order_risk": [e for e in edge_rows if e["status"] == "build_order_risk"],
            "undeclared_declaration_only": [e for e in edge_rows if e["status"] == "declaration_only"],
            "declared_but_unused": declared_unused,
            "unresolved": unresolved,
            "resolved_only_outside_main_solution": outside_only,
            "resolved_only_by_committed_dll": via_committed,
            "own_assembly_through_programdata": own_assembly_refs,
            "missing_hint_paths": missing_hint_paths,
            "hint_paths_filled_by_restore": after_restore,
            "missing_project_references": missing_project_refs,
            "cycles": strongly_connected(set(repos), graph),
            "one_version_packages": package_versions,
            "one_version_committed_dlls": committed_versions,
            "old_style_projects": old_style,
        },
    }


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        evaluation = json.load(handle)
    result = build_map(evaluation)
    os.makedirs(argv[2], exist_ok=True)
    with open(os.path.join(argv[2], "map.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
    from audit_report import render
    with open(os.path.join(argv[2], "audit.md"), "w", encoding="utf-8") as handle:
        handle.write(render(result))
    counts = {k: len(v) for k, v in result["checks"].items()}
    print(json.dumps(counts, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
