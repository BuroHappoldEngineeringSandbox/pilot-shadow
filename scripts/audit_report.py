"""Render map.json as audit.md: counts first, then one section per check."""

CHECKS = [
    ("evaluation_failures", "Evaluation failures", "MSBuild could not evaluate the project, or the solution has no mapping for it."),
    ("repo_problems", "Repository problems", "Main solution missing, installer configuration absent from it, or a listed project missing."),
    ("name_collisions", "Name collisions", "One assembly name produced by more than one repository's main solution."),
    ("name_collisions_within_repo", "Name collisions within a repository", "Two projects in one solution configuration produce the same assembly name."),
    ("committed_dll_same_name_as_bhom_assembly", "Committed DLL with a BHoM assembly's name", "A committed binary shares its name with an assembly a fleet repository builds."),
    ("undeclared_build_order_risk", "Undeclared, build-order risk", "Edge X to Y with Y outside the closure of X's dependencies.txt."),
    ("undeclared_declaration_only", "Undeclared, declaration only", "Y is in the closure of X's dependencies.txt but not listed directly."),
    ("declared_but_unused", "Declared but not reached", "Listed in dependencies.txt, but not reached through any reference edge."),
    ("unresolved", "Unresolved", "A reference into ProgramData\\BHoM\\Assemblies that no fleet project and no committed DLL produces."),
    ("resolved_only_outside_main_solution", "Resolved only outside a main solution", "Produced only by a project the installer does not build."),
    ("resolved_only_by_committed_dll", "Resolved only by a committed DLL", "No project produces it; a committed binary of that name exists."),
    ("own_assembly_through_programdata", "Own assembly through ProgramData", "A project references its own repository's output through ProgramData rather than a ProjectReference."),
    ("missing_hint_paths", "HintPath file missing", "A HintPath outside ProgramData and outside any restore location whose file is not in the clone."),
    ("hint_paths_filled_by_restore", "HintPaths filled by restore", "Into the NuGet package root or a packages.config packages folder: absent before restore, checked by the build."),
    ("missing_project_references", "ProjectReference file missing", "A ProjectReference whose file is not in the clone."),
    ("cycles", "Cycles", "Strongly connected repositories on the reference graph."),
    ("one_version_packages", "One-version: packages", "A PackageReference at more than one version across the fleet."),
    ("one_version_committed_dlls", "One-version: committed DLLs", "A committed DLL name with different content in different repositories."),
    ("old_style_projects", "Old-style projects", "Not SDK-style; need MSBuild rather than dotnet build."),
]

ROW_LIMIT = 60


def cell(value):
    if isinstance(value, (list, tuple, set)):
        value = ", ".join(str(v) for v in value)
    elif isinstance(value, dict):
        value = "; ".join(f"{k}: {cell(v)}" for k, v in value.items())
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(rows):
    if isinstance(rows, dict):
        rows = [{"repo": k, "detail": v} for k, v in rows.items()]
    if not rows:
        return "None.\n"
    if not isinstance(rows[0], dict):
        rows = [{"members": r} for r in rows]
    keys = list(rows[0].keys())
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for row in rows[:ROW_LIMIT]:
        lines.append("| " + " | ".join(cell(row.get(k, "")) for k in keys) + " |")
    if len(rows) > ROW_LIMIT:
        lines.append(f"\n{len(rows) - ROW_LIMIT} more rows in map.json.")
    return "\n".join(lines) + "\n"


def render(result):
    installer = result["installer"]
    projects = result["projects"]
    repos = result["repos"]
    out = [
        "# Component 1: pre-build dependency map",
        "",
        f"Installer set: `{installer['repo']}` `IncludedRepos/` at `{installer['ref']}` `{installer['sha'][:7]}`, "
        f"{len(repos)} repositories at their `develop` heads (listed in map.json). MSBuild {result.get('msbuild')}, "
        "evaluation only, nothing built or restored.",
        "",
        f"Projects: {len({(p['repo'], p['project']) for p in projects})} evaluated, "
        f"{len({(p['repo'], p['project']) for p in projects if p['in_main_solution']})} in a main solution. "
        f"Evaluations: {len(projects)} succeeded. Edges between repositories: {len(result['edges'])}.",
        "",
        "## Summary",
        "",
        "| Check | Count |",
        "|---|---|",
    ]
    for key, title, _ in CHECKS:
        out.append(f"| {title} | {len(result['checks'][key])} |")
    out += ["", "## Build order", "", "Dependencies first, from reference edges; ties by name.", ""]
    out.append(" ".join(f"{i}. {r.split('/', 1)[1]}" for i, r in enumerate(result["order"], 1)))
    for key, title, meaning in CHECKS:
        out += ["", f"## {title}", "", meaning, "", table(result["checks"][key])]
    out += ["", "## Edges", "", table([{k: e[k] for k in ("from", "to", "status", "via", "assemblies")}
                                       for e in result["edges"]])]
    return "\n".join(out).rstrip() + "\n"
