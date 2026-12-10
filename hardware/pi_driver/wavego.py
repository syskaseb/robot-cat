"""Neutral WAVEGO leg kinematics in CAD mm, with physical leg names.

Zero is the assembled pose. Angles are right-handed offsets in radians about
the three CAD horn axes, not absolute encoder values or Gazebo joint angles.
The foot is a fixed point on the neutral bracket, without rolling contact.
"""
import math
from dataclasses import dataclass

LEGS = ("FL", "FR", "RL", "RR")
TILT = math.atan2(0.1391697939036048, 0.9902685335124145)


def rotate(angle, a, b):
    c, s = math.cos(angle), math.sin(angle)
    return c * a - s * b, s * a + c * b


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


@dataclass(frozen=True)
class Leg:
    name: str

    def __post_init__(self):
        if self.name not in LEGS:
            raise ValueError(f"Unknown leg {self.name}")

    @property
    def side(self):
        return 1 if self.name[1] == "L" else -1

    @property
    def front(self):
        return 1 if self.name[0] == "F" else -1

    @property
    def points(self):
        # W5 swaps historic CAD front/rear names. CAD X points toward the tail.
        s = self.side
        f = self.front
        hip = 21 - f * 109.81
        thigh = hip - f * 15.587566461
        knee = thigh + 49.766763252
        return (
            (hip, s * 16, 18.51),
            (thigh, s * 60.484025015, 12.258177993),
            (knee, s * 79.516061453, -80.070562737),
            (knee - 75.858104307, s * 77.566842046, -168.319153840),
        )

    def aligned(self, point):
        """Undo the nominal axis tilt, relative to the hip."""
        hip = self.points[0]
        x, y, z = (p - h for p, h in zip(point, hip))
        return x, *rotate(self.side * TILT, y, z)

    def forward(self, angles):
        roll, upper, lower = angles
        if not all(map(math.isfinite, (roll, upper, lower))):
            raise ValueError("Invalid joint angle")
        hip, thigh, knee, foot = self.points
        tx, _, tz = self.aligned(thigh)
        kx, _, kz = self.aligned(knee)
        fx, lateral, fz = self.aligned(foot)
        dx, dz = rotate(-self.side * lower, fx - kx, fz - kz)
        x, z = rotate(self.side * upper, kx + dx - tx, kz + dz - tz)
        y, z = rotate(self.front * roll - self.side * TILT, lateral, tz + z)
        return hip[0] + tx + x, hip[1] + y, hip[2] + z

    def inverse(self, target):
        """Return the neutral knee branch. Reject unreachable or singular targets."""
        x, y, z = target
        if not all(map(math.isfinite, (x, y, z))):
            raise ValueError("Invalid foot coordinates")
        hip, thigh, knee, foot = self.points
        tx, _, tz = self.aligned(thigh)
        kx, _, kz = self.aligned(knee)
        fx, lateral, fz = self.aligned(foot)
        y -= hip[1]
        z -= hip[2]
        square = y * y + z * z - lateral * lateral
        if square <= 0:
            raise ValueError(f"{self.name}: target inside hip offset")
        plane = -math.sqrt(square)
        roll = math.atan2(z, y) - math.atan2(plane, lateral) + self.side * TILT

        a = complex(kx - tx, kz - tz)
        b = complex(fx - kx, fz - kz)
        goal = complex(x - hip[0] - tx, plane - tz)
        length = abs(goal)
        if not abs(abs(a) - abs(b)) < length < abs(a) + abs(b):
            raise ValueError(f"{self.name}: target outside open leg workspace")
        cosine = (length**2 - abs(a)**2 - abs(b)**2) / (2 * abs(a) * abs(b))
        if not -1 < cosine < 1:
            raise ValueError(f"{self.name}: knee at singularity")
        beta = -math.acos(cosine)
        reference = b / a
        delta = beta - math.atan2(reference.imag, reference.real)
        ratio = goal / (a + b * complex(math.cos(delta), math.sin(delta)))
        upper = math.atan2(ratio.imag, ratio.real)
        return self.front * wrap(roll), self.side * upper, -self.side * delta

    def offset(self, forward_mm=0, left_mm=0, up_mm=0):
        """Convert a small physical offset relative to the assembled foot."""
        x, y, z = self.points[-1]
        return self.inverse((x - forward_mm, y + left_mm, z + up_mm))

    def levers(self, angles):
        """Absolute vertical-force moment arms (mm) about each rotating joint."""
        roll, upper, _ = angles
        _, thigh, knee, _ = self.points
        foot_x, foot_y, _ = self.forward(angles)
        knee_x, _, knee_z = self.aligned(knee)
        thigh_x, _, thigh_z = self.aligned(thigh)
        dx, _ = rotate(self.side * upper, knee_x - thigh_x, knee_z - thigh_z)
        projection = math.cos(self.front * roll - self.side * TILT)
        return (
            abs(foot_y - self.side * 16),
            abs(projection * (foot_x - thigh[0])),
            abs(projection * (foot_x - thigh[0] - dx)),
        )
