import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from build_audit import analyse, render_build  # noqa: E402
from build_plan import make_plan  # noqa: E402
from fleet_build import classify_path, diff, first_error, is_watched, parse_items  # noqa: E402


def project_row(repo, project, assembly, config="Release", in_main=True):
    return {"repo": repo, "project": project, "assembly": assembly, "config": config, "project_config": "Release",
            "project_platform": "Any CPU", "in_main_solution": in_main, "built": in_main,
            "output_type": "Library", "sdk_style": True}


FLEET_MAP = {
    "installer": {"repo": "BHoM/BHoM_Installer", "ref": "develop", "sha": "1" * 40},
    "repos": {r: {"head": h, "configs": c} for r, h, c in (
        ("BHoM/BHoM", "a" * 40, ["Release"]), ("BHoM/Datasets", "b" * 40, ["Release"]),
        ("BHoM/ETABS", "c" * 40, ["Release", "Release16"]), ("BHoM/SAP", "d" * 40, None))},
    "projects": [project_row("BHoM/BHoM", "BHoM/BHoM.csproj", "BHoM"),
                 project_row("BHoM/BHoM", "UI/UI.csproj", "BH.UI.Tool"),
                 project_row("BHoM/ETABS", "ETABS_Adapter/ETABS_Adapter.csproj", "ETABS_Adapter"),
                 project_row("BHoM/ETABS", "ETABS_Adapter/ETABS_Adapter.csproj", "ETABS_Adapter", config="Release16"),
                 project_row("BHoM/SAP", "SAP_Adapter/SAP_Adapter.csproj", "SAP_Adapter"),
                 project_row("BHoM/SAP", "Tests/Tests.csproj", "SAP_Tests", in_main=False)],
    "edges": [{"from": "BHoM/ETABS", "to": "BHoM/BHoM"}, {"from": "BHoM/SAP", "to": "BHoM/BHoM"}],
    "order": ["BHoM/BHoM", "BHoM/Datasets", "BHoM/ETABS", "BHoM/SAP"],
    "checks": {
        "unresolved": [{"repo": "BHoM/ETABS", "project": "ETABS_Adapter/ETABS_Adapter.csproj", "config": "Release",
                        "reference": "Gone_Engine"}],
        "hint_paths_filled_by_restore": [],
        "one_version_committed_dlls": [{"dll": "CSiAPIv1.dll", "copies": []}],
        "one_version_packages": [{"package": "CoordinateSharp", "versions": {}}],
        "declared_but_unused": [{"repo": "BHoM/Datasets", "declares": "BHoM/SAP"}],
    },
}


def config_result(config, ok=True, written=(), resolution=None, warnings=(), packages=None, error=None):
    return {"config": config, "restore": {"exit_code": 0, "seconds": 10},
            "build": {"exit_code": 0 if ok else 1, "seconds": 50, "first_error": error, "error_count": 0 if ok else 1,
                      "reference_warnings": list(warnings), "reference_warning_count": len(warnings)},
            "programdata": {"added": list(written), "changed": [], "removed": [],
                            "hashes": {p: "h-" + p for p in written}},
            "resolution": resolution or {}, "packages": packages or {}}


