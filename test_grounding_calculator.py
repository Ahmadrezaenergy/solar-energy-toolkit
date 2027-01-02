import unittest
from grounding_calculator import calculate_grounding_screen


class GroundingCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.args = (100, 3, 16, 25, 16, 10, 0.2, 1.0)

    def test_estimates_single_rod_resistance(self):
        result = calculate_grounding_screen(*self.args)
        self.assertGreater(result["estimated_single_rod_resistance_ohm"], 0)
        self.assertLess(result["estimated_single_rod_resistance_ohm"], 25)

    def test_all_user_defined_screens_pass(self):
        self.assertTrue(calculate_grounding_screen(*self.args)["overall_screen_pass"])

    def test_electrode_target_failure(self):
        args = list(self.args); args[3] = 1
        self.assertFalse(calculate_grounding_screen(*args)["checks"]["electrode_resistance_pass"])

    def test_pe_size_failure(self):
        args = list(self.args); args[4], args[5] = 6, 10
        self.assertFalse(calculate_grounding_screen(*args)["checks"]["protective_earth_conductor_pass"])

    def test_bonding_continuity_failure(self):
        args = list(self.args); args[6], args[7] = 2, 1
        self.assertFalse(calculate_grounding_screen(*args)["checks"]["bonding_continuity_pass"])

    def test_rejects_zero_soil_resistivity(self):
        args = list(self.args); args[0] = 0
        with self.assertRaises(ValueError): calculate_grounding_screen(*args)

    def test_rejects_short_rod_geometry(self):
        args = list(self.args); args[1], args[2] = 0.05, 16
        with self.assertRaises(ValueError): calculate_grounding_screen(*args)

    def test_rejects_non_finite_input(self):
        args = list(self.args); args[0] = float("nan")
        with self.assertRaises(ValueError): calculate_grounding_screen(*args)


if __name__ == "__main__":
    unittest.main()
