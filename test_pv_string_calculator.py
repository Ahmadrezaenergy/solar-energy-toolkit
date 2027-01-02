import unittest
from pv_modules import PV_MODULES, validate_custom_module
from pv_string_calculator import calculate_pv_strings, estimate_cell_temperature, estimate_cell_temperature_range

class PVStringCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.module = PV_MODULES["Canadian Solar CS6W-590T (TOPHiKu6)"]

    def test_nmot_temperature_estimate_at_reference_conditions(self):
        self.assertAlmostEqual(estimate_cell_temperature(20, 800, 41), 41)
        self.assertAlmostEqual(estimate_cell_temperature(20, 800, 42), 42)

    def test_nmot_temperature_estimate_scales_with_irradiance(self):
        self.assertAlmostEqual(estimate_cell_temperature(30, 400, 41), 40.5)
        self.assertAlmostEqual(estimate_cell_temperature(30, 0, 41), 30)

    def test_nmot_uncertainty_range(self):
        low, high = estimate_cell_temperature_range(20, 800, 41)
        self.assertAlmostEqual(low, 38)
        self.assertAlmostEqual(high, 44)

    def test_nmot_uncertainty_scales_with_irradiance(self):
        low, high = estimate_cell_temperature_range(30, 400, 41)
        self.assertAlmostEqual(low, 39)
        self.assertAlmostEqual(high, 42)

    def test_invalid_nmot_tolerance_rejected(self):
        with self.assertRaises(ValueError):
            estimate_cell_temperature_range(20, 800, 41, -1)

    def test_noct_temperature_range_with_two_degree_tolerance(self):
        low, high = estimate_cell_temperature_range(20, 800, 43, 2)
        self.assertAlmostEqual(low, 41)
        self.assertAlmostEqual(high, 45)

    def test_added_catalogue_models_have_explicit_thermal_ratings(self):
        jinko = PV_MODULES["Jinko Tiger Neo JKM585N-72HL4-BDV"]
        trina = PV_MODULES["Trina Vertex N TSM-NEG19RC.20 620W"]
        self.assertEqual(jinko["thermal_rating_type"], "NOCT")
        self.assertEqual(jinko["thermal_rating_c"], 45.0)
        self.assertEqual(jinko["thermal_rating_tolerance_c"], 2.0)
        self.assertEqual(trina["thermal_rating_type"], "NOCT")
        self.assertEqual(trina["thermal_rating_c"], 43.0)
        self.assertEqual(trina["thermal_rating_tolerance_c"], 2.0)

    def test_custom_module_validation_accepts_valid_data(self):
        module = {
            "pmax_w": 500, "vmp_v": 40, "imp_a": 12.5,
            "voc_v": 49, "isc_a": 13.2,
            "max_series_fuse_a": 25, "max_system_voltage_v": 1500,
            "thermal_rating_c": 45, "thermal_rating_type": "NOCT",
            "thermal_rating_tolerance_c": 2,
            "temp_coeff_voc_pct_c": -0.25, "temp_coeff_vmp_pct_c": None,
        }
        self.assertIs(validate_custom_module(module), module)

    def test_custom_module_rejects_vmp_not_below_voc(self):
        module = {
            "pmax_w": 500, "vmp_v": 50, "imp_a": 12,
            "voc_v": 49, "isc_a": 13,
            "max_series_fuse_a": 25, "max_system_voltage_v": 1500,
            "thermal_rating_c": 45, "thermal_rating_type": "NOCT",
            "thermal_rating_tolerance_c": 2,
        }
        with self.assertRaises(ValueError):
            validate_custom_module(module)

    def test_custom_module_rejects_invalid_thermal_type(self):
        module = {
            "pmax_w": 500, "vmp_v": 40, "imp_a": 12,
            "voc_v": 49, "isc_a": 13,
            "max_series_fuse_a": 25, "max_system_voltage_v": 1500,
            "thermal_rating_c": 45, "thermal_rating_type": "UNKNOWN",
            "thermal_rating_tolerance_c": 2,
        }
        with self.assertRaises(ValueError):
            validate_custom_module(module)
    def test_invalid_irradiance_rejected(self):
        with self.assertRaises(ValueError):
            estimate_cell_temperature(20, 1600, 41)

    def test_nominal_array_values(self):
        r = calculate_pv_strings(self.module, 10, 2, 300, 500, 600, 30)
        self.assertEqual(r["total_modules"], 20)
        self.assertEqual(r["array_power_w"], 11800)
        self.assertAlmostEqual(r["string_vmp_v"], 435)
        self.assertAlmostEqual(r["string_voc_stc_v"], 526)
        self.assertAlmostEqual(r["array_imp_a"], 27.14)
        self.assertAlmostEqual(r["array_isc_a"], 28.12)

    def test_temperature_effect_on_voc(self):
        r = calculate_pv_strings(self.module, 10, 2, 300, 500, 600, 30, -10, 70)
        self.assertGreater(r["voc_cold_v"], r["string_voc_stc_v"])
        self.assertLess(r["voc_hot_v"], r["string_voc_stc_v"])

    def test_vmp_not_guessed_without_datasheet_coefficient(self):
        r = calculate_pv_strings(self.module, 10, 2, 300, 500, 600, 30)
        self.assertFalse(r["vmp_temp_check_available"])
        self.assertIsNone(r["vmp_hot_v"])

    def test_manual_vmp_coefficient(self):
        r = calculate_pv_strings(self.module, 10, 2, 300, 500, 600, 30,
                                 vmp_temp_coeff_pct_c=-0.30)
        self.assertTrue(r["vmp_temp_check_available"])
        self.assertLess(r["vmp_hot_v"], r["string_vmp_v"])

    def test_cold_voc_limit(self):
        r = calculate_pv_strings(self.module, 12, 1, 300, 600, 600, 20, -20, 70)
        self.assertFalse(r["voc_below_controller_limit_cold"])

    def test_invalid_mppt_window(self):
        with self.assertRaises(ValueError):
            calculate_pv_strings(self.module, 5, 1, 500, 300, 600, 20)

    def test_non_integer_module_count(self):
        with self.assertRaises(ValueError):
            calculate_pv_strings(self.module, 5.5, 1, 100, 500, 600, 20)

    def test_invalid_temperature_range(self):
        with self.assertRaises(ValueError):
            calculate_pv_strings(self.module, 5, 1, 100, 500, 600, 20, 70, -10)

if __name__ == "__main__":
    unittest.main()
