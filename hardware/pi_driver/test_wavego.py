"""Cross-check physical leg coordinates against independent CAD axis rotations."""
import itertools
import json
import math
from pathlib import Path
import subprocess
import unittest

from wavego import LEGS, Leg


def source(path):
    root = Path(__file__).resolve().parents[2]
    file = root / path
    if file.exists():
        return json.loads(file.read_bytes())
    return json.loads(subprocess.check_output(["git", "show", "HEAD:" + path], cwd=root))


def axis_turn(point, origin, axis, theta):
    x, y, z = (p - o for p, o in zip(point, origin))
    i, j, k = axis
    c, s = math.cos(theta), math.sin(theta)
    projection = (1 - c) * (i*x + j*y + k*z)
    return (
        origin[0] + x*c + (j*z - k*y)*s + i*projection,
        origin[1] + y*c + (k*x - i*z)*s + j*projection,
        origin[2] + z*c + (i*y - j*x)*s + k*projection,
    )


class WavegoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = source(
            "hardware/cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/"
            "day16-whole-power-entry-and-full-CSI/rough-mass-readonly/rough-mass-and-leg-levers.json"
        )
        cls.looms = source("hardware/electronics/full-cat/w5-leg-source-map-r1/interface.json")["looms"]

    def test_assembly_axes_and_physical_order(self):
        for name in LEGS:
            leg = Leg(name)
            codes = [row["cad_code"] for row in self.looms if row["loom"][:2] == name]
            self.assertEqual(len(codes), 3)
            code = codes[0]
            self.assertEqual(codes, [code]*3)
            specs = {row["stage"]: row for row in self.data["all12_axes"]
                     if row["leg_source_name"] == code}
            foot = self.data["feet_current_neutral"][code]["point_mm"]
            self.assertLess(math.dist(foot, leg.points[-1]), 1e-6)
            for angles in itertools.product((-0.3, -0.07, 0, 0.1, 0.25), repeat=3):
                point = foot
                for index in (3, 2, 1):
                    spec = specs[index]
                    point = axis_turn(point, spec["actual_axis_point_mm"],
                                      spec["unit_axis"], angles[index-1])
                self.assertLess(math.dist(leg.forward(angles), point), 1e-6)
                self.assertLess(math.dist(leg.inverse(point), angles), 1e-7)

    def test_physical_offsets(self):
        for name in LEGS:
            leg = Leg(name)
            x, y, z = leg.points[-1]
            self.assertLess(math.dist(leg.offset(), (0, 0, 0)), 1e-12)
            self.assertLess(math.dist(leg.forward(leg.offset(8, -2, 10)),
                                      (x-8, y-2, z+10)), 1e-8)

    def test_invalid_targets(self):
        leg = Leg("FL")
        for point in (leg.points[0], (1000, 1000, 0), (0, math.nan, 0)):
            with self.assertRaises(ValueError):
                leg.inverse(point)
        with self.assertRaises(ValueError):
            leg.forward([math.inf, 0, 0])
        with self.assertRaises(ValueError):
            Leg("front")