RESULTS = {
    "started_at": "s", "finished_at": "f",
    "runner": {"image": "win25", "msbuild": "18", "nuget": "NuGet 6"},
    "modules": [
        {"module": "BHoM", "repo": "BHoM/BHoM", "position": 1, "status": "pass",
         "configs": [config_result("Release", written=["Assemblies/BHoM.dll", "Plugin/BH.UI.Tool.gha"])]},
        {"module": "Datasets", "repo": "BHoM/Datasets", "position": 2, "status": "pass",
         "configs": [config_result("Release", written=["Datasets/x.json"])]},
        {"module": "ETABS", "repo": "BHoM/ETABS", "position": 3, "status": "pass",
         "committed_dlls": [{"path": "libs/CSiAPIv1.dll", "sha256": "etabs-csi"}],
         "configs": [config_result("Release", written=["Assemblies/ETABS_Adapter.dll", "Assemblies/CSiAPIv1.dll"],
                                   warnings=["warning MSB3245: Could not resolve this reference. Could not locate the assembly \"Gone_Engine\""],
                                   resolution={"ETABS_Adapter/ETABS_Adapter.csproj": {"references": [
                                       {"name": "CSiAPIv1.dll", "kind": "other", "path": "ETABS/libs/CSiAPIv1.dll", "sha256": "etabs-csi"}]}}),
                     config_result("Release16", written=["Assemblies/ETABS_Adapter.dll"])]},
        {"module": "SAP", "repo": "BHoM/SAP", "position": 4, "status": "fail",
         "first_error": {"config": "Release", "stage": "build", "error": "x.cs(1,1): error CS0246"},
         "committed_dlls": [{"path": "libs/v26/CSiAPIv1.dll", "sha256": "sap-csi"}],
         "configs": [config_result("Release", ok=False, error="x.cs(1,1): error CS0246",
                                   resolution={"SAP_Adapter/SAP_Adapter.csproj": {"references": [
                                       {"name": "CSiAPIv1.dll", "kind": "programdata",
                                        "path": "C:\\ProgramData\\BHoM\\Assemblies\\CSiAPIv1.dll", "sha256": "h-Assemblies/CSiAPIv1.dll"}]}},
                                   packages={"SAP_Adapter/SAP_Adapter.csproj": {"CoordinateSharp": "2.5.1.1"}})]},
    ],
    "programdata_final": {"Assemblies/BHoM.dll": "h1", "Assemblies/CSiAPIv1.dll": "etabs-csi"},
}


class PlanTests(unittest.TestCase):
    def test_plan_follows_map_order_with_configs_and_watch_list(self):
        plan = make_plan(FLEET_MAP)
        self.assertEqual([r["module"] for r in plan["repos"]], ["BHoM", "Datasets", "ETABS", "SAP"])
        etabs = plan["repos"][2]
        self.assertEqual(etabs["head"], "c" * 40)
        self.assertEqual([c["config"] for c in etabs["configs"]], ["Release", "Release16"])
        self.assertEqual(plan["repos"][1]["configs"], [{"config": "Release", "projects": []}])
        sap_projects = [p["project"] for p in plan["repos"][3]["configs"][0]["projects"]]
        self.assertEqual(sap_projects, ["SAP_Adapter/SAP_Adapter.csproj"])
        self.assertEqual(plan["watch"], {"names": ["CoordinateSharp", "CSiAPIv1", "Gone_Engine"], "packages": ["CoordinateSharp"]})

    def test_plan_keeps_installer_config_order(self):
        fleet_map = dict(FLEET_MAP, repos=dict(FLEET_MAP["repos"]))
        fleet_map["repos"]["BHoM/ETABS"] = {"head": "c" * 40, "configs": ["Release16", "Release"]}
        etabs = make_plan(fleet_map)["repos"][2]
        self.assertEqual([c["config"] for c in etabs["configs"]], ["Release16", "Release"])


