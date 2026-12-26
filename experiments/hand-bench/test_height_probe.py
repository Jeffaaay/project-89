from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from height_probe import detect_contacts, height_offset_mm, main


class HeightOffsetTests(unittest.TestCase):
    def test_each_probe_uses_its_own_median(self):
        zero = [0.1, 0.2, 0.3]
        probe = [1.3, 1.1, 1.2]
        self.assertEqual(height_offset_mm(zero, probe), 1.0)
        self.assertEqual(height_offset_mm(probe, zero), -1.0)
        self.assertEqual(height_offset_mm(zero, zero), 0.0)

    def test_spread_limit_is_inclusive(self):
        self.assertEqual(height_offset_mm([0, 0, 0], [0.05, 0.2, 0.4]), 0.2)
        self.assertEqual(height_offset_mm([0, 0, 0], [2.79, 2.79, 2.79]), 2.79)

    def test_both_triplets_must_be_valid_before_subtraction(self):
        good = [0, 0, 0]
        for bad in (None, [0, 0], [0, 0, np.nan], [0, np.inf, 0],
                    [0.05, 0.2, 0.40001], [2.8] * 3, [-2.8] * 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    height_offset_mm(good, bad)
                with self.assertRaises(ValueError):
                    height_offset_mm(bad, good)


class ContactTests(unittest.TestCase):
    def test_trace_preserves_inclusive_spread_and_matches_direct_readings(self):
        errors = np.zeros((200, 3, 3))
        errors[170:, :, 0] = 0.1
        zero = [0, 0, 0]
        for dtype in (np.float16, np.float32, np.float64):
            with self.subTest(dtype=dtype):
                values = np.array([0.05, 0.2, 0.4], dtype=dtype)
                _, readings = detect_contacts(errors, np.tile(values, (200, 1)), confirm_ms=8)
                self.assertEqual(height_offset_mm(zero, readings), height_offset_mm(zero, values))
                self.assertEqual(json.loads(json.dumps(readings)), [0.05, 0.2, 0.4])
                values[2] = np.nextafter(values[2], dtype(1))
                _, readings = detect_contacts(errors, np.tile(values, (200, 1)))
                with self.assertRaisesRegex(ValueError, "spread"):
                    height_offset_mm(zero, readings)

    def test_trace_rejects_both_range_endpoints_but_allows_adjacent_values(self):
        errors = np.zeros((200, 3, 3))
        errors[170:, :, 0] = 0.1
        for dtype in (np.float16, np.float32, np.float64):
            for limit in (dtype(-2.8), dtype(2.8)):
                with self.subTest(dtype=dtype, limit=limit):
                    _, readings = detect_contacts(errors, np.full((200, 3), limit))
                    with self.assertRaisesRegex(ValueError, "open interval"):
                        height_offset_mm([0, 0, 0], readings)
                    inside = np.nextafter(limit, dtype(0))
                    _, readings = detect_contacts(errors, np.full((200, 3), inside))
                    self.assertEqual(height_offset_mm([0, 0, 0], readings), float(str(inside)))

    def test_cli_reports_when_onsets_can_be_confirmed(self):
        errors = np.zeros((220, 3, 3))
        errors[172, :, 0] = 0.42
        heights = np.zeros((220, 3))
        for i, start in enumerate((180, 190, 200)):
            errors[start:, i, 0] = 0.07
            heights[start:, i] = (1.10, 1.12, 1.08)[i]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probe.npz"
            np.savez(path, error_deg=errors, height_mm=heights)
            argv = ["height_probe", "--reference-mm", "0.10", "0.12", "0.08",
                    "--trace", str(path), "--confirm-ms", "8"]
            with patch("sys.argv", argv), redirect_stdout(io.StringIO()) as output:
                main()
        result = json.loads(output.getvalue())
        self.assertEqual(result["detected_ms"], [185, 195, 205])
        self.assertEqual(result["confirmed_ms"], [192, 202, 212])
        self.assertEqual(result["offset_mm"], 1.0)

    def test_common_spike_cannot_confirm_eight_consecutive_windows(self):
        errors = np.zeros((240, 3, 3))
        heights = np.full((240, 3), -1.2)
        errors[180, :, 0] = 0.42
        errors[200:, :, 0] = 0.07
        heights[200:] = 0.4
        self.assertEqual(detect_contacts(errors, heights)[0], [180] * 3)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            detect_contacts(errors[:200], heights[:200], confirm_ms=8)
        times, readings = detect_contacts(errors, heights, confirm_ms=8)
        self.assertEqual(times, [205] * 3)
        self.assertEqual(height_offset_mm([0] * 3, readings), 0.4)

    def test_confirm_each_finger_separately_and_keep_its_onset_height(self):
        errors = np.zeros((230, 3, 3))
        heights = np.full((230, 3), -1.0)
        for finger, start in enumerate([164, 184, 204]):
            errors[start:start + 10, finger, 0] = 0.06
            heights[start + 6, finger] = finger / 10
        times, readings = detect_contacts(errors, heights, confirm_ms=4)
        self.assertEqual(times, [170, 190, 210])
        self.assertEqual(readings, [0, 0.1, 0.2])

    def test_confirmation_must_finish_in_search_interval(self):
        errors = np.zeros((1110, 3, 3))
        errors[1091:, :, 0] = 0.06
        heights = np.zeros((1110, 3))
        self.assertEqual(detect_contacts(errors, heights, confirm_ms=4)[0], [1097] * 3)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            detect_contacts(errors, heights, confirm_ms=5)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            detect_contacts(errors[:171], heights[:171], confirm_ms=2)

    def test_confirmation_length_must_be_a_positive_integer_within_search(self):
        for length in (0, -1, 1.5, True, 932):
            with self.subTest(length=length), self.assertRaisesRegex(ValueError, "confirm_ms"):
                detect_contacts(np.zeros((200, 3, 3)), np.zeros((200, 3)), confirm_ms=length)

    def test_independent_contacts_and_signed_joint_errors(self):
        errors = np.zeros((210, 3, 3))
        errors[:, :, 0] = [0.25, 0.5, 0.75]
        heights = np.full((210, 3), -1.0)
        for finger, start in enumerate([170, 181, 195]):
            errors[start:, finger, 1:] = [-0.02, -0.05]
            heights[start + 5, finger] = finger / 10
        times, readings = detect_contacts(errors, heights)
        self.assertEqual(times, [175, 186, 200])
        self.assertEqual(readings, [0, 0.1, 0.2])

    def test_search_includes_first_and_last_allowed_sample(self):
        errors = np.zeros((1110, 3, 3))
        errors[164:171, :2, 0] = 0.06
        errors[1094:, 2, 0] = 0.06
        heights = np.zeros((1110, 3))
        self.assertEqual(detect_contacts(errors, heights)[0], [170, 170, 1100])
        errors[1094, 2, 0] = 0
        with self.assertRaisesRegex(ValueError, "incomplete"):
            detect_contacts(errors, heights)

    def test_no_estimate_from_two_contacts_and_a_short_spike(self):
        errors = np.zeros((200, 3, 3))
        errors[170:, :2, 0] = 0.1
        errors[180, 2, 0] = 0.2
        with self.assertRaisesRegex(ValueError, "incomplete"):
            detect_contacts(errors, np.zeros((200, 3)))

    def test_invalid_trace(self):
        for errors in (np.zeros((170, 3, 3)), np.zeros((171, 3)),
                       np.zeros((172, 3, 3)), np.full((171, 3, 3), np.nan)):
            with self.subTest(shape=errors.shape), self.assertRaises(ValueError):
                detect_contacts(errors, np.zeros((171, 3)))


if __name__ == "__main__":
    unittest.main()
