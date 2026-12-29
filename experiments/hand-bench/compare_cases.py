"""Compare two methods on the same set of offline piano trials."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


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


def compare(stream, *, stage, reference, candidate, expected_cases=None):
    """Pair rows by case within a stage. Keep speed separate from pass/fail."""
    if not all(s.strip() for s in (stage, reference, candidate)) or reference == candidate:
        raise ValueError("select a stage and two distinct methods")
    rows = csv.DictReader(stream, strict=True)
    fields = rows.fieldnames or []
    if len(set(fields)) != len(fields) or not {"stage", "case", "method", "passed"} <= set(fields):
        raise ValueError("expected unique CSV headers including stage, case, method, passed")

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
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--expected-cases", type=int)
    args = parser.parse_args()
    try:
        with args.scores.open(encoding="utf-8-sig", newline="") as stream:
            result = compare(stream, stage=args.stage, reference=args.reference,
                             candidate=args.candidate, expected_cases=args.expected_cases)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
