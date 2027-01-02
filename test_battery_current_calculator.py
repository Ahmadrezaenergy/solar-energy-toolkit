import unittest
from battery_current_calculator import calculate_battery_current_limits


class BatteryCurrentCalculatorTests(unittest.TestCase):
    def test_current_limits_and_load_current(self):
        result = calculate_battery_current_limits(24, 200, 1000, 0.9, 0.2, 0.5)
        self.assertAlmostEqual(result["required_discharge_current_a"], 1000 / 0.9 / 24)
        self.assertAlmostEqual(result["maximum_charge_current_a"], 40)
        self.assertAlmostEqual(result["maximum_discharge_current_a"], 100)
        self.assertTrue(result["discharge_within_limit"])

    def test_discharge_limit_exceeded(self):
        result = calculate_battery_current_limits(12, 100, 1500, 0.9, 0.2, 0.5)
        self.assertFalse(result["discharge_within_limit"])

    def test_zero_load_is_valid(self):
        result = calculate_battery_current_limits(24, 100, 0, 0.9, 0.1, 0.5)
        self.assertEqual(result["required_discharge_current_a"], 0)

    def test_invalid_efficiency_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_current_limits(24, 100, 500, 1.2, 0.1, 0.5)

    def test_missing_charge_c_rate_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_current_limits(24, 100, 500, 0.9, 0, 0.5)

    def test_negative_load_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_current_limits(24, 100, -10, 0.9, 0.1, 0.5)


if __name__ == "__main__":
    unittest.main()
