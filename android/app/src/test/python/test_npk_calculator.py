import unittest

import npk_calculator


class NpkCalculatorTests(unittest.TestCase):
    def test_mix_and_elemental_conversions(self):
        result = npk_calculator.calculate({
            "n": 20, "p": 20, "k": 20, "dose": 0.5, "volume": 10,
        })
        self.assertEqual(result["grams"], 5)
        self.assertEqual(result["ppm"], {"n": 100, "p": 100, "k": 100})
        self.assertAlmostEqual(result["elemental"]["p"], 43.64)
        self.assertAlmostEqual(result["elemental"]["k"], 83.02)

    def test_target_and_area_unit_conversions(self):
        result = npk_calculator.calculate({
            "n": 20, "p": 20, "k": 20, "targetElement": "p", "target": 100,
            "area": 1, "areaMode": "ha", "rate": 200, "rateMode": "kgha",
            "waterRate": 1,
        })
        self.assertEqual(result["target"]["dose"], 0.5)
        self.assertEqual(result["area"]["areaM2"], 10000)
        self.assertEqual(result["area"]["rateGm2"], 20)
        self.assertEqual(result["area"]["fertilizerKg"], 200)

    def test_label_parser_accepts_comma_decimals_and_trace_microelements(self):
        result = npk_calculator.parse_label("NPK 10,5-52-10; iron traces")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["n"], 10.5)
        self.assertEqual(result["micros"]["fe"], "trace")
        self.assertTrue(result["traceFound"])

    def test_label_parser_rejects_percentages_over_100(self):
        self.assertEqual(npk_calculator.parse_label("120-20-20")["status"], "invalid")

    def test_invalid_dilution_does_not_return_plausible_amounts(self):
        result = npk_calculator.calculate({
            "stock": 1, "workDose": 2, "workVolume": 10,
        })
        self.assertIsNone(result["dilution"]["stockMl"])
        self.assertIsNone(result["dilution"]["waterMl"])


if __name__ == "__main__":
    unittest.main()
