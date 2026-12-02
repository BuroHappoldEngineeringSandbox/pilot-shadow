import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from audit_report import render  # noqa: E402
from evaluate_projects import NUGET_ROOT_PLACEHOLDER, parse_solution, solution_platform  # noqa: E402
from fleet_map import (build_map, build_order, classify_edge, closure, reference_kind,  # noqa: E402
                       reference_name, strongly_connected)
from fleet_repos import fleet_from_files  # noqa: E402

ASSEMBLIES = "C:\\ProgramData\\BHoM\\Assemblies\\"


class ReferenceTests(unittest.TestCase):
    def test_name_comes_from_hint_path_file(self):
        self.assertEqual(reference_name({"include": "X, Version=1.0", "hint_path": ASSEMBLIES + "Geometry_oM.dll"}), "Geometry_oM")

    def test_name_falls_back_to_include(self):
        self.assertEqual(reference_name({"include": "System.Drawing, Version=4.0.0.0", "hint_path": None}), "System.Drawing")

    def test_kinds(self):
        self.assertEqual(reference_kind({"hint_path": ASSEMBLIES + "BHoM.dll"}), "bhom_assemblies")
        self.assertEqual(reference_kind({"hint_path": "C:\\ProgramData\\BHoM\\Settings\\x.dll"}), "bhom_programdata_other")
        self.assertEqual(reference_kind({"hint_path": "..\\packages\\A.1.0\\lib\\a.dll"}), "packages_folder")
        self.assertEqual(reference_kind({"hint_path": NUGET_ROOT_PLACEHOLDER + "a\\1.0\\lib\\a.dll"}), "nuget_package_root")
        self.assertEqual(reference_kind({"hint_path": "..\\libs\\a.dll"}), "hint_path_other")
        self.assertEqual(reference_kind({"hint_path": None}), "framework_or_gac")


class GraphTests(unittest.TestCase):
    def test_closure_is_transitive_and_excludes_start(self):
        graph = {"a": {"b"}, "b": {"c"}, "c": {"a"}}
        self.assertEqual(closure(graph, "a"), {"b", "c"})

    def test_cycles_found_and_acyclic_graph_has_none(self):
        self.assertEqual(strongly_connected({"a", "b", "c"}, {"a": {"b"}, "b": {"a"}, "c": {"a"}}), [["a", "b"]])
        self.assertEqual(strongly_connected({"a", "b"}, {"a": {"b"}}), [])

    def test_self_loop_is_a_cycle(self):
        self.assertEqual(strongly_connected({"a"}, {"a": {"a"}}), [["a"]])

    def test_build_order_puts_dependencies_first(self):
        graph = {"app": {"engine", "core"}, "engine": {"core"}, "core": set()}
        self.assertEqual(build_order({"app", "engine", "core"}, graph), ["core", "engine", "app"])

    def test_build_order_keeps_a_cycle_together(self):
        graph = {"x": {"a"}, "a": {"b", "core"}, "b": {"a"}, "core": set()}
        self.assertEqual(build_order({"x", "a", "b", "core"}, graph), ["core", "a", "b", "x"])

    def test_edge_classification(self):
        declared = {"tool": {"engine"}, "engine": {"core"}}
        self.assertEqual(classify_edge("tool", "engine", declared), "declared")
        self.assertEqual(classify_edge("tool", "core", declared), "declaration_only")
        self.assertEqual(classify_edge("tool", "file", declared), "build_order_risk")


class FleetFilesTests(unittest.TestCase):
    def test_union_and_release_configs(self):
        files = {
            "core.txt": "BHoM/BHoM\nBHoM/BHoM_Engine",
            "include.txt": "# comment\nBHoM/Revit_Toolkit\nBHoM/BHoM\n",
            "altConfigs.txt": "BHoM/Revit_Toolkit/Release2024\nBHoM/Revit_Toolkit/Debug2024\nBHoM/Other/Release1\nBHoM/Revit_Toolkit/Release",
            "alphaConfigs.txt": "",
        }
        fleet = fleet_from_files(files)
        self.assertEqual(fleet["repos"], ["BHoM/BHoM", "BHoM/BHoM_Engine", "BHoM/Revit_Toolkit"])
        self.assertEqual(fleet["membership"]["BHoM/BHoM"], ["core.txt", "include.txt"])
        self.assertEqual(fleet["configs"]["BHoM/Revit_Toolkit"], ["Release", "Release2024"])
        self.assertEqual(fleet["configs_for_repos_outside_set"], ["BHoM/Other/Release1"])


SOLUTION = """
Microsoft Visual Studio Solution File, Format Version 12.00
Project("{9A19103F-16F7-4668-BE54-9A1E7A4F7556}") = "Tool_Engine", "Tool_Engine\\Tool_Engine.csproj", "{AAAAAAAA-0000-0000-0000-000000000001}"
EndProject
Project("{2150E333-8FDC-42A3-9474-1A3956D46DE8}") = "Folder", "Folder", "{AAAAAAAA-0000-0000-0000-000000000002}"
EndProject
Global
	GlobalSection(SolutionConfigurationPlatforms) = preSolution
		Release|Any CPU = Release|Any CPU
		Release|x64 = Release|x64
		Release2024|x64 = Release2024|x64
	EndGlobalSection
	GlobalSection(ProjectConfigurationPlatforms) = postSolution
		{AAAAAAAA-0000-0000-0000-000000000001}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{AAAAAAAA-0000-0000-0000-000000000001}.Release|Any CPU.Build.0 = Release|Any CPU
		{AAAAAAAA-0000-0000-0000-000000000001}.Release2024|x64.ActiveCfg = Release|x64
	EndGlobalSection
EndGlobal
"""


class SolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "Tool.sln")
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write(SOLUTION)

    def tearDown(self):
        self.tmp.cleanup()

    def test_projects_and_mapping(self):
        projects, configs, mapping = parse_solution(self.path)
        self.assertEqual([p["path"] for p in projects], ["Tool_Engine/Tool_Engine.csproj"])
        guid = "AAAAAAAA-0000-0000-0000-000000000001"
        self.assertEqual(mapping[(guid, "Release", "Any CPU")], {"build": True, "config": "Release", "platform": "Any CPU"})
        self.assertEqual(mapping[(guid, "Release2024", "x64")], {"build": False, "config": "Release", "platform": "x64"})
        self.assertEqual(solution_platform(configs, "Release"), "Any CPU")
        self.assertEqual(solution_platform(configs, "Release2024"), "x64")
        self.assertIsNone(solution_platform(configs, "Release2099"))


def evaluation(assembly, references=(), project_references=(), packages=(), in_main=True, built=True):
    return {"in_main_solution": in_main, "evaluations": {"Release": {
        "ok": True, "built": built, "project_config": "Release",
        "properties": {"AssemblyName": assembly, "UsingMicrosoftNETSdk": "true", "TargetFramework": "netstandard2.0"},
        "references": [{"include": r, "hint_path": ASSEMBLIES + r + ".dll", "hint_exists": False} for r in references],
        "project_references": list(project_references),
        "package_references": [{"id": i, "version": v} for i, v in packages],
    }}}


def repo(projects, dependencies=(), dlls=()):
    return {"head": "0" * 40, "dependencies": list(dependencies), "solution": {"configurations": ["Release"]},
            "problems": [], "projects": projects,
            "committed_dlls": [{"path": f"libs/{n}", "name": n, "blob": b} for n, b in dlls]}


class BuildMapTests(unittest.TestCase):
    def setUp(self):
        self.evaluation = {
            "installer": {"repo": "BHoM/BHoM_Installer", "ref": "develop", "sha": "1" * 40},
            "msbuild": "18",
            "outside_dependencies": {},
            "repos": {
                "BHoM/BHoM": repo({"BHoM/BHoM.csproj": evaluation("BHoM")}),
                "BHoM/File_Toolkit": repo({"File_Engine/File_Engine.csproj": evaluation("File_Engine", ["BHoM"])},
                                          ["BHoM/BHoM"]),
                "BHoM/OpenAI_Toolkit": repo(
                    {"OpenAI_Engine/OpenAI_Engine.csproj": evaluation(
                        "OpenAI_Engine", ["BHoM", "File_Engine", "Gone_Engine", "OpenAI_oM", "Vendor"],
                        packages=[("Newtonsoft.Json", "13.0.1")]),
                     "OpenAI_oM/OpenAI_oM.csproj": evaluation("OpenAI_oM"),
                     ".ci/Test.csproj": evaluation("OpenAI_Test", ["Extra_Engine"], in_main=False)},
                    ["BHoM/BHoM"], dlls=[("Vendor.dll", "b1")]),
                "BHoM/Other_Toolkit": repo({"Other/Other.csproj": evaluation(
                    "File_Engine", ["BHoM"], packages=[("Newtonsoft.Json", "12.0.3")])},
                    ["BHoM/BHoM", "BHoM/OpenAI_Toolkit"], dlls=[("Vendor.dll", "b2")]),
            },
        }
        self.result = build_map(self.evaluation)
        self.checks = self.result["checks"]

    def test_undeclared_edge_is_a_build_order_risk(self):
        risky = {(e["from"], e["to"]) for e in self.checks["undeclared_build_order_risk"]}
        self.assertIn(("BHoM/OpenAI_Toolkit", "BHoM/File_Toolkit"), risky)

    def test_unresolved_reference_is_reported(self):
        self.assertEqual([u["reference"] for u in self.checks["unresolved"]], ["Gone_Engine"])

    def test_committed_dll_resolves_and_differing_copies_are_one_version_conflicts(self):
        self.assertEqual([u["reference"] for u in self.checks["resolved_only_by_committed_dll"]], ["Vendor"])
        self.assertEqual([c["dll"] for c in self.checks["one_version_committed_dlls"]], ["Vendor.dll"])

    def test_own_assembly_through_programdata(self):
        self.assertEqual([u["reference"] for u in self.checks["own_assembly_through_programdata"]], ["OpenAI_oM"])

    def test_collision_and_package_versions(self):
        self.assertEqual(self.checks["name_collisions"],
                         [{"assembly": "file_engine", "repos": ["BHoM/File_Toolkit", "BHoM/Other_Toolkit"]}])
        self.assertEqual([p["package"] for p in self.checks["one_version_packages"]], ["Newtonsoft.Json"])

    def test_declared_but_unused(self):
        self.assertIn({"repo": "BHoM/Other_Toolkit", "declares": "BHoM/OpenAI_Toolkit"}, self.checks["declared_but_unused"])

    def test_projects_outside_main_solution_add_no_edges(self):
        self.assertFalse(any(e["to"] == "BHoM/Extra" for e in self.result["edges"]))
        self.assertNotIn("Extra_Engine", [u["reference"] for u in self.checks["unresolved"]])

    def test_order_and_report(self):
        order = self.result["order"]
        self.assertLess(order.index("BHoM/BHoM"), order.index("BHoM/File_Toolkit"))
        self.assertLess(order.index("BHoM/File_Toolkit"), order.index("BHoM/OpenAI_Toolkit"))
        text = render(self.result)
        self.assertIn("## Undeclared, build-order risk", text)
        self.assertNotIn("\u2014", text)


if __name__ == "__main__":
    unittest.main()
