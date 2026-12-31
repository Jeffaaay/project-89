"""Compare two methods on the same set of offline piano trials."""

import argparse
import csv
from decimal import Decimal, DecimalException, InvalidOperation
import json
import math
from pathlib import Path
from statistics import median


def _speed(text):
    if not text.strip():
        return None
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError("invalid min_speed_m_s") from None
    if not value.is_finite() or value < 0:
        raise ValueError("min_speed_m_s must be finite and nonnegative")
    return value


def _speed_ratios(ref, trial, measured):
    """Summarize candidate/reference per case, keeping undefined ratios separate."""
    zeros = {case for case in measured if ref[case][1] == 0}
    ratios = {}
    for case in measured - zeros:
        speed = trial[case][1]
        try:
            ratio = speed / ref[case][1]
        except DecimalException as error:
            raise ValueError(f"invalid speed ratio for case {case}") from error
        # Keep decimal precision when identifying ties, then report JSON numbers.
        number = float(ratio)
        if not math.isfinite(number) or (speed != 0 and number == 0):
            raise ValueError(f"speed ratio out of range for case {case}")
        ratios[case] = ratio

    lowest = min(ratios.values(), default=None)
    middle = median(ratios.values()) if ratios else None
    if middle and float(middle) == 0:
        raise ValueError("median speed ratio out of range")
    return dict(compared=len(ratios), median=float(middle) if ratios else None,
                minimum=float(lowest) if ratios else None,
                minimum_cases=sorted(c for c, value in ratios.items() if value == lowest),
                zero_reference_cases=sorted(zeros))


def compare(stream, *, stage, reference, candidate, expected_cases=None, speed_ratios=False):
    """Pair rows by case within a stage. Keep speed separate from pass/fail."""
    if not all(s.strip() for s in (stage, reference, candidate)) or reference == candidate:
        raise ValueError("select a stage and two distinct methods")
    rows = csv.DictReader(stream, strict=True)
    fields = rows.fieldnames or []
    if len(set(fields)) != len(fields) or not {"stage", "case", "method", "passed"} <= set(fields):
        raise ValueError("expected unique CSV headers including stage, case, method, passed")
    if speed_ratios and "min_speed_m_s" not in fields:
        raise ValueError("speed ratios require the min_speed_m_s column")

    results = {reference: {}, candidate: {}}
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f"wrong number of fields at line {rows.line_num}")
        method = row["method"]
        if row["stage"] != stage or method not in results:
            continue
        case = row["case"].strip()
        if not case or case in results[method]:
            raise ValueError(f"empty or duplicate case for {method} at line {rows.line_num}")
        if row["passed"] not in ("0", "1"):
            raise ValueError(f"passed must be 0 or 1 at line {rows.line_num}")
        results[method][case] = (row["passed"] == "1", _speed(row.get("min_speed_m_s", "")))

    ref, trial = results[reference], results[candidate]
    if not ref or ref.keys() != trial.keys():
        raise ValueError("both methods must cover the same nonempty set of cases")
    if expected_cases is not None and len(ref) != expected_cases:
        raise ValueError(f"expected {expected_cases} cases, found {len(ref)}")

    before = {case for case, (passed, _) in ref.items() if passed}
    after = {case for case, (passed, _) in trial.items() if passed}
    both = before & after
    summary = dict(stage=stage, reference=reference, candidate=candidate, cases=len(ref),
                   reference_passed=len(before), candidate_passed=len(after),
                   both_passed=len(both), both_failed=len(ref) - len(before | after),
                   gained=len(after - before), lost=len(before - after),
                   gained_cases=sorted(after - before), lost_cases=sorted(before - after))
    if "min_speed_m_s" in fields:
        measured = {c for c in both if ref[c][1] is not None and trial[c][1] is not None}
        slower = {c for c in measured if trial[c][1] < ref[c][1]}
        summary["speed"] = dict(compared=len(measured), at_least_reference=len(measured - slower),
                                slower_cases=sorted(slower), missing_cases=sorted(both - measured))
        if speed_ratios:
            summary["speed"]["ratios"] = _speed_ratios(ref, trial, measured)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--expected-cases", type=int)
    parser.add_argument("--speed-ratios", action="store_true",
                        help="report median and minimum candidate/reference key speed ratios")
    args = parser.parse_args()
    try:
        with args.scores.open(encoding="utf-8-sig", newline="") as stream:
            result = compare(stream, stage=args.stage, reference=args.reference,
                             candidate=args.candidate, expected_cases=args.expected_cases,
                             speed_ratios=args.speed_ratios)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
