import unittest
from dc_protection_calculator import calculate_dc_cable_and_fuse


class DCCableProtectionTests(unittest.TestCase):
    def test_selects_standard_size_and_checks_drop(self):
        result = calculate_dc_cable_and_fuse(40, 2, 24, 3, 80, 1.25, 60)
        self.assertEqual(result["selected_area_mm2"], 6)
        self.assertLessEqual(result["actual_drop_percent"], 3)
        self.assertTrue(result["fuse_check"]["screen_pass"])

    def test_fuse_above_cable_ampacity_fails_screen(self):
        result = calculate_dc_cable_and_fuse(40, 2, 24, 3, 50, 1.25, 60)
        self.assertFalse(result["fuse_check"]["screen_pass"])

    def test_reports_no_fuse_if_no_rating_fits(self):
        result = calculate_dc_cable_and_fuse(80, 2, 24, 3, 70, 1.25)
        self.assertIsNone(result["suggested_fuse_a"])

    def test_rejects_zero_ampacity(self):
        with self.assertRaises(ValueError):
            calculate_dc_cable_and_fuse(20, 2, 24, 3, 0)

    def test_rejects_negative_fuse(self):
        with self.assertRaises(ValueError):
            calculate_dc_cable_and_fuse(20, 2, 24, 3, 50, fuse_rating_a=-1)

    def test_rejects_too_small_voltage_drop_limit(self):
        with self.assertRaises(ValueError):
            calculate_dc_cable_and_fuse(20, 2, 24, 100, 50)


if __name__ == "__main__":
    unittest.main()
