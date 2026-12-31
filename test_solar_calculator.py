import unittest
from solar_calculator import (
    daily_energy_wh, monthly_energy_kwh, required_pv_w,
    battery_capacity_ah, inverter_size_va, controller_current_a,
    dc_cable_area_mm2, estimate_system,
)


class SolarCalculatorTests(unittest.TestCase):
    def test_daily_energy(self):
        self.assertEqual(daily_energy_wh([("Lamp", 10, 5), ("Fan", 50, 2)]), 150)

    def test_monthly_energy(self):
        self.assertEqual(monthly_energy_kwh(2000, 30), 60)

    def test_pv_estimate(self):
        self.assertAlmostEqual(required_pv_w(2000, 5, 0.75), 533.3333333)

    def test_battery_estimate(self):
        self.assertAlmostEqual(battery_capacity_ah(2000, 1, 24, 0.8, 0.9), 115.7407407)

    def test_inverter_estimate(self):
        self.assertAlmostEqual(inverter_size_va(500), 781.25)

    def test_controller_current(self):
        self.assertAlmostEqual(controller_current_a(1200, 24), 62.5)

    def test_cable_area(self):
        self.assertAlmostEqual(dc_cable_area_mm2(20, 5, 24, 3), 4.8611111)

    def test_invalid_sun_hours(self):
        with self.assertRaises(ValueError):
            required_pv_w(1000, 0)

    def test_invalid_efficiency(self):
        with self.assertRaises(ValueError):
            required_pv_w(1000, 5, 1.2)

    def test_full_estimate(self):
        result = estimate_system([("Lamp", 20, 5)], 5, 24)
        self.assertEqual(result.daily_load_wh, 100)
        self.assertGreater(result.controller_output_a, 0)


if __name__ == "__main__":
    unittest.main()
