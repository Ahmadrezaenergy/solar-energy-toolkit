import unittest
from dc_device_protection import check_dc_protective_device


class DCDeviceProtectionTests(unittest.TestCase):
    def test_all_ratings_pass(self):
        result = check_dc_protective_device(60, 100, 40, 50, 70, 1500, 6000)
        self.assertTrue(result["overall_screen_pass"])

    def test_voltage_rating_too_low(self):
        result = check_dc_protective_device(60, 48, 20, 30, 40, 1000, 5000)
        self.assertFalse(result["voltage_rating_pass"])

    def test_device_current_must_fit_between_design_and_cable(self):
        result = check_dc_protective_device(48, 60, 40, 80, 70, 1000, 5000)
        self.assertFalse(result["current_coordination_pass"])

    def test_interrupting_capacity_must_cover_fault_current(self):
        result = check_dc_protective_device(48, 60, 20, 25, 40, 10000, 5000)
        self.assertFalse(result["interrupting_capacity_pass"])

    def test_zero_fault_current_not_accepted_as_verified(self):
        result = check_dc_protective_device(48, 60, 20, 25, 40, 0, 5000)
        self.assertFalse(result["interrupting_capacity_pass"])

    def test_invalid_pole_count_rejected(self):
        with self.assertRaises(ValueError):
            check_dc_protective_device(48, 60, 20, 25, 40, 1000, 5000, 0)


if __name__ == "__main__":
    unittest.main()
