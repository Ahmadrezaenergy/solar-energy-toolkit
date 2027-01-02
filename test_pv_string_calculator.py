import unittest

from pv_modules import PV_MODULES
from pv_string_calculator import calculate_pv_strings


class PVStringCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.module = PV_MODULES["Canadian Solar CS6W-590T (TOPHiKu6)"]

    def test_nominal_array_values(self):
        result = calculate_pv_strings(self.module, 10, 2, 300, 500, 600, 30)
        self.assertEqual(result["total_modules"], 20)
        self.assertEqual(result["array_power_w"], 11800)
        self.assertAlmostEqual(result["string_vmp_v"], 435)
        self.assertAlmostEqual(result["string_voc_stc_v"], 526)
        self.assertAlmostEqual(result["array_imp_a"], 27.14)
        self.assertAlmostEqual(result["array_isc_a"], 28.12)

    def test_limit_flags(self):
        result = calculate_pv_strings(self.module, 12, 3, 300, 500, 600, 30)
        self.assertFalse(result["mppt_vmp_in_range_stc"])
        self.assertFalse(result["voc_below_controller_limit_stc"])
        self.assertFalse(result["imp_below_controller_limit"])

    def test_invalid_mppt_window(self):
        with self.assertRaises(ValueError):
            calculate_pv_strings(self.module, 5, 1, 500, 300, 600, 20)

    def test_non_integer_module_count(self):
        with self.assertRaises(ValueError):
            calculate_pv_strings(self.module, 5.5, 1, 100, 500, 600, 20)


if __name__ == "__main__":
    unittest.main()
