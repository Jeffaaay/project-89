"""Check repeated notes, a pitch sequence or one chord from an offline piano trace."""

import argparse
import json
from zipfile import BadZipFile
import zlib

import numpy as np


def _events(stroke, first_key):
    """Return one-based sample numbers. Each key latches independently."""
    if stroke.dtype.kind not in "iuf" or not np.isfinite(stroke).all():
        raise ValueError("expected finite real key depths")
    events = []
    for column in np.flatnonzero((stroke >= 0.9).any(axis=0)):
        active = None
        for tick, depth in enumerate(stroke[:, column], start=1):
            if active is None and depth >= 0.9:
                active = [tick, int(column) + first_key, None]
                events.append(active)
            elif active is not None and depth < 0.2:
                active[2] = tick
                active = None
    return sorted(events)


def _clipping_metrics(flags, samples, step_us):
    if flags is None:
        return {}
    flags = np.asarray(flags)
    if flags.ndim != 2 or len(flags) != samples or not flags.shape[1] or flags.dtype.kind != "b":
        raise ValueError("torque_clipped must be a boolean samples-by-axes matrix aligned with strokes")
    counts = np.count_nonzero(flags, axis=0)
    return {"torque_clipping": {
        "duration_us": samples * step_us,
        "any_axis_us": int(np.count_nonzero(flags.any(axis=1))) * step_us,
        "per_axis_us": [int(count) * step_us for count in counts],
    }}


def _window(strokes, expected, first_key, step_us, torque_clipped):
    """Validate a contiguous keyboard window and timestamp its events in microseconds."""
    strokes = np.asarray(strokes)
    if strokes.ndim != 2 or not strokes.size:
        raise ValueError("strokes must be a nonempty samples-by-keys matrix")
    if not isinstance(first_key, (int, np.integer)) or not 21 <= first_key <= 108:
        raise ValueError("first_key must be a MIDI key from 21 to 108")
    first_key = int(first_key)
    last_key = first_key + strokes.shape[1] - 1
    if last_key > 108:
        raise ValueError("recorded keys extend past MIDI 108")
    expected = np.asarray(expected)
    if (expected.ndim != 1 or not expected.size or expected.dtype.kind not in "iu"
            or np.any(expected < first_key) or np.any(expected > last_key)):
        raise ValueError("expected a nonempty sequence of MIDI keys in the recorded range")
    if isinstance(step_us, bool) or not isinstance(step_us, (int, np.integer)) or step_us <= 0:
        raise ValueError("step_us must be a positive integer")
    step_us = int(step_us)
    events = [[on * step_us, midi, None if off is None else off * step_us]
              for on, midi, off in _events(strokes, first_key)]
    held = sum(off is None for _, _, off in events)
    return expected.tolist(), events, held, _clipping_metrics(torque_clipped, len(strokes), step_us)


def score_sequence(strokes, expected, *, first_key, step_us, torque_clipped=None):
    """Check pitch order and releases without assuming a target tempo."""
    expected, events, held, clipping = _window(strokes, expected, first_key, step_us, torque_clipped)
    pitches = [midi for _, midi, _ in events]
    distinct = all(a[0] < b[0] for a, b in zip(events, events[1:]))
    return dict(events_us=events, held=held,
                sequence_ok=distinct and not held and pitches == expected, **clipping)


def score_chord(strokes, expected, *, first_key, step_us, torque_clipped=None):
    """Check pitches, releases and onset spread for one isolated chord."""
    expected, events, held, clipping = _window(strokes, expected, first_key, step_us, torque_clipped)
    keys = set(expected)
    if len(keys) < 2 or len(keys) != len(expected):
        raise ValueError("a chord requires at least two pitches with no duplicates")
    matched = len(keys.intersection(midi for _, midi, _ in events))
    missing = len(keys) - matched
    extra = len(events) - matched
    # A missing or retriggered target leaves no unique set of onsets to measure.
    onsets = [on for on, midi, _ in events if midi in keys]
    spread = onsets[-1] - onsets[0] if not missing and len(onsets) == matched else None
    return dict(events_us=events, held=held, missing=missing, extra=extra,
                onset_spread_us=spread,
                chord_ok=spread is not None and spread <= 20_000 and not extra and not held,
                **clipping)


