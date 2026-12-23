import unittest

import numpy as np

from height_probe import detect_contacts, height_offset_mm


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
