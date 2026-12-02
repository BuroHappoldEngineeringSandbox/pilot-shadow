import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from build_audit import compare_runs, group_steps, render_comparison  # noqa: E402
from build_plan import installer_sequence  # noqa: E402


class InstallerOrderTests(unittest.TestCase):
    def test_sequence_follows_installer_manifest_order_with_duplicates(self):
        lists = {
            "include.txt": ["BHoM/ETABS_Toolkit", "BHoM/File_Toolkit"],
            "core.txt": ["BHoM/BHoM", "BHoM/BHoM_Engine"],
            "versioning.txt": ["BHoM/Versioning_Toolkit"],
            "altConfigs.txt": ["BHoM/ETABS_Toolkit/Release", "BHoM/ETABS_Toolkit/Release16"],
            "alphaIncludes.txt": ["BHoM/SAP_Toolkit"],
            "adapterCore.txt": ["BHoM/BHoM_Adapter"],
            "alphaConfigs.txt": [],
        }
        self.assertEqual(installer_sequence(lists), [
            ("BHoM/BHoM", "Release"), ("BHoM/BHoM_Engine", "Release"), ("BHoM/BHoM_Adapter", "Release"),
            ("BHoM/ETABS_Toolkit", "Release"), ("BHoM/File_Toolkit", "Release"),
            ("BHoM/ETABS_Toolkit", "Release"), ("BHoM/ETABS_Toolkit", "Release16"),
            ("BHoM/Versioning_Toolkit", "Release"), ("BHoM/SAP_Toolkit", "Release")])


def step(module, position, config, status="pass", written=None, error=None):
    written = written or {}
    return {"module": module, "repo": f"BHoM/{module}", "position": position, "status": status,
            "first_error": ({"config": config, "stage": "build", "error": error} if error else None),
            "committed_dlls": [],
            "configs": [{"config": config, "restore": {"exit_code": 0, "seconds": 1},
                         "build": {"exit_code": 0 if status == "pass" else 1, "seconds": 2, "first_error": error,
                                   "error_count": 0, "reference_warnings": [], "reference_warning_count": 0},
                         "programdata": {"added": sorted(written), "changed": [], "removed": [], "hashes": dict(written)},
                         "resolution": {}, "packages": {}}]}


class StepTests(unittest.TestCase):
    def test_group_steps_merges_repeated_repos_in_first_appearance_order(self):
        results = {"modules": [step("ETABS", 1, "Release"), step("File", 2, "Release"),
                               step("ETABS", 3, "Release16", status="fail", error="a.cs(1,1): error CS1")]}
        grouped = group_steps(results)
        self.assertEqual([g["module"] for g in grouped], ["ETABS", "File"])
        self.assertEqual([c["config"] for c in grouped[0]["configs"]], ["Release", "Release16"])
        self.assertEqual(grouped[0]["status"], "fail")
        self.assertEqual(grouped[0]["first_error"]["config"], "Release16")

    def test_compare_runs(self):
        a = {"modules": [step("Versioning", 1, "Release", written={"Upgrades/v93.json": "x1"})],
             "programdata_final": {"Upgrades/v93.json": "x1", "Assemblies/A.dll": "a", "Assemblies/OnlyA.dll": "o"}}
        b = {"modules": [step("Versioning", 9, "Release", written={"Upgrades/v93.json": "x2"})],
             "programdata_final": {"Upgrades/v93.json": "x2", "Assemblies/A.dll": "a", "Upgrades/OnlyB.json": "n"}}
        cmp = compare_runs(a, b)
        self.assertEqual(cmp["only_in_a"], ["Assemblies/OnlyA.dll"])
        self.assertEqual(cmp["only_in_b"], ["Upgrades/OnlyB.json"])
        self.assertEqual([d["path"] for d in cmp["different"]], ["Upgrades/v93.json"])
        self.assertEqual(cmp["by_folder"]["Upgrades"], {"only_in_a": 0, "only_in_b": 1, "different": 1})
        self.assertEqual(cmp["identical"], 1)
        self.assertIn("Build order changes what ProgramData holds", render_comparison(cmp, "a", "b"))

    def test_same_last_writer_is_not_an_order_effect(self):
        a = {"modules": [step("RFEM5", 1, "Release", written={"Assemblies/RFEM5.dll": "r1"})],
             "programdata_final": {"Assemblies/RFEM5.dll": "r1", "Upgrades/v.json": "u"}}
        b = {"modules": [step("RFEM5", 7, "Release", written={"Assemblies/RFEM5.dll": "r2"})],
             "programdata_final": {"Assemblies/RFEM5.dll": "r2", "Upgrades/v.json": "u"}}
        text = render_comparison(compare_runs(a, b), "a", "b")
        self.assertIn("Build order does not change what ProgramData holds", text)


if __name__ == "__main__":
    unittest.main()