def score(stroke, key, targets, tip_contact, unexpected_count=None, *, torque_clipped=None):
    """Score one repeated MIDI key. Other contacts require a separate observation."""
    stroke, targets, tip_contact = map(np.asarray, (stroke, targets, tip_contact))
    if stroke.ndim != 2 or stroke.shape[1] != 88 or not len(stroke):
        raise ValueError("stroke must have shape (milliseconds, 88)")
    if not isinstance(key, (int, np.integer)) or not 21 <= key <= 108:
        raise ValueError("expected a MIDI key from 21 to 108")
    if tip_contact.shape != (len(stroke),) or tip_contact.dtype.kind != "b":
        raise ValueError("expected one boolean fingertip flag per millisecond")
    if targets.ndim != 2 or targets.shape[1] != 2 or not len(targets) or targets.dtype.kind not in "iu":
        raise ValueError("expected one or more integer onset/release pairs")
    if (np.any(targets[:, 0] < 1) or np.any(targets[:, 1] <= targets[:, 0])
            or np.any(targets[1:, 0] <= targets[:-1, 0])):
        raise ValueError("expected positive, increasing onsets with later releases")
    if unexpected_count is not None and (type(unexpected_count) is not int or unexpected_count < 0):
        raise ValueError("unexpected_count must be a nonnegative integer")

    events = _events(stroke, 21)
    expected = iter(targets.tolist())
    target = next(expected)
    onset_errors, release_errors = [], []
    verified = 0
    for on, midi, off in events:
        if midi != key:
            continue
        # Pair in order. Neither an early event nor an expired target is reusable.
        while target is not None and on - target[0] >= 400:
            target = next(expected, None)
        if target is None:
            break
        if on - target[0] <= -400:
            continue
        onset_errors.append(abs(on - target[0]))
        if off is not None:
            release_errors.append(abs(off - target[1]))
        verified += int(tip_contact[max(0, on - 71):on].any())
        target = next(expected, None)

    matched = len(onset_errors)
    missing = len(targets) - matched
    extra = len(events) - matched
    held = sum(off is None for _, _, off in events)
    max_on = max(onset_errors, default=None)
    max_off = max(release_errors, default=None)
    notes_ok = not (missing or extra or held) and max_on <= 50 and max_off <= 100
    # The tip signal alone cannot rule out contact elsewhere on the piano.
    contact_ok = None if unexpected_count is None else verified == len(targets) and unexpected_count == 0
    return dict(matched=matched, missing=missing, extra=extra, held=held, events=events,
                max_on_ms=max_on, max_off_ms=max_off, tip_verified=verified,
                notes_ok=notes_ok, contact_ok=contact_ok,
                **_clipping_metrics(torque_clipped, len(stroke), 1000))


def _open_trace(path):
    trace = np.load(path, allow_pickle=False)
    if isinstance(trace, np.ndarray):
        raise ValueError("expected an NPZ archive with named arrays, got a single NPY array")
    return trace


def score_trace(path, key, unexpected_count=None):
    with _open_trace(path) as trace:
        return score(trace["stroke"], key, trace["targets"], trace["tip_contact"], unexpected_count,
                     torque_clipped=trace.get("torque_clipped"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", help="NPZ with fixed-key data or a strokes matrix")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--key", type=int, help="target MIDI pitch at 1 kHz")
    mode.add_argument("--sequence", type=int, nargs="+", help="ordered target MIDI pitches")
    mode.add_argument("--chord", type=int, nargs="+", help="distinct MIDI pitches in one chord")
    parser.add_argument("--first-key", type=int, help="MIDI pitch of the first strokes column")
    parser.add_argument("--step-us", type=int, help="sampling period in microseconds")
    parser.add_argument("--unexpected-count", type=int, help="independently recorded other contacts")
    args = parser.parse_args(argv)
    try:
        if args.key is None:
            if args.chord is not None:
                scorer, pitches, option = score_chord, args.chord, "--chord"
            else:
                scorer, pitches, option = score_sequence, args.sequence, "--sequence"
            if args.first_key is None or args.step_us is None or args.unexpected_count is not None:
                parser.error(f"{option} requires --first-key and --step-us and excludes --unexpected-count")
            with _open_trace(args.trace) as trace:
                result = scorer(trace["strokes"], pitches, first_key=args.first_key,
                                step_us=args.step_us, torque_clipped=trace.get("torque_clipped"))
        else:
            if args.first_key is not None or args.step_us is not None:
                parser.error("--first-key and --step-us require --sequence or --chord")
            result = score_trace(args.trace, args.key, args.unexpected_count)
    except (EOFError, BadZipFile, zlib.error) as error:
        parser.error(f"empty or damaged NPZ archive: {error}")
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
