import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from validate_artifacts import find_problems  # noqa: E402


class ValidateArtifactsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.join(self.tmp.name, "artifacts")
        os.mkdir(self.root)
        self.outside = os.path.join(self.tmp.name, "secret")
        with open(self.outside, "w") as handle:
            handle.write("token")

    def tearDown(self):
        self.tmp.cleanup()

    def write_results(self, module):
        with open(os.path.join(self.root, "results.json"), "w") as handle:
            json.dump({"module": module, "result": "pass"}, handle)

    def test_clean_output_passes(self):
        self.write_results("dummy")
        self.assertEqual(find_problems(self.root), [])

    def test_symlink_to_file_outside_is_rejected(self):
        self.write_results("dummy")
        os.symlink(self.outside, os.path.join(self.root, "link"))
        self.assertTrue(any("symlink" in p for p in find_problems(self.root)))

    def test_symlinked_directory_is_rejected(self):
        self.write_results("dummy")
        os.symlink(self.tmp.name, os.path.join(self.root, "up"), target_is_directory=True)
        self.assertTrue(any("symlink" in p for p in find_problems(self.root)))

    def test_symlinked_results_file_is_rejected(self):
        os.symlink(self.outside, os.path.join(self.root, "results.json"))
        problems = find_problems(self.root)
        self.assertTrue(any("symlink" in p for p in problems))

    def test_module_name_with_path_is_rejected(self):
        self.write_results("../../evil")
        self.assertTrue(any("invalid module name" in p for p in find_problems(self.root)))

    def test_missing_results_is_rejected(self):
        self.assertEqual(find_problems(self.root), ["results.json missing"])

    def test_missing_directory_is_rejected(self):
        self.assertTrue(find_problems(os.path.join(self.tmp.name, "absent")))


if __name__ == "__main__":
    unittest.main()
