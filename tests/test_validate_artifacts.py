import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from stage_artifacts import stage  # noqa: E402
from validate_artifacts import find_problems  # noqa: E402


class ArtifactTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.join(self.tmp.name, "artifacts")
        os.mkdir(self.root)
        self.outside = os.path.join(self.tmp.name, "secret")
        with open(self.outside, "w") as handle:
            handle.write("token")

    def tearDown(self):
        self.tmp.cleanup()

    def symlink(self, target, name, directory=False):
        try:
            os.symlink(target, os.path.join(self.root, name), target_is_directory=directory)
        except OSError as error:
            self.skipTest(f"cannot create symlinks here: {error}")

    def write(self, name, content):
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(os.path.join(self.root, name), mode) as handle:
            handle.write(content)

    def write_results(self, *modules):
        entries = [{"module": m, "result": "pass"} for m in modules]
        self.write("results.json", json.dumps(entries[0] if len(entries) == 1 else entries))

    def write_zip_with_hash(self, module, content=b"zip bytes"):
        self.write(f"{module}.zip", content)
        digest = hashlib.sha256(content).hexdigest()
        with open(os.path.join(self.root, "hashes.sha256"), "a") as handle:
            handle.write(f"{digest}  {module}.zip\n")


class FindProblemsTests(ArtifactTestCase):
    def assertProblem(self, text):
        problems = find_problems(self.root)
        self.assertTrue(any(text in p for p in problems), problems)

    def test_results_only_passes(self):
        self.write_results("dummy")
        self.assertEqual(find_problems(self.root), [])

    def test_zip_with_hash_passes(self):
        self.write_results("dummy", "other")
        self.write_zip_with_hash("dummy")
        self.assertEqual(find_problems(self.root), [])

    def test_symlink_to_file_outside_is_rejected(self):
        self.write_results("dummy")
        self.symlink(self.outside, "link")
        self.assertProblem("symlink")

    def test_symlinked_directory_is_rejected(self):
        self.write_results("dummy")
        self.symlink(self.tmp.name, "up", directory=True)
        self.assertProblem("symlink")

    def test_symlinked_results_file_is_rejected(self):
        self.symlink(self.outside, "results.json")
        self.assertProblem("symlink")

    def test_file_named_like_a_pilot_script_is_rejected(self):
        self.write_results("dummy")
        self.write("validate_artifacts.py", "raise SystemExit('ran')\n")
        self.assertProblem("unexpected entry: validate_artifacts.py")

    def test_subdirectory_is_rejected(self):
        self.write_results("dummy")
        os.mkdir(os.path.join(self.root, "scripts"))
        self.write(os.path.join("scripts", "x.py"), "")
        problems = find_problems(self.root)
        self.assertIn("unexpected entry: scripts", problems)
        self.assertIn(f"unexpected entry: {os.path.join('scripts', 'x.py')}", problems)

    def test_module_name_with_path_is_rejected(self):
        self.write_results("../../evil")
        self.assertProblem("invalid module name")

    def test_dot_module_name_is_rejected(self):
        self.write_results("..")
        self.assertProblem("invalid module name")

    def test_missing_results_is_rejected(self):
        self.assertEqual(find_problems(self.root), ["results.json missing"])

    def test_missing_directory_is_rejected(self):
        self.assertTrue(find_problems(os.path.join(self.tmp.name, "absent")))

    def test_zip_without_hashes_is_rejected(self):
        self.write_results("dummy")
        self.write("dummy.zip", b"zip bytes")
        self.assertProblem("hashes.sha256 missing")

    def test_hash_mismatch_is_rejected(self):
        self.write_results("dummy")
        self.write_zip_with_hash("dummy")
        self.write("dummy.zip", b"changed")
        self.assertProblem("hash mismatch: dummy.zip")

    def test_zip_for_unknown_module_is_rejected(self):
        self.write_results("dummy")
        self.write_zip_with_hash("stranger")
        self.assertProblem("zip for a module not in results.json: stranger.zip")


