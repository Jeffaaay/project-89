"""Replay a three-finger white-key height probe offline."""

import argparse
from decimal import Decimal
import json
from zipfile import BadZipFile

import numpy as np


def _finite(values, name):
    a = np.asarray(values)
    if a.dtype.kind not in "iuf" or not np.isfinite(a).all():
        raise ValueError(f"{name} must contain finite real numbers")
    return a


def _median_mm(values, name):
    a = _finite(values, name)
    if a.shape != (3,):
        raise ValueError(f"{name} needs one reading per finger")
    low, middle, high = sorted(Decimal(str(v)) for v in a)
    if max(abs(low), abs(high)) >= Decimal("2.8"):
        raise ValueError(f"{name} is outside the open interval (-2.8, 2.8) mm")
    if high - low > Decimal("0.35"):
        raise ValueError(f"{name} spread exceeds 0.35 mm")
    return middle


def height_offset_mm(reference_mm, readings_mm):
    """Positive means the hand is higher relative to the keys than at zero."""
    zero = _median_mm(reference_mm, "reference")
    return float(_median_mm(readings_mm, "probe") - zero)


def detect_contacts(error_deg, height_mm, *, confirm_ms=1):
    """Return each finger's onset and height at the start of its first confirmed run."""
    first_ms, last_ms, window_ms = 170, 1100, 7
    max_run = last_ms - first_ms + 1
    if (isinstance(confirm_ms, bool) or not isinstance(confirm_ms, (int, np.integer))
            or not 1 <= confirm_ms <= max_run):
        raise ValueError(f"confirm_ms must be an integer from 1 to {max_run}")
    errors = _finite(error_deg, "error_deg")
    heights = _finite(height_mm, "height_mm")
    if errors.ndim != 3 or errors.shape[1:] != (3, 3) or len(errors) <= first_ms:
        raise ValueError("expected error_deg with shape (T, 3, 3) and T >= 171")
    if heights.shape != errors.shape[:2]:
        raise ValueError("expected height_mm with shape (T, 3) on the same time grid")

    mcp, pip, dip = errors[:last_ms + 1].astype(float).transpose(2, 0, 1)
    lag = mcp - (pip + dip)
    baseline = np.median(lag[90:160], axis=0)
    start = first_ms - window_ms + 1
    windows = np.lib.stride_tricks.sliding_window_view(lag[start:], window_ms, axis=0)
    crossed = windows.mean(axis=-1) - baseline >= 0.055
    if len(crossed) < confirm_ms:
        raise ValueError("incomplete probe: trace too short to confirm contact")
    runs = np.lib.stride_tricks.sliding_window_view(crossed, int(confirm_ms), axis=0)
    confirmed = runs.all(axis=-1)
    if not confirmed.any(axis=0).all():
        raise ValueError("incomplete probe: not all three fingers confirmed contact")
    ticks = first_ms + confirmed.argmax(axis=0)
    selected = heights[ticks, np.arange(3)]
    if selected.dtype.type in (np.float16, np.float32):
        return ticks.tolist(), [float(str(value)) for value in selected]
    return ticks.tolist(), selected.tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-mm", nargs=3, type=float, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--readings-mm", nargs=3, type=float)
    source.add_argument("--trace", help="1 kHz NPZ containing error_deg and height_mm")
    parser.add_argument("--confirm-ms", type=int,
                        help="consecutive qualifying trace samples required per finger (default: 1)")
    args = parser.parse_args()
    if args.trace is None and args.confirm_ms is not None:
        parser.error("--confirm-ms requires --trace")
    confirm_ms = 1 if args.confirm_ms is None else args.confirm_ms
    ticks, readings = None, args.readings_mm
    try:
        if args.trace is not None:
            with np.load(args.trace, allow_pickle=False) as trace:
                ticks, readings = detect_contacts(
                    trace["error_deg"], trace["height_mm"], confirm_ms=confirm_ms
                )
        offset = height_offset_mm(args.reference_mm, readings)
    except (OSError, ValueError, KeyError, TypeError, EOFError, BadZipFile) as error:
        parser.error(str(error))
    result = dict(detected_ms=ticks, readings_mm=readings, offset_mm=offset)
    if confirm_ms > 1:
        result["confirmed_ms"] = [t + confirm_ms - 1 for t in ticks]
    print(json.dumps(result))


if __name__ == "__main__":
    main()
