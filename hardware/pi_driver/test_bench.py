"""Round-trip bench measurements without Linux, ROS or devices."""
import io
import math
from pathlib import Path
import unittest

import bench
from calibration import LEGS, MG, calibration


PCA = dict(address=64, prescale=121, period_us=20000)


def sample():
    rows = [";".join(bench.FIELDS)]
    for i, name in enumerate(LEGS):
        rows.append(f"{name};ticks;-9,5;12;0;5;2100;1850;{i+1};42;80;4")
    for name in MG:
        rows.append(f"{name};us;-10;10;0;4;1410;1590;;;;")
    return "\n".join(rows)


class BenchTest(unittest.TestCase):
    def test_blank_matches_published_sheet(self):
        stream = io.StringIO()
        bench.blank(stream)
        sheet = Path(__file__).with_name("pomiary.csv").read_text(encoding="utf-8")
        self.assertEqual(stream.getvalue(), sheet)
        with self.assertRaisesRegex(ValueError, "FL1/min_deg"):
            bench.parse(io.StringIO(sheet), PCA)

    def test_reverse_direction_and_decimal_comma(self):
        cfg = bench.parse(io.StringIO(sample()), PCA)
        axes = calibration(cfg)
        self.assertAlmostEqual(axes["FR1"].lo, math.radians(-9.5))
        self.assertEqual(axes["RR3"].address, 12)
        self.assertEqual(axes["TY"].raw(0), 1500)
        self.assertLess(axes["FL2"].raw(.1), axes["FL2"].raw(0))

    def test_reject_ambiguous_sheet(self):
        for old, new in (("FL1", "FL2"), ("HY;us", "HY;ticks"), ("1590;;;;", "1590;1;;;"),
                         ("2100", "4096"), ("-9,5", "nan"), (";12;0;", ";12;0;;")):
            with self.subTest(old=old), self.assertRaises(ValueError):
                bench.parse(io.StringIO(sample().replace(old, new, 1)), PCA)
        with self.assertRaisesRegex(ValueError, "missing axes: TY"):
            bench.parse(io.StringIO(sample().rsplit("\n", 1)[0]), PCA)
