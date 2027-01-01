from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from score_trace import main, score, score_chord, score_sequence, score_trace


def grade(signal, targets, **kwargs):
    stroke = np.zeros((len(signal), 88))
    stroke[:, 31] = signal
    return score(stroke, 52, targets, np.ones(len(signal), dtype=bool), **kwargs)


class TraceInput(unittest.TestCase):
    modes = (["--key", "60"], ["--sequence", "60", "--first-key", "60", "--step-us", "500"],
             ["--chord", "60", "61", "--first-key", "60", "--step-us", "500"])

    def test_invalid_archives_report_input_errors_without_a_score(self):
        array = io.BytesIO()
        np.save(array, [[1], [0]])
        archive = io.BytesIO()
        np.savez(archive, strokes=[[1], [0]])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.npz"
            for case, data in (("empty", b""), ("truncated", archive.getvalue()[:-12]),
                               ("single array", array.getvalue())):
                path.write_bytes(data)
                for args in self.modes:
                    with self.subTest(case=case, mode=args[0]):
                        out, err = io.StringIO(), io.StringIO()
                        with redirect_stdout(out), redirect_stderr(err), self.assertRaises(SystemExit) as exc:
                            main([str(path), *args])
                        self.assertEqual(exc.exception.code, 2)
                        self.assertEqual(out.getvalue(), "")
                        self.assertIn("NPZ", err.getvalue().splitlines()[-1])

    def test_all_modes_read_compressed_traces(self):
        stroke = np.zeros((2, 88))
        stroke[0, 60 - 21] = 1
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.npz"
            for args, field in zip(self.modes, ("notes_ok", "sequence_ok", "chord_ok")):
                strokes = [[1, 1], [0, 0]] if field == "chord_ok" else [[1], [0]]
                np.savez_compressed(path, stroke=stroke, targets=[[1, 2]],
                                    tip_contact=[True, False], strokes=strokes)
                with self.subTest(mode=args[0]), redirect_stdout(io.StringIO()) as out:
                    main([str(path), *args])
                    self.assertTrue(json.loads(out.getvalue())[field])


class TorqueClipping(unittest.TestCase):
    def test_overlapping_axes_count_once_without_changing_note_or_contact_scores(self):
        flags = np.array([[True, False], [True, True], [False, True], [False, False]])
        baseline = grade([1, 0, 1, 0], [(1, 2), (3, 4)], unexpected_count=0)
        self.assertNotIn("torque_clipping", baseline)
        result = grade([1, 0, 1, 0], [(1, 2), (3, 4)], unexpected_count=0,
                       torque_clipped=flags)
        self.assertEqual(result.pop("torque_clipping"), {
            "duration_us": 4000, "any_axis_us": 3000, "per_axis_us": [2000, 2000]})
        self.assertEqual(result, baseline)

    def test_archive_distinguishes_zero_clipping_from_missing_data(self):
        archive = io.BytesIO()
        np.savez(archive, stroke=np.zeros((2, 88)), targets=[[1, 2]],
                 tip_contact=[False, False], torque_clipped=np.zeros((2, 1), dtype=bool))
        archive.seek(0)
        result = score_trace(archive, 52)
        self.assertFalse(result["notes_ok"])
        self.assertIsNone(result["contact_ok"])
        self.assertEqual(result["torque_clipping"], {
            "duration_us": 2000, "any_axis_us": 0, "per_axis_us": [0]})

    def test_sequence_uses_sample_period_and_includes_final_frame(self):
        flags = [[False, False, False], [True, False, True], [False, False, True]]
        result = score_sequence([[1], [0], [0]], [60], first_key=60, step_us=250,
                                torque_clipped=flags)
        self.assertTrue(result["sequence_ok"])
        self.assertEqual(result["torque_clipping"], {
            "duration_us": 750, "any_axis_us": 500, "per_axis_us": [250, 0, 500]})

    def test_flags_require_one_boolean_row_per_sample_and_at_least_one_axis(self):
        for flags in ([True, False], [[True]], [[], []], [[1], [0]],
                      [[0.0], [np.nan]], np.ones((2, 1, 1), dtype=bool)):
            with self.subTest(flags=flags), self.assertRaisesRegex(ValueError, "torque_clipped"):
                grade([1, 0], [(1, 2)], torque_clipped=flags)


