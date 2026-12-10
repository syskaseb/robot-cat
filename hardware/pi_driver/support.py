"""Static three-foot support and vertical reaction estimates. Offline only."""
import argparse
import math
from wavego import LEGS, Leg


def support(points, center):
    """Load fractions for a static level triangle, signed nearest margin in mm."""
    if len(points) != 3:
        raise ValueError("Exactly three supporting feet required")
    if not all(math.isfinite(x) for pair in [*points.values(), center] for x in pair):
        raise ValueError("Invalid contact point or mass center")
    weights = {}
    margins = []
    for name, point in points.items():
        (ax, ay), (bx, by) = [p for k, p in points.items() if k != name]
        dx, dy = bx - ax, by - ay
        area = dx * (point[1] - ay) - dy * (point[0] - ax)
        if abs(area) < 1e-8:
            raise ValueError("Degenerate support triangle")
        num = dx * (center[1] - ay) - dy * (center[0] - ax)
        weights[name] = num / area
        margins.append(math.copysign(1, area) * num / math.hypot(dx, dy))
    return weights, min(margins)


def evaluate(angles, center, mass_kg):
    if not math.isfinite(mass_kg) or mass_kg <= 0:
        raise ValueError("Need positive mass in kg")
    points = {k: Leg(k).forward(q) for k, q in angles.items()}
    heights = [p[2] for p in points.values()]
    if len(points) != 3 or max(heights) - min(heights) > 1e-5:
        raise ValueError("Need three feet on a level surface")
    fractions, margin = support({k: p[:2] for k, p in points.items()}, center)
    if margin <= 0:
        return margin, {}, {}
    loads = {k: fraction * mass_kg for k, fraction in fractions.items()}
    moments = {k: tuple(loads[k] * r / 10 for r in Leg(k).levers(q))
               for k, q in angles.items()}
    return margin, loads, moments


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kg", type=float, required=True)
    parser.add_argument("--xy", type=float, nargs=2, required=True, help="CAD mm")
    args = parser.parse_args()
    for lifted in LEGS:
        angles = {k: (0, 0, 0) for k in LEGS if k != lifted}
        try:
            margin, loads, moments = evaluate(angles, args.xy, args.kg)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Lift {lifted}, margin {margin:+.2f} mm")
        if not loads:
            print("  No stable static support")
            continue
        for k, kg in loads.items():
            text = " ".join(f"{m:.2f}" for m in moments[k])
            print(f"  {k} {kg:.3f} kg   axes 1/2/3: {text} kgf cm")
    print("Neutral pose, fixed COM, vertical forces only. No motion approval.")


if __name__ == "__main__":
    main()
