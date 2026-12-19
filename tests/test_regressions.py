import math
import re
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PLATFORM_FILES = [
    PROJECT_ROOT / "dave_android.py",
    PROJECT_ROOT / "dave_linux.py",
    PROJECT_ROOT / "dave_macos.py",
    PROJECT_ROOT / "dave_windows.py",
    PROJECT_ROOT / "dave" / "dave_android.py",
    PROJECT_ROOT / "dave" / "dave_linux.py",
    PROJECT_ROOT / "dave" / "dave_macos.py",
    PROJECT_ROOT / "dave" / "dave_windows.py",
]


class RegressionTests(unittest.TestCase):
    def test_pressure_uses_area_and_handles_zero_area(self) -> None:
        import dave

        self.assertEqual(dave.pressure(10, 2), 5.0)
        self.assertEqual(dave.pressure(10, 0), "Division by zero")

    def test_materials_composition_analysis_returns_weight_results(self) -> None:
        import dave

        result = dave.materials_composition_analysis("H2O")

        self.assertNotIn("molecular_weight_error", result)
        self.assertNotIn("weight_percent_error", result)
        self.assertAlmostEqual(result["molecular_weight"], 18.015)
        self.assertAlmostEqual(sum(result["weight_percent"].values()), 100.0)

    def test_balance_returns_smallest_integer_coefficients(self) -> None:
        import dave

        cases = {
            "H2 + O2 -> H2O": "2H2 + O2 -> 2H2O",
            "CH4 + O2 -> CO2 + H2O": "CH4 + 2O2 -> CO2 + 2H2O",
            "Fe + O2 -> Fe2O3": "4Fe + 3O2 -> 2Fe2O3",
            "KClO3 -> KCl + O2": "2KClO3 -> 2KCl + 3O2",
            "C3H8 + O2 -> CO2 + H2O": "C3H8 + 5O2 -> 3CO2 + 4H2O",
        }

        for reaction, expected in cases.items():
            with self.subTest(reaction=reaction):
                self.assertEqual(dave.balance(reaction), expected)

    def test_balance_rejects_invalid_reactions(self) -> None:
        import dave

        with self.assertRaises(ValueError):
            dave.balance("H2 + O2")
        with self.assertRaises(ValueError):
            dave.balance("H2 -> O2")

    def test_chemicals_gas_density_uses_molecular_weight(self) -> None:
        import dave

        fake_chemicals = types.ModuleType("chemicals")
        fake_chemicals.MW = lambda casrn: 18.01528

        with patch.dict(sys.modules, {"chemicals": fake_chemicals}):
            density = dave.chemicals_gas_density("7732-18-5", 300, 101325)

        expected = 101325 * (18.01528 / 1000.0) / (8.31446261815324 * 300)
        self.assertTrue(math.isclose(density, expected, rel_tol=1e-12))

    def test_elemental_uses_deferred_annotations_for_python_310(self) -> None:
        source = (PROJECT_ROOT / "dave" / "Dave" / "elemental.py").read_text()

        self.assertTrue(source.startswith("from __future__ import annotations\n"))

    def test_all_platform_copies_contain_fixes(self) -> None:
        for path in PLATFORM_FILES:
            text = path.read_text()
            with self.subTest(path=path.relative_to(PROJECT_ROOT)):
                self.assertIn("return force_value / area", text)
                self.assertIsNone(re.search(r"return force_value / are\b", text))
                self.assertIn(
                    "ys = np.real(np.array(f(xs), dtype=np.complex128))", text
                )
                self.assertIn("if np.ndim(ys) == 0:", text)
                self.assertNotIn("np.array(ys, dtype=np.complex128)", text)
                self.assertNotIn("chemical_molecular_weight(", text)
                self.assertNotIn("chemical_weight_percent(", text)
                self.assertNotIn("chemicals_molecular_weight(", text)
                self.assertNotIn("from chemicals import rho_gas", text)
                self.assertIn("from chemicals import MW", text)
                self.assertIn("matrix.nullspace()", text)
                self.assertNotIn("# build atom matrix", text)


if __name__ == "__main__":
    unittest.main()
