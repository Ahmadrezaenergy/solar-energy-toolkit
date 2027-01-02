import math
import unittest

from ac_short_circuit_calculator import check_ac_short_circuit_protection


class TestAcShortCircuitCalculator(unittest.TestCase):
    def test_all_checks_pass(self):
        result = check_ac_short_circuit_protection(3000, 0.1, 10, 115, 6, 400, 230)
        self.assertTrue(result["conductor_withstand_pass"])
        self.assertTrue(result["device_breaking_capacity_pass"])
        self.assertTrue(result["device_voltage_rating_pass"])
        self.assertTrue(result["overall_screen_pass"])

    def test_conductor_withstand_fails(self):
        result = check_ac_short_circuit_protection(10000, 1, 2.5, 115, 16, 400, 230)
        self.assertFalse(result["conductor_withstand_pass"])
        self.assertFalse(result["overall_screen_pass"])

    def test_breaking_capacity_fails(self):
        result = check_ac_short_circuit_protection(12000, 0.1, 16, 115, 6, 400, 230)
        self.assertFalse(result["device_breaking_capacity_pass"])

    def test_voltage_rating_fails(self):
        result = check_ac_short_circuit_protection(1000, 0.1, 10, 115, 6, 230, 400)
        self.assertFalse(result["device_voltage_rating_pass"])

    def test_adiabatic_limit(self):
        result = check_ac_short_circuit_protection(1000, 1, 10, 115, 6, 400, 230)
        self.assertAlmostEqual(result["allowable_fault_current_a"], 1150)
        self.assertAlmostEqual(result["required_i2t_a2s"], 1_000_000)
        self.assertAlmostEqual(result["conductor_i2t_limit_a2s"], 1_322_500)

    def test_reject_non_finite(self):
        with self.assertRaises(ValueError):
            check_ac_short_circuit_protection(math.inf, 0.1, 10, 115, 6, 400, 230)

    def test_reject_zero_and_negative(self):
        for args in (
            (0, 0.1, 10, 115, 6, 400, 230),
            (1000, 0, 10, 115, 6, 400, 230),
            (1000, 0.1, -1, 115, 6, 400, 230),
            (1000, 0.1, 10, 0, 6, 400, 230),
            (1000, 0.1, 10, 115, 0, 400, 230),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_ac_short_circuit_protection(*args)


if __name__ == "__main__":
    unittest.main()
