import math
import unittest

from support import evaluate, support
from wavego import LEGS, Leg


class SupportTests(unittest.TestCase):
    def test_force_arms_by_virtual_work(self):
        for name in LEGS:
            leg = Leg(name)
            for q in [(0, 0, 0), (0.12, -0.25, 0.3), (-0.12, 0.15, -0.08)]:
                for i, arm in enumerate(leg.levers(q)):
                    plus, minus = list(q), list(q)
                    plus[i] += 1e-5
                    minus[i] -= 1e-5
                    derivative = (leg.forward(plus)[2] - leg.forward(minus)[2]) / 2e-5
                    self.assertAlmostEqual(arm, abs(derivative), places=6)

    def test_reactions(self):
        triangle = {"A": (0, 0), "B": (30, 0), "C": (0, 20)}
        for order in [triangle, dict(reversed(triangle.items()))]:
            weights, margin = support(order, (6, 5))
            self.assertEqual(weights, {"A": 0.55, "B": 0.2, "C": 0.25})
            self.assertEqual(margin, 5)
            self.assertEqual(support(order, (15, 10))[1], 0)
            self.assertLess(support(order, (-1, 2))[1], 0)

    def test_nominal_load(self):
        for raised in LEGS:
            angles = {k: (0, 0, 0) for k in LEGS if k != raised}
            margin, loads, moments = evaluate(angles, (-1, 6), 4.06)
            if raised.endswith("L"):
                self.assertLess(margin, 0)
                self.assertFalse(loads)
                self.assertFalse(moments)
            else:
                self.assertGreater(margin, 0)
                self.assertAlmostEqual(sum(loads.values()), 4.06)
                self.assertGreater(max(m[2] for m in moments.values()), 14)

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            support({"A": (0, 0), "B": (1, 1), "C": (2, 2)}, (0, 0))
        angles = {k: (0, 0, 0) for k in LEGS[:3]}
        with self.assertRaises(ValueError):
            evaluate(angles, (0, 0), math.nan)
        angles["FL"] = (0, 0, 0.05)
        with self.assertRaises(ValueError):
            evaluate(angles, (0, 0), 4)