class HarnessHelperTests(unittest.TestCase):
    def test_diff(self):
        before = {"a": {"sha256": "1"}, "b": {"sha256": "2"}, "c": {"sha256": "3"}}
        after = {"a": {"sha256": "1"}, "b": {"sha256": "9"}, "d": {"sha256": "4"}}
        self.assertEqual(diff(before, after), {"added": ["d"], "changed": ["b"], "removed": ["c"]})

    def test_first_error_strips_the_clone_root(self):
        root = "D:\\a\\_temp\\repos"
        log = "\n" + root + "\\Tool\\x.cs(3,1): error CS0246: missing [" + root + "\\Tool\\x.csproj]\nsecond error CS1\n"
        error, count = first_error(log, root)
        self.assertTrue(error.startswith("Tool\\x.cs(3,1): error CS0246"))
        self.assertEqual(count, 2)

    def test_parse_items_ignores_trailing_warnings(self):
        out = ('{\n  "Items": {\n    "ReferencePath": [ { "Identity": "a.dll" } ]\n  }\n}\n'
               'C:\\x\\Microsoft.Common.CurrentVersion.targets(2468,5): warning MSB3270: mismatch {braces}\n')
        self.assertEqual(parse_items(out, "ReferencePath"), [{"Identity": "a.dll"}])

    def test_classify_and_watch(self):
        self.assertEqual(classify_path("C:\\ProgramData\\BHoM\\Assemblies\\BHoM.dll"), "programdata")
        self.assertEqual(classify_path("C:\\Users\\r\\.nuget\\packages\\coordinatesharp\\2.5.1.1\\lib\\a.dll"), "nuget_cache")
        self.assertEqual(classify_path("D:\\repos\\RFEM5\\packages\\X\\lib\\a.dll"), "packages_folder")
        watch = {"names_lower": {"csiapiv1"}, "packages_lower": {"coordinatesharp"}}
        self.assertTrue(is_watched("D:\\repos\\ETABS\\libs\\CSiAPIv1.dll", watch))
        self.assertTrue(is_watched("C:\\Users\\r\\.nuget\\packages\\coordinatesharp\\2.5.1.1\\lib\\CoordinateSharp.dll", watch))
        self.assertFalse(is_watched("C:\\x\\Other.dll", watch))


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.analysis = analyse(FLEET_MAP, RESULTS)

    def test_failing_repo_with_passing_upstream_is_proposed_for_exclusion(self):
        self.assertEqual([p["repo"] for p in self.analysis["proposed_exclusions"]], ["SAP"])
        sap = self.analysis["repo_results"][3]
        self.assertEqual(sap["result"], "fail")
        self.assertIn("CS0246", sap["first error"])

    def test_unresolved_reference_passing_build_is_stale(self):
        self.assertEqual(self.analysis["unresolved"][0]["answer"],
                         "build passes without it, MSB3245 warning: unused or stale")

    def test_one_version_final_copy_and_consumers(self):
        section = next(s for s in self.analysis["one_version"] if s["name"] == "csiapiv1")
        self.assertEqual(section["final_copies"][0]["written by (in order)"], "ETABS Release")
        self.assertIn("committed ETABS/libs/CSiAPIv1.dll", section["final_copies"][0]["matches"])
        self.assertEqual([c["repo"] for c in section["consumers"]], ["ETABS", "SAP"])
        self.assertEqual(self.analysis["package_versions"][0]["restored version"], "2.5.1.1")

    def test_declared_unused_effect_on_order(self):
        row = self.analysis["declared_unused"][0]
        self.assertEqual(row["effect on map order"], "Datasets is built before SAP")
        self.assertEqual([m["repo"] for m in self.analysis["order_with_declarations"]], ["Datasets", "ETABS", "SAP"])

    def test_predicted_against_actual(self):
        rows = {r["repo"]: r for r in self.analysis["predicted_against_actual"]}
        self.assertEqual(rows["ETABS"]["written, not predicted"], ["csiapiv1"])
        self.assertEqual(rows["SAP"]["predicted, not written"], ["sap_adapter"])
        self.assertNotIn("BHoM", rows)

    def test_overwritten_files_and_package_dlls_matched_by_folder(self):
        import copy
        results = copy.deepcopy(RESULTS)
        sap = results["modules"][3]["configs"][0]
        sap["programdata"]["hashes"]["Assemblies/BHoM.dll"] = "other"
        sap["resolution"]["SAP_Adapter/SAP_Adapter.csproj"]["references"].append(
            {"name": "CoordSharp.dll", "kind": "nuget_cache", "sha256": "c1",
             "path": "C:\\Users\\r\\.nuget\\packages\\coordinatesharp\\2.5.1.1\\lib\\CoordSharp.dll"})
        analysis = analyse(FLEET_MAP, results)
        self.assertEqual([(r["programdata path"], r["kind"]) for r in analysis["overwritten"]],
                         [("Assemblies/BHoM.dll", "different repos")])
        section = next(s for s in analysis["one_version"] if s["name"] == "coordsharp")
        self.assertEqual([c["repo"] for c in section["consumers"]], ["SAP"])

    def test_render_has_every_section(self):
        text = render_build(self.analysis, RESULTS, "https://example/run")
        for heading in ("## Per-repo results", "## Proposed exclusions", "## Unresolved references on the runner",
                        "### csiapiv1", "## ProgramData files overwritten during the build",
                        "## Declared but not reached: effect on build order", "## Predicted against actual"):
            self.assertIn(heading, text)
        self.assertNotIn("\u2014", text)


if __name__ == "__main__":
    unittest.main()
