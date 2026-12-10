"""Measured, per-joint calibration. This module has no hardware dependencies."""
from dataclasses import dataclass
import math

LEGS = tuple(f"{leg}{axis}" for leg in ("FL", "FR", "RL", "RR") for axis in (1, 2, 3))
MG = ("HY", "HP", "TY")
GROUPS = {"leg": LEGS, "head": MG[:2], "tail": MG[2:]}
# Mechanical travels of the current yaw, pitch and coupled tail assemblies.
MG_LIMIT = dict(zip(MG, map(math.radians, (20, 10, 15))))


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label}: expected integer {low}..{high}")
    return value


def number(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{label}: expected finite number")
    return value


def pca_config(address, prescale, period_us):
    integer(address, 0x40, 0x77, "PCA strapped address")
    if address == 0x70:
        raise ValueError("PCA all-call address 0x70 is not an individual address")
    integer(prescale, 3, 255, "PCA prescale")
    number(period_us, "measured frame in us")
    if not 0 < period_us <= 100000:
        raise ValueError("invalid measured frame period")


def pulse(value, period, limits=None):
    integer(value, 1, math.floor(period) - 1, "pulse us")
    count = round(value * 4096 / period)
    if limits is not None:
        low, high = limits
        if not low <= value <= high:
            raise ValueError("PWM request outside measured pulse limits")
        first = max(1, math.ceil(low * 4096 / period))
        last = min(4095, math.floor(high * 4096 / period))
        if first > last:
            raise ValueError("No complete PCA tick inside pulse limits")
        count = min(last, max(first, count))
    return integer(count, 1, 4095, "PCA pulse counts")


@dataclass(frozen=True)
class Axis:
    name: str
    address: int
    lo: float
    hi: float
    raw_lo: int
    raw_hi: int
    start: float
    rate: float
    model: int | None
    speed: int | None
    acc: int | None

    def raw(self, angle):
        if not self.lo <= number(angle, self.name) <= self.hi:
            raise ValueError(f"{self.name}: {angle} outside measured [{self.lo}, {self.hi}] rad")
        return round(self.raw_lo + (angle-self.lo)*(self.raw_hi-self.raw_lo)/(self.hi-self.lo))

    def radians(self, raw):
        if not min(self.raw_lo, self.raw_hi) <= raw <= max(self.raw_lo, self.raw_hi):
            raise ValueError(f"{self.name}: observed position {raw} outside calibration")
        return self.lo + (raw-self.raw_lo)*(self.hi-self.lo)/(self.raw_hi-self.raw_lo)


def calibration(config):
    if set(config["axes"]) != set(LEGS + MG):
        raise ValueError("supply the measured 12 leg and 3 auxiliary axes")
    pca_config(**config["pca"])
    axes = {}
    seen = set()
    for name in LEGS + MG:
        row = config["axes"][name]
        lo, hi, start, rate = [number(row[k], f"{name}/{k}") for k in
                               ("min_rad", "max_rad", "start_rad", "max_rad_s")]
        if not lo < hi or not lo <= start <= hi or rate <= 0:
            raise ValueError(f"{name}: invalid angle limits, initial position or slew rate")
        a, b = row["raw_at_min"], row["raw_at_max"]
        if a == b:
            raise ValueError(f"{name}: distinct endpoints required")
        model = speed = acc = None
        if name in LEGS:
            addr = integer(row["id"], 0, 252, "physical ID")
            if addr in seen:
                raise ValueError(f"duplicate ST ID {addr}")
            seen.add(addr)
            model = integer(row["model"], 1, 65535, "observed model")
            speed = integer(row["speed"], 1, 32767, "STS speed")
            acc = integer(row["acc"], 1, 254, "STS acceleration")
            for endpoint in (a, b):
                integer(endpoint, 0, 4095, "single-turn STS encoder")
        else:
            addr = MG.index(name)
            if lo < -MG_LIMIT[name] or hi > MG_LIMIT[name]:
                raise ValueError(f"{name}: range outside CAD travel")
            period = config["pca"]["period_us"]
            for endpoint in (a, b):
                pulse(endpoint, period)
            limits = sorted((a, b))
            if pulse(a, period, limits) == pulse(b, period, limits):
                raise ValueError(f"{name}: fewer than two PCA settings within measured limits")
        axes[name] = Axis(name, addr, lo, hi, a, b, start, rate, model, speed, acc)
    return axes


def template():
    axes = {}
    for name in LEGS + MG:
        keys = ["min_rad", "max_rad", "raw_at_min", "raw_at_max", "start_rad", "max_rad_s"]
        if name in LEGS:
            keys.extend(("id", "model", "speed", "acc"))
        axes[name] = dict.fromkeys(keys)
    return {"pca": dict.fromkeys(("address", "prescale", "period_us")), "axes": axes}
