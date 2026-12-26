"""The test runner reports every failure, and CI runs it."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MODULE = "import unittest\nclass T(unittest.TestCase):\n    def test_it(self): self.assertTrue(%s)\n"


class RunTestsTests(unittest.TestCase):
    def run_modules(self, **modules):
        with tempfile.TemporaryDirectory() as directory:
            for name, text in modules.items():
                (Path(directory) / f"{name}.py").write_text(text)
            return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/run_tests.py"), "--tests", directory],
                                  capture_output=True, text=True)

    def test_success(self):
        result = self.run_modules(test_a=MODULE % "True", test_b=MODULE % "True")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("2 tests in 2 modules, 0 modules failed", result.stdout)

    def test_a_failure_is_shown_and_fails_the_run(self):
        result = self.run_modules(test_a=MODULE % "True", test_b=MODULE % "False")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL test_b.py", result.stdout)
        self.assertIn("AssertionError", result.stdout)

    def test_modules_that_do_not_load_or_have_no_tests_fail(self):
        for text in ("import nothing_like_this\n", "", "import os\nos._exit(0)\n"):
            with self.subTest(text=text):
                self.assertEqual(self.run_modules(test_a=text).returncode, 1)

    def test_no_modules_fail(self):
        self.assertNotEqual(self.run_modules().returncode, 0)

    def test_ci_runs_all_tests_before_deploying(self):
        workflow = (ROOT / ".github/workflows/grapharch.yml").read_text()
        self.assertIn("scripts/run_tests.py", workflow)
        self.assertIn("needs: [tests, reference]", workflow)


if __name__ == "__main__":
    unittest.main()
