"""Recount a fixed MuJoCo result table and two PCB packaging screens (stdlib)."""
import csv
from itertools import product
from math import isfinite, sqrt
from pathlib import Path
from statistics import median

MODELS = ("W", "B120", "C120")
CASES = {
    "grid": ((10, 11.5, 12), (48, 60, 78), (-0.5, 0, 0.5)),
    "midpoints": ((10.75, 11.75), (54, 69), (-0.25, 0, 0.25)),
}


def read_rows(path):
    expected = {(s, *k) for s, axes in CASES.items() for k in product(*axes)}
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        key = (row["set"], *(float(row[k]) for k in ("hz", "stiffness_N_m", "gap_mm")))
        if key not in expected:
            raise ValueError(f"Unexpected or repeated condition {key}")
        expected.remove(key)
        for m in MODELS:
            speed = float(row[m + "_min_m_s"])
            if row[m + "_pass"] not in ("0", "1") or not isfinite(speed) or speed <= 0:
                raise ValueError(f"Invalid measurement for {key}, {m}")
    if expected:
        raise ValueError(f"Missing conditions {sorted(expected)}")
    return rows


def report(rows):
    for group in (*CASES, "all"):
        batch = [r for r in rows if group == "all" or r["set"] == group]
        common = [r for r in batch if all(r[m + "_pass"] == "1" for m in MODELS)]
        print(group, "common passes", len(common), "/", len(batch))
        for m in MODELS:
            passed = sum(int(r[m + "_pass"]) for r in batch)
            ratios = [float(r[m + "_min_m_s"]) / float(r["W_min_m_s"]) for r in common]
            print(f"  {m}: {passed}/{len(batch)} passed, "
                  f"speed >= W {sum(x >= 1 for x in ratios)}/{len(common)}, "
                  f"median {median(ratios):.2%}, min {min(ratios):.2%}")


def screens():
    print(f"Stack excess: {0.80 + 1.60 + 0.78 - 1.65:.2f} mm")
    # Outside diameters. These do not determine conductor cross section.
    for phase_od in (0.45, 0.60):
        for n in (4, 3, 1):
            d = sqrt((3*n*phase_od**2 + (3*n+5)*0.30**2) / 0.65)
            print(f"Phase OD {phase_od:.2f} mm, {6*n+5} wires: {d:.2f} mm")
    bus = sqrt((2*0.65**2 + 2*0.30**2) / 0.65)
    print(f"Four-wire trunk: {bus:.2f} mm (round bundle only)")


if __name__ == "__main__":
    report(read_rows(Path(__file__).with_name("paired-keys.csv")))
    screens()
