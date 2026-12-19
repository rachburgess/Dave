import os
import subprocess
import sys
import unittest
from pathlib import Path


class PackageImportTests(unittest.TestCase):
    def test_import_dave_exposes_calculator_api(self) -> None:
        import dave

        self.assertEqual(dave.VERSION, "1.0.5")
        self.assertTrue(callable(dave.bmi))
        self.assertAlmostEqual(dave.bmi(70, 1.75), 22.857142857142858)
        self.assertEqual(dave.summation("k**2", 1, 5, "k"), 55)
        self.assertIn("bmi", dave.variables)

    def test_import_dave_exposes_elemental_api(self) -> None:
        from dave.Dave import execute_source, run_file

        self.assertTrue(callable(execute_source))
        self.assertTrue(callable(run_file))

    def test_restored_calculator_helpers(self) -> None:
        import dave

        self.assertEqual(dave.unit_convert(100, "cm", "m"), 1.0)
        self.assertEqual(dave.base_convert("FF", 16, 2), "11111111")
        self.assertEqual(dave.base_convert("0.2", 3, 10), "0.666666666667")
        self.assertEqual(dave.normal_cdf(0), 0.5)
        self.assertEqual(dave.derivative_at("x**2", "x", 2), 4)
        self.assertEqual(dave.variables["Ans"], dave.variables["ans"])

    def test_help_answers_topic_questions(self) -> None:
        from dave import dave_macos

        answer = dave_macos._answer_help_question("convert hex to binary")
        self.assertIn("Base conversion", answer)
        self.assertIn("base_convert_number", answer)

    def test_import_dave_without_readline(self) -> None:
        project_root = Path(__file__).resolve().parents[1]
        code = """\
import sys
import importlib.abc

class BlockReadline(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "readline":
            raise ImportError("blocked for Windows simulation")

sys.modules.pop("readline", None)
sys.meta_path.insert(0, BlockReadline())
import dave
assert dave.dave_macos.readline is None
print("readline fallback ok", dave.unit_convert(100, "cm", "m"))
"""
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            filter(None, [str(project_root), env.get("PYTHONPATH", "")])
        )
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=project_root,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("readline fallback ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
