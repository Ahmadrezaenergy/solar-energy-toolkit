import unittest
from battery_bank_calculator import calculate_battery_bank


class BatteryBankCalculatorTests(unittest.TestCase):
    def test_24v_bank_from_12v_100ah_batteries(self):
        result = calculate_battery_bank(24, 180, 12, 100, 0.8)
        self.assertEqual(result["series_batteries"], 2)
        self.assertEqual(result["parallel_strings"], 2)
        self.assertEqual(result["total_batteries"], 4)
        self.assertEqual(result["installed_capacity_ah"], 200)
        self.assertAlmostEqual(result["nominal_energy_kwh"], 4.8)
        self.assertAlmostEqual(result["usable_energy_kwh"], 3.84)

    def test_48v_bank_with_12v_batteries(self):
        result = calculate_battery_bank(48, 250, 12, 100)
        self.assertEqual(result["series_batteries"], 4)
        self.assertEqual(result["parallel_strings"], 3)
        self.assertEqual(result["total_batteries"], 12)

    def test_exact_capacity_uses_no_extra_parallel_string(self):
        result = calculate_battery_bank(24, 200, 12, 100)
        self.assertEqual(result["parallel_strings"], 2)

    def test_incompatible_voltage_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_bank(24, 100, 7, 100)

    def test_battery_voltage_above_system_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_bank(12, 100, 24, 100)

    def test_invalid_capacity_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_bank(24, 100, 12, 0)

    def test_invalid_dod_rejected(self):
        with self.assertRaises(ValueError):
            calculate_battery_bank(24, 100, 12, 100, 0)


if __name__ == "__main__":
    unittest.main()
