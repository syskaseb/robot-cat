"""Check the passive wiring topology of the assembled cat offline."""

import csv
import re
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path


def table(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.reader(src, delimiter=";"))[1:]


def joint(pin):
    # Each WAGO joins its cavities. JPWM is assumed plugged in, pin for pin.
    if re.fullmatch(
        r"(D_[FR][LR]|[FR][LR]_[PG]|G[12]|P_SYS|[GP]_(FRONT|REAR|AUX|TAIL)"
        r"|POST_F0|W\d+_Joint|SPLICE_PI)\.\w+", pin
    ):
        return pin.split(".")[0]
    return pin.replace("JPWM_SOURCE", "JPWM").replace("JPWM_MODULE", "JPWM")


def connected(start, wires):
    edges = defaultdict(set)
    for a, b in wires:
        edges[joint(a)].add(joint(b))
        edges[joint(b)].add(joint(a))
    todo = [start]
    seen = {start}
    while todo:
        for pin in edges[todo.pop()] - seen:
            todo.append(pin)
            seen.add(pin)
    return seen


def check():
    rows = table("MONTAZ-POLACZENIA.csv")
    bom = table("INWENTARYZACJA.csv")
    assert len(rows) == len({row[0] for row in rows}) == 162
    wires = [(row[1], row[2]) for row in rows]
    legs = ["FL", "FR", "RL", "RR"]
    st = [leg + str(i) for leg in legs for i in range(1, 4)]
    mg = ["HY", "HP", "TY"]
    fuses = ["F0"] + ["F_" + name for name in legs + st + mg + ["PI", "AUX", "PWM"]]
    assert len(fuses) == sum(int(r[2]) for r in bom if r[1].startswith("Fuse ")) == 23
    counts = Counter(pin for wire in wires for pin in wire)
    for fuse in fuses:
        for side in (".in", ".out"):
            assert counts[fuse + side] == 1, fuse + side
    for pin, count in counts.items():
        if joint(pin) != pin:
            assert count == 1, pin

    data = {"BUS.D"} | {"D_" + leg for leg in legs} | {axis + ".D" for axis in st}
    assert connected("BUS.D", wires) == data, "BUS.D"
    ground = connected("BAT.minus", wires)
    returns = {"MAIN.GND", "AUX.GND", "BUS.G", "U_PWM.2", "PI.H6"}
    returns.update(axis + ".G" for axis in st)
    returns.update("C_" + axis + ".GND" for axis in mg)
    assert returns <= ground, returns - ground

    cases = 0
    switches = [("S0.LINE", "S0.LOAD"), ("S1.2", "S1.3"), ("S1.5", "S1.6")]
    # Include a single open pole of S1, as well as each missing fuse.
    for state in product((False, True), repeat=3):
        s0, front, rear = state
        closed = [pair for pair, on in zip(switches, state) if on]
        for missing in [None] + fuses:
            paths = wires + closed + [(f + ".in", f + ".out") for f in fuses if f != missing]
            live = connected("BAT.plus", paths)
            aux = connected("AUX.VOUT", paths)
            gnd = connected("BAT.minus", paths)
            assert not (live & aux or live & gnd or aux & gnd), (state, missing)
            powered = s0 and missing != "F0"
            for axis in st:
                enabled = front if axis.startswith("F") else rear
                intact = missing not in ("F_" + axis, "F_" + axis[:2])
                assert (axis + ".V" in live) == (powered and enabled and intact), (state, missing, axis)
            for pin, fuse, enabled in [
                ("MAIN.VIN", "F_PI", True),
                ("AUX.VIN", "F_AUX", rear),
                ("U_PWM.3", "F_PWM", rear),
            ]:
                assert (pin in live) == (powered and enabled and missing != fuse), (state, missing, pin)
            # No converter model. Check continuity downstream of AUX separately.
            for axis in mg:
                assert ("C_" + axis + ".V+" in aux) == (missing != "F_" + axis), (missing, axis)
            cases += 1
    print(f"OK: {len(rows)} wpisy, {len(fuses)} bezpieczniki, {cases} warianty instalacji.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Uruchom bez optymalizacji Python -O.")
    check()
