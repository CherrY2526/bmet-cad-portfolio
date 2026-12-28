import unittest
from electrical_calculator import circuit_measurements, convert_current


class CalculatorTests(unittest.TestCase):
    def test_known_values(self):
        result = circuit_measurements(5, 10, 510)
        self.assertAlmostEqual(result["resistance_ohm"], 500)
        self.assertAlmostEqual(result["power_w"], 0.05)
        self.assertAlmostEqual(result["percent_difference"], 1000 / 510)

    def test_conversion(self):
        self.assertAlmostEqual(convert_current(125)["milliamps"], 0.125)
        self.assertAlmostEqual(convert_current(125)["amps"], 0.000125)

    def test_invalid(self):
        for value in (0, -1, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                circuit_measurements(5, value)


if __name__ == "__main__":
    unittest.main()
