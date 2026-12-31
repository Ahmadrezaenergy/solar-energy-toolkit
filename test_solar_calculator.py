import unittest

from solar_calculator import (
    daily_energy_wh,
    required_pv_w,
    battery_capacity_ah,
    inverter_size_va,
)


class SolarCalculatorTests(unittest.TestCase):
    def test_daily_energy(self):
        self.assertEqual(daily_energy_wh([("Lamp", 10, 5), ("Fan", 50, 2)]), 150)

    def test_pv_estimate(self):
        self.assertAlmostEqual(required_pv_w(2000, 5, 0.75), 2000 / 3.75)

    def test_battery_estimate(self):
        self.assertAlmostEqual(
            battery_capacity_ah(2000, 1, 24, 0.8, 0.9),
            2000 / (0.8 * 0.9 * 24),
        )

    def test_inverter_estimate(self):
        self.assertAlmostEqual(inverter_size_va(500), 500 * 1.25 / 0.8)

    def test_invalid_sun_hours(self):
        with self.assertRaises(ValueError):
            required_pv_w(1000, 0)


if __name__ == "__main__":
    unittest.main()