class SequenceScoring(unittest.TestCase):
    def test_half_millisecond_window_and_return_to_first_key(self):
        depths = [[.9, 0, 0], [.2, 0, 0], [.19, 0, 1],
                  [0, 0, 0], [1, 0, 0], [0, 0, 0]]
        result = score_sequence(depths, [58, 60, 58], first_key=58, step_us=500)
        self.assertTrue(result["sequence_ok"])
        self.assertEqual(result["events_us"],
                         [[500, 58, 1500], [1500, 60, 2000], [2500, 58, 3000]])

    def test_missing_extra_wrong_order_and_silence(self):
        depths = [[1, 0], [0, 0], [0, 1], [0, 0]]
        for expected in ([21], [21, 22, 21], [22, 21]):
            with self.subTest(expected=expected):
                result = score_sequence(depths, expected, first_key=21, step_us=1000)
                self.assertFalse(result["sequence_ok"])
        silent = score_sequence([[0]], [108], first_key=108, step_us=1000)
        self.assertFalse(silent["sequence_ok"])

    def test_simultaneous_onsets_cannot_match_by_sort_order(self):
        result = score_sequence([[1, 1], [0, 0]], [107, 108], first_key=107, step_us=250)
        self.assertFalse(result["sequence_ok"])
        self.assertEqual(result["events_us"], [[250, 107, 500], [250, 108, 500]])

    def test_legato_preserves_onset_order_when_releases_are_reversed(self):
        depths = [[0, 1], [1, 1], [0, 1], [0, 0]]
        result = score_sequence(depths, [61, 60], first_key=60, step_us=250)
        self.assertTrue(result["sequence_ok"])
        self.assertEqual(result["events_us"], [[250, 61, 1000], [500, 60, 750]])

    def test_held_note_remains_visible(self):
        result = score_sequence([[1], [.2]], [60], first_key=60, step_us=500)
        self.assertFalse(result["sequence_ok"])
        self.assertEqual(result["events_us"], [[500, 60, None]])
        self.assertEqual(result["held"], 1)

    def test_invalid_window_period_or_target(self):
        for data, target, first, step in (
            ([], [60], 60, 500), ([[]], [60], 60, 500), ([[np.nan]], [60], 60, 500),
            ([[1]], [20], 20, 500), ([[0, 1]], [108], 108, 500),
            ([[1]], [61], 60, 500), ([[1]], [], 60, 500), ([[1]], [60.5], 60, 500),
            ([[1]], [60], 60, 0), ([[1]], [60], 60, 0.5), ([[1]], [60], 60, True),
        ):
            with self.subTest(data=data, target=target, first=first, step=step):
                with self.assertRaises(ValueError):
                    score_sequence(data, target, first_key=first, step_us=step)


class ChordScoring(unittest.TestCase):
    def test_simultaneous_onsets_independent_releases_and_clipping(self):
        depths = [[.9, 0, 1], [.2, 0, 0], [.19, 0, 0]]
        result = score_chord(depths, [108, 106], first_key=106, step_us=500,
                             torque_clipped=[[False], [True], [False]])
        self.assertTrue(result["chord_ok"])
        self.assertEqual(result["onset_spread_us"], 0)
        self.assertEqual(result["events_us"], [[500, 106, 1500], [500, 108, 1000]])
        self.assertEqual(result["torque_clipping"]["any_axis_us"], 500)

    def test_uses_full_span_including_the_twenty_millisecond_limit(self):
        depths = [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 0, 0]]
        for step, passed in ((10_000, True), (10_001, False)):
            with self.subTest(step=step):
                result = score_chord(depths, [60, 61, 62], first_key=60, step_us=step)
                self.assertEqual(result["onset_spread_us"], 2 * step)
                self.assertIs(result["chord_ok"], passed)

    def test_missing_retrigger_wrong_key_and_held(self):
        for depths, missing, extra, held, spread in (
            ([[0, 0]], 2, 0, 0, None),
            ([[0, 1, 1], [0, 0, 0]], 1, 1, 0, None),
            ([[1, 1], [0, 0], [1, 0], [0, 0]], 0, 1, 0, None),
            ([[0, 0, 1], [1, 1, 0], [0, 0, 0]], 0, 1, 0, 0),
            ([[1, 1], [0, .2]], 0, 0, 1, 0),
        ):
            with self.subTest(depths=depths):
                result = score_chord(depths, [60, 61], first_key=60, step_us=500)
                self.assertFalse(result["chord_ok"])
                self.assertEqual((result["missing"], result["extra"], result["held"],
                                  result["onset_spread_us"]), (missing, extra, held, spread))

    def test_requires_distinct_pitches_in_the_window(self):
        for target in ([], [60], [60, 60, 61], [60, 62]):
            with self.subTest(target=target), self.assertRaises(ValueError):
                score_chord([[1, 1]], target, first_key=60, step_us=500)


