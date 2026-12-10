"""Offline rehearsal: shift weight, lift one foot, touch down, recenter.

No actuator or ROS imports. All distances in mm and times in seconds.
The starting stance is a prerequisite, not a trajectory between stances.
"""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path

from calibration import calibration
from support import evaluate
from wavego import LEGS, Leg


@dataclass(frozen=True)
class Trial:
    height: float
    inward: float
    longitudinal: float
    lateral: float
    lift: float
    seconds: float

    def __post_init__(self):
        if not all(math.isfinite(v) for v in vars(self).values()):
            raise ValueError("Non-finite trial parameter")
        if self.lift <= 0 or not 0.1 <= self.seconds <= 60:
            raise ValueError("Need positive lift and 0.1..60 seconds per phase")


def ease(t):
    return t**3 * (10 + t * (-15 + 6*t))


def frames(raised, trial):
    """Four smooth phases, sampled no slower than every 10 ms."""
    moving = Leg(raised)
    count = max(50, math.ceil(trial.seconds * 100))
    for phase in range(4):
        for i in range(0 if phase == 0 else 1, count + 1):
            t = ease(i / count)
            weight = (t, 1, 1, 1-t)[phase]
            lift = (0, t, 1-t, 0)[phase]
            pose = {}
            for name in LEGS:
                leg = Leg(name)
                pose[name] = leg.offset(
                    weight * trial.longitudinal * moving.front,
                    weight * trial.lateral * moving.side - trial.inward * leg.side,
                    (trial.lift * lift if name == raised else 0) - trial.height,
                )
            yield (phase + i/count)*trial.seconds, pose


def assess(raised, trial, center, kg, axes=None):
    """Return static support at unloading and sampled range/rate demand."""
    previous = None
    peak = peak_rate = 0.0
    worst = ""
    support = None
    for time, pose in frames(raised, trial):
        if time == trial.seconds:
            feet = {k: v for k, v in pose.items() if k != raised}
            support = evaluate(feet, center, kg)
        for leg, q in pose.items():
            for j, angle in enumerate(q):
                key = f"{leg}{j+1}"
                peak = max(peak, abs(angle))
                rate = 0 if previous is None else abs(angle-previous[leg][j]) / (time-last)
                if rate > peak_rate:
                    peak_rate, worst = rate, key
                if axes is not None:
                    axis = axes[key]
                    axis.raw(angle)
                    if rate > axis.rate + 1e-10:
                        raise ValueError(f"{key} at {time:.3f}s: {rate:.3f} rad/s exceeds {axis.rate}")
        previous, last = pose, time
    return support, peak, peak_rate, worst


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--kg", type=float, required=True)
    parser.add_argument("--xy", type=float, nargs=2, required=True, help="fixed COM in CAD mm")
    parser.add_argument("--height", type=float, default=0, help="body raise from neutral")
    parser.add_argument("--inward", type=float, default=0, help="narrow stance per foot")
    parser.add_argument("--shift", type=float, nargs=2, required=True, help="away from lifted foot, X Y")
    parser.add_argument("--lift", type=float, required=True)
    parser.add_argument("--seconds", type=float, required=True, help="duration of each phase")
    parser.add_argument("--calibration", type=Path, help="ST zeros must match CAD neutral")
    args = parser.parse_args()
    try:
        axes = None
        if args.calibration:
            axes = calibration(json.loads(args.calibration.read_text(encoding="utf-8-sig")))
        trial = Trial(args.height, args.inward, *args.shift, args.lift, args.seconds)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    failed = False
    for leg in LEGS:
        try:
            (margin, _, moments), peak, rate, joint = assess(leg, trial, args.xy, args.kg, axes)
            if margin <= 0:
                raise ValueError(f"support margin {margin:.2f} mm")
            torque, axis = max((value, f"{key}{i+1}") for key, values in moments.items()
                               for i, value in enumerate(values))
            print(f"{leg} margin {margin:.2f} mm, peak gravity reaction {axis} {torque:.2f} kgf cm,"
                  f" max angle {math.degrees(peak):.2f} deg, {joint} {rate:.3f} rad/s")
            if torque >= 10:
                print("  Exceeds 12 V nominal ST reference from vertical reaction alone")
                failed = True
        except ValueError as exc:
            print(f"{leg} rejected: {exc}")
            failed = True
    if axes is None:
        print("No calibration, range and rate not checked.")
    print("Offline only. No dynamic, clearance, contact or hardware qualification.")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
