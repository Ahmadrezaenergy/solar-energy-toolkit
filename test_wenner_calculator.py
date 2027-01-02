import unittest
from wenner_calculator import calculate_wenner_resistivity


class WennerCalculatorTests(unittest.TestCase):
    def test_known_result(self):
        result = calculate_wenner_resistivity(1.0, 15.9154943092, 0.05)
        self.assertAlmostEqual(result["apparent_resistivity_ohm_m"], 100.0, places=5)

    def test_shallow_electrode_assumption_flag(self):
        self.assertTrue(calculate_wenner_resistivity(1.0, 10, 0.05)["shallow_electrode_assumption_ok"])
        self.assertFalse(calculate_wenner_resistivity(0.5, 10, 0.05)["shallow_electrode_assumption_ok"])

    def test_zero_spacing_rejected(self):
        with self.assertRaises(ValueError):
            calculate_wenner_resistivity(0, 10)

    def test_zero_resistance_rejected(self):
        with self.assertRaises(ValueError):
            calculate_wenner_resistivity(1, 0)

    def test_zero_depth_rejected(self):
        with self.assertRaises(ValueError):
            calculate_wenner_resistivity(1, 10, 0)

    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            calculate_wenner_resistivity(float("nan"), 10)

    def test_infinite_resistance_rejected(self):
        with self.assertRaises(ValueError):
            calculate_wenner_resistivity(1, float("inf"))


if __name__ == "__main__":
    unittest.main()
