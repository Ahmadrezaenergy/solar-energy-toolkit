import math
import unittest
from ac_cable_calculator import calculate_ac_cable_voltage_drop, recommend_ac_cable_size


class TestAcCableCalculator(unittest.TestCase):
    def test_single_phase_resistive_drop(self):
        result = calculate_ac_cable_voltage_drop(10, 20, 230, 4, conductor_temperature_c=20)
        self.assertAlmostEqual(result["voltage_drop_v"], 1.75)
        self.assertTrue(result["voltage_drop_pass"])

    def test_three_phase_factor(self):
        one = calculate_ac_cable_voltage_drop(10, 20, 400, 4, phase="single-phase", conductor_temperature_c=20)
        three = calculate_ac_cable_voltage_drop(10, 20, 400, 4, phase="three-phase", conductor_temperature_c=20)
        self.assertAlmostEqual(three["voltage_drop_v"] / one["voltage_drop_v"], math.sqrt(3) / 2)

    def test_temperature_increases_resistance(self):
        cold = calculate_ac_cable_voltage_drop(10, 20, 230, 4, conductor_temperature_c=20)
        hot = calculate_ac_cable_voltage_drop(10, 20, 230, 4, conductor_temperature_c=70)
        self.assertGreater(hot["voltage_drop_v"], cold["voltage_drop_v"])

    def test_reactance_component(self):
        no_x = calculate_ac_cable_voltage_drop(10, 20, 230, 4, power_factor=0.8)
        with_x = calculate_ac_cable_voltage_drop(10, 20, 230, 4, power_factor=0.8, reactance_ohm_per_km=0.2)
        self.assertGreater(with_x["voltage_drop_v"], no_x["voltage_drop_v"])

    def test_ampacity_screen(self):
        result = calculate_ac_cable_voltage_drop(20, 10, 230, 10, derated_ampacity_a=15)
        self.assertFalse(result["ampacity_pass"])

    def test_recommend_standard_size(self):
        result = recommend_ac_cable_size(20, 30, 230, max_drop_percent=3, conductor_temperature_c=70)
        self.assertIn(result["selected_area_mm2"], (1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240))
        self.assertTrue(result["voltage_drop_pass"])

    def test_reject_invalid_values(self):
        for kwargs in ({"current_a": 0}, {"one_way_length_m": -1}, {"voltage_v": 0},
                       {"conductor_area_mm2": 0}, {"power_factor": 0}, {"power_factor": 1.1},
                       {"conductor_temperature_c": math.nan}):
            args = dict(current_a=10, one_way_length_m=10, voltage_v=230, conductor_area_mm2=4)
            args.update(kwargs)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                calculate_ac_cable_voltage_drop(**args)


if __name__ == "__main__":
    unittest.main()
