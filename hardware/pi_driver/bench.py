"""Translate a bench sheet into the existing Pi config, entirely offline."""
import argparse
import csv
import json
import math
from pathlib import Path

from calibration import LEGS, MG, calibration, template


ANGLES = {"min_deg": "min_rad", "max_deg": "max_rad", "start_deg": "start_rad",
          "max_deg_s": "max_rad_s"}
ST_ONLY = ("id", "model", "speed", "acc")
FIELDS = ("axis", "unit", *ANGLES, "raw_at_min", "raw_at_max", *ST_ONLY)


def unit(name):
    return "ticks" if name in LEGS else "us"


def blank(stream):
    writer = csv.writer(stream, delimiter=";", lineterminator="\n")
    writer.writerow(FIELDS)
    for name in LEGS + MG:
        writer.writerow([name, unit(name)] + [""] * (len(FIELDS) - 2))


def parse(stream, pca):
    reader = csv.DictReader(stream, delimiter=";")
    if reader.fieldnames != list(FIELDS):
        raise ValueError("use the original bench sheet header and ; delimiter")
    cfg = template()
    cfg["pca"] = pca
    seen = set()
    for data in reader:
        name = data["axis"].strip()
        if name not in cfg["axes"] or name in seen:
            raise ValueError(f"line {reader.line_num}: unknown or repeated axis {name}")
        seen.add(name)
        if None in data or None in data.values() or data["unit"].strip() != unit(name):
            raise ValueError(f"{name}: wrong column count or unit, expected {unit(name)}")
        row = cfg["axes"][name]
        for field in FIELDS[2:]:
            value = data[field].strip()
            if field in ST_ONLY and name in MG:
                if value:
                    raise ValueError(f"{name}: leave {field} empty")
                continue
            try:
                if field in ANGLES:
                    row[ANGLES[field]] = math.radians(float(value.replace(",", ".")))
                else:
                    row[field] = int(value)
            except ValueError as exc:
                raise ValueError(f"{name}/{field}: invalid or missing measurement") from exc
    missing = cfg["axes"].keys() - seen
    if missing:
        raise ValueError(f"missing axes: {', '.join(sorted(missing))}")
    calibration(cfg)
    return cfg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--address", type=lambda x: int(x, 0), required=True)
    parser.add_argument("--prescale", type=int, required=True)
    parser.add_argument("--period-us", type=float, required=True)
    args = parser.parse_args()
    try:
        with args.sheet.open(encoding="utf-8-sig", newline="") as stream:
            cfg = parse(stream, dict(address=args.address, prescale=args.prescale,
                                     period_us=args.period_us))
        axes = calibration(cfg)
        with args.output.open("x", encoding="utf-8", newline="\n") as out:
            json.dump(cfg, out, indent=2, allow_nan=False)
            out.write("\n")
    except (OSError, ValueError, csv.Error, OverflowError) as exc:
        parser.error(str(exc))
    for name, a in axes.items():
        zero = a.raw(0) if a.lo <= 0 <= a.hi else "OUTSIDE"
        bus = "ST" if name in LEGS else "CH"
        print(f"{name:3} {bus}{a.address:3}  zero={str(zero):>7}  "
              f"start={a.raw(a.start):4} {unit(name)}")


if __name__ == "__main__":
    main()
