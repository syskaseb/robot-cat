"""Static estimates from an unpowered pitch assembly and four scale readings."""

import argparse
import math
from itertools import pairwise

# Physical labels from w5-leg-source-map-r1, in cyclic order.
FEET = {
    "FL": (-130.489, 77.567),
    "FR": (-130.489, -77.567),
    "RR": (120.306, -77.567),
    "RL": (120.306, 77.567),
}


def finite(*values):
    if not all(map(math.isfinite, values)):
        raise ValueError("Non-finite measurement")


def balance(loads, total, tolerance, feet=FEET):
    """Loads and mass in grams. XY in millimetres. Level, stationary platform."""
    if set(loads) != FEET.keys() or set(feet) != FEET.keys():
        raise ValueError("Need FL, FR, RR and RL")
    points = [feet[name] for name in FEET]
    finite(total, tolerance, *loads.values(), *(v for xy in points for v in xy))
    if total <= 0 or tolerance < 0 or tolerance >= total or min(loads.values()) <= 0:
        raise ValueError("Check mass, scale tolerance and contact of all four feet")
    measured = math.fsum(loads.values())
    if abs(measured - total) > tolerance:
        raise ValueError("Scale sum differs from independent mass beyond tolerance")
    x, y = (math.fsum(feet[k][i] * loads[k] for k in FEET) / measured for i in range(2))
    margins = []
    for i, ((ax, ay), (bx, by)) in enumerate(pairwise(points + points[:1])):
        dx, dy = bx - ax, by - ay
        cx, cy = points[(i + 2) % 4]
        if dx * (cy - ay) - dy * (cx - ax) <= 0:
            raise ValueError("Check CAD axes and foot order, expected convex support")
        margins.append((dx * (y - ay) - dy * (x - ax)) / math.hypot(dx, dy))
    return x, y, min(margins)


def pitch(mass_g, forward_mm, up_mm, angle_deg):
    """Absolute moment of gravity about Y, kgf cm. Nose down is negative."""
    finite(mass_g, forward_mm, up_mm, angle_deg)
    if mass_g <= 0 or not -10 <= angle_deg <= 10:
        raise ValueError("Check mass and pitch range")
    a = math.radians(angle_deg)
    return mass_g * abs(forward_mm * math.cos(a) - up_mm * math.sin(a)) / 10000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    head = modes.add_parser("head")
    head.add_argument("g", type=float)
    head.add_argument("forward_mm", type=float)
    head.add_argument("up_mm", type=float)
    body = modes.add_parser("body")
    body.add_argument("--total-g", type=float, required=True)
    body.add_argument("--tolerance-g", type=float, required=True)
    for k in FEET:
        body.add_argument("--" + k, type=float, required=True, help="load in g")
    body.add_argument("--xy", type=float, nargs=8, help="mm in FL FR RR RL order")
    args = parser.parse_args()
    try:
        if args.mode == "head":
            for angle in (-10, 0, 10):
                value = pitch(args.g, args.forward_mm, args.up_mm, angle)
                print(f"{angle:+d} deg  {value:.3f} kgf cm")
            print("Gravity only. No sustained torque or motion approval.")
            return
        loads = {k: getattr(args, k) for k in FEET}
        feet = FEET
        if args.xy:
            feet = dict(zip(FEET, zip(args.xy[::2], args.xy[1::2])))
        x, y, margin = balance(loads, args.total_g, args.tolerance_g, feet)
        print(f"XY ({x:.2f}, {y:.2f}) mm   nearest edge {margin:.2f} mm")
        if not args.xy:
            for k, grams in loads.items():
                print(f"{k} knee, ground reaction only {7.51 * grams / 1000:.2f} kgf cm")
            if max(loads.values()) >= 1330:
                print("STOP  Support body. At least one nominal foot load >= 1330 g.")
        print("Static estimate only. No walking approval.")
    except (ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
