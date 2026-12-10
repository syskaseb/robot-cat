import math
import unittest

from naciski import FEET, balance, pitch


class StaticTests(unittest.TestCase):
    def setUp(self):
        self.loads = dict.fromkeys(FEET, 1000)

    def test_equal_loads(self):
        x, y, margin = balance(self.loads, 4000, 0)
        self.assertAlmostEqual(x, -5.0915)
        self.assertAlmostEqual(y, 0)
        self.assertAlmostEqual(margin, 77.567)

    def test_front_left(self):
        self.loads["FL"] = 2000
        x, y, margin = balance(self.loads, 4998, 2)
        self.assertLess(x, -5.1)
        self.assertGreater(y, 0)
        self.assertAlmostEqual(margin, 77.567 - y)

    def test_oblique_rectangle(self):
        feet = dict(zip(FEET, [(-1, 0), (0, -1), (1, 0), (0, 1)]))
        self.assertAlmostEqual(balance(self.loads, 4000, 0, feet)[2], math.sqrt(0.5))

    def test_invalid_load_or_partial_support(self):
        for grams in (0, -1, 999, math.inf, math.nan):
            with self.assertRaises(ValueError):
                balance(dict(self.loads, RR=grams), 4000, 0)
        with self.assertRaises(ValueError):
            balance(self.loads, 4000, 0, dict(FEET, FL=FEET["FR"]))

    def test_pitch_reference(self):
        for angle, expected in [(-10, 3.052), (0, 2.591), (10, 2.051)]:
            self.assertAlmostEqual(pitch(438.1057, 59.1322, 65.7768, angle), expected, places=3)
        for angle in (11, math.nan):
            with self.assertRaises(ValueError):
                pitch(100, 10, 10, angle)
