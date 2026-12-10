import math
import unittest
from dataclasses import replace

from calibration import Axis, LEGS
from step_check import Trial, assess, frames
from wavego import Leg


class StepTests(unittest.TestCase):
    def setUp(self):
        self.trial = Trial(0, 0, 26, 18, 8, 1)
        self.axes = {name: Axis(name, i, -0.5, 0.5, 1500, 2500, 0, 1, 42, 70, 5)
                     for i, name in enumerate(LEGS)}

    def test_return_and_support_contacts(self):
        seq = list(frames("FL", self.trial))
        self.assertEqual(len(seq), 401)
        self.assertEqual(seq[0][1], seq[-1][1])
        for time, angles in seq:
            for leg, q in angles.items():
                foot = Leg(leg)
                x, y, z = foot.forward(q)
                nx, ny, nz = foot.points[-1]
                if 1 <= time <= 3:
                    self.assertAlmostEqual(x, nx - 26)
                    self.assertAlmostEqual(y, ny + 18)
                if leg != "FL" or time <= 1 or time >= 3:
                    self.assertAlmostEqual(z, nz)
                elif time == 2:
                    self.assertAlmostEqual(z, nz + 8)
                else:
                    self.assertGreater(z, nz)

    def test_rate_and_calibration(self):
        (margin, _, _), _, rate, joint = assess("FL", self.trial, (-1, 6), 4.06, self.axes)
        self.assertGreater(margin, 25)
        self.assertEqual(joint, "FL2")
        self.axes[joint] = replace(self.axes[joint], rate=rate * 0.75)
        with self.assertRaisesRegex(ValueError, "rad/s"):
            assess("FL", self.trial, (-1, 6), 4.06, self.axes)
        assess("FL", replace(self.trial, seconds=2), (-1, 6), 4.06, self.axes)
        self.axes["FR1"] = replace(self.axes["FR1"], lo=-0.001, hi=0.001)
        with self.assertRaisesRegex(ValueError, "FR1"):
            assess("FL", self.trial, (-1, 6), 4.06, self.axes)

    def test_failures(self):
        for value in (0, math.nan, math.inf):
            with self.assertRaises(ValueError):
                replace(self.trial, seconds=value)
        with self.assertRaises(ValueError):
            assess("FL", replace(self.trial, height=200), (-1, 6), 4.06)
        no_shift = replace(self.trial, longitudinal=0, lateral=0)
        (margin, _, torques), *_ = assess("FL", no_shift, (-1, 6), 4.06)
        self.assertLess(margin, 0)
        self.assertFalse(torques)