class FixedKeyScoring(unittest.TestCase):
    def test_hysteresis_and_one_based_timestamps(self):
        result = grade([.89, .90, .50, .92, .20, .19], [(2, 6)])
        self.assertEqual(result["events"], [[2, 52, 6]])
        self.assertTrue(result["notes_ok"])
        self.assertIsNone(result["contact_ok"])

    def test_each_target_and_trigger_is_used_once(self):
        result = grade([1, 0, 0, 0], [(1, 2), (3, 4)])
        self.assertEqual((result["matched"], result["missing"]), (1, 1))
        self.assertFalse(result["notes_ok"])
        result = grade([1, 0, 1], [(1, 2)])
        self.assertEqual((result["extra"], result["held"]), (1, 1))
        self.assertFalse(result["notes_ok"])

    def test_silent_and_unreleased(self):
        silent = grade([0, 0], [(1, 2)])
        self.assertEqual(silent["missing"], 1)
        self.assertIsNone(silent["max_on_ms"])
        held = grade([1, 1], [(1, 2)])
        self.assertEqual(held["events"], [[1, 52, None]])
        self.assertIsNone(held["max_off_ms"])
        self.assertFalse(held["notes_ok"])

    def test_simultaneous_keys_release_independently(self):
        stroke = np.zeros((4, 88))
        stroke[:3, 0] = 1
        stroke[:2, 87] = 1
        result = score(stroke, 108, [(1, 3)], [True] * 4)
        self.assertEqual(result["events"], [[1, 21, 4], [1, 108, 3]])
        self.assertEqual(result["extra"], 1)
        self.assertFalse(result["notes_ok"])

    def test_open_matching_window_and_skipped_beats(self):
        for delta in (-400, -399, 399, 400):
            with self.subTest(delta=delta):
                result = grade([0] * (400 + delta) + [1, 0] + [0] * 400, [(401, 402)])
                self.assertEqual(result["matched"], int(abs(delta) < 400))
        late = grade([0] * 400 + [1, 0], [(1, 2), (401, 402)])
        self.assertEqual((late["missing"], late["max_on_ms"]), (1, 0))
        early = grade([1, 0] + [0] * 398 + [1, 0], [(401, 402)])
        self.assertEqual((early["extra"], early["max_on_ms"]), (1, 0))

    def test_timing_limits_are_inclusive(self):
        self.assertTrue(grade([0] * 50 + [1, 0], [(1, 2)])["notes_ok"])
        self.assertFalse(grade([0] * 51 + [1, 0], [(1, 2)])["notes_ok"])
        self.assertTrue(grade([1] * 101 + [0], [(1, 2)])["notes_ok"])
        self.assertFalse(grade([1] * 102 + [0], [(1, 2)])["notes_ok"])

    def test_contact_window_and_other_contacts(self):
        stroke = np.zeros((73, 88))
        stroke[71, 31] = 1
        for tick in (1, 2, 72, 73):
            contact = np.arange(1, 74) == tick
            result = score(stroke, 52, [(72, 73)], contact, 0)
            self.assertEqual(result["contact_ok"], tick in (2, 72))
        other = grade([1, 0], [(1, 2)], unexpected_count=1)
        self.assertTrue(other["notes_ok"])
        self.assertFalse(other["contact_ok"])

    def test_trace_archive(self):
        archive = io.BytesIO()
        stroke = np.zeros((4, 88))
        stroke[::2, 31] = 1
        np.savez_compressed(archive, stroke=stroke, targets=[[1, 2], [3, 4]],
                            tip_contact=[True, False, True, False])
        archive.seek(0)
        result = score_trace(archive, 52, 0)
        self.assertTrue(result["notes_ok"] and result["contact_ok"])
        self.assertEqual(result["matched"], 2)

    def test_invalid_inputs(self):
        valid = [np.zeros((4, 88)), 52, [(1, 2)], [True] * 4, 0]
        for index, value in [(0, np.zeros((4, 87))), (0, np.full((4, 88), np.nan)),
                             (1, 109), (2, []), (2, [(3, 4), (1, 2)]), (2, [(1, 1)]),
                             (3, [True]), (3, [1] * 4), (4, -1)]:
            with self.subTest(index=index), self.assertRaises(ValueError):
                args = valid.copy()
                args[index] = value
                score(*args)


if __name__ == "__main__":
    unittest.main()