class ProfileTests(ArtifactTestCase):
    def write_map(self, data=None):
        self.write("map.json", json.dumps(data if data is not None else
                                          {k: {} for k in ("installer", "repos", "projects", "edges", "order", "checks")}))
        self.write("audit.md", "# audit\n")

    def test_results_object_with_modules_list_passes(self):
        self.write("results.json", json.dumps({"modules": [{"module": "BHoM_Engine"}], "runner": "x"}))
        self.assertEqual(find_problems(self.root), [])

    def test_results_object_with_bad_module_is_rejected(self):
        self.write("results.json", json.dumps({"modules": [{"module": "../x"}]}))
        self.assertTrue(any("invalid module name" in p for p in find_problems(self.root)))

    def test_map_profile_passes(self):
        self.write_map()
        self.assertEqual(find_problems(self.root, "map"), [])

    def test_map_profile_rejects_build_files_and_extras(self):
        self.write_map()
        self.write("results.json", "{}")
        self.assertIn("unexpected entry: results.json", find_problems(self.root, "map"))

    def test_map_profile_needs_keys_and_both_files(self):
        self.write("map.json", json.dumps({"installer": {}}))
        problems = find_problems(self.root, "map")
        self.assertTrue(any("lacks keys" in p for p in problems), problems)
        self.assertIn("audit.md missing", problems)

    def test_map_profile_rejects_non_utf8_audit(self):
        self.write_map()
        self.write("audit.md", bytes([0xFF, 0xFE, 0x00]) + b"bad")
        self.assertTrue(any("not UTF-8" in p for p in find_problems(self.root, "map")))

    def test_map_files_are_not_allowed_in_build_profile(self):
        self.write_results("dummy")
        self.write("audit.md", "x")
        self.assertIn("unexpected entry: audit.md", find_problems(self.root))

    def test_stage_map_profile(self):
        self.write_map()
        self.write("evaluation.json", "{}")
        staged = os.path.join(self.tmp.name, "stage")
        self.assertEqual(stage(self.root, staged, "map"), [])
        self.assertEqual(sorted(os.listdir(staged)), ["audit.md", "map.json"])


class StageTests(ArtifactTestCase):
    def setUp(self):
        super().setUp()
        self.staged = os.path.join(self.tmp.name, "stage")

    def test_allowlisted_files_are_staged_and_others_left_behind(self):
        self.write_results("dummy")
        self.write_zip_with_hash("dummy")
        self.write("notes.txt", "not an output")
        os.mkdir(os.path.join(self.root, "scripts"))
        self.assertEqual(stage(self.root, self.staged), [])
        self.assertEqual(sorted(os.listdir(self.staged)), ["dummy.zip", "hashes.sha256", "results.json"])

    def test_symlink_in_output_is_refused_before_copying(self):
        self.write_results("dummy")
        self.symlink(self.outside, "link-to-secret")
        problems = stage(self.root, self.staged)
        self.assertTrue(any("symlink" in p for p in problems), problems)
        self.assertFalse(os.path.exists(self.staged))

    def test_symlink_to_directory_above_is_refused(self):
        self.write_results("dummy")
        self.symlink("..", "link-up", directory=True)
        self.assertTrue(any("symlink" in p for p in stage(self.root, self.staged)))
        self.assertFalse(os.path.exists(self.staged))

    def test_staging_directory_must_be_fresh(self):
        self.write_results("dummy")
        os.mkdir(self.staged)
        with open(os.path.join(self.staged, "left-over"), "w") as handle:
            handle.write("x")
        self.assertEqual(stage(self.root, self.staged), [f"staging directory not fresh: {self.staged}"])

    def test_invalid_module_fails_after_staging(self):
        self.write_results("../../evil")
        self.assertTrue(any("invalid module name" in p for p in stage(self.root, self.staged)))


if __name__ == "__main__":
    unittest.main()
