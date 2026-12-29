import io
from pathlib import Path
import unittest

from compare_cases import compare


def paired(data, **kwargs):
    stream = io.StringIO("stage,case,method,passed,min_speed_m_s\n" + data)
    return compare(stream, stage="test", reference="A", candidate="B", **kwargs)


class PairedCases(unittest.TestCase):
    def test_fresh_calibration_reproduces_recorded_gains_and_losses(self):
        path = Path(__file__).resolve().parents[1] / "two-probe-calibration" / "scores.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            result = compare(stream, stage="fresh", reference="B", candidate="AB", expected_cases=160)
        self.assertEqual((result["reference_passed"], result["candidate_passed"]), (134, 156))
        self.assertEqual((result["gained"], result["lost"]), (24, 2))
        self.assertEqual((result["both_passed"], result["both_failed"]), (132, 2))
        self.assertNotIn("speed", result)

    def test_order_does_not_hide_regressions_or_pool_other_stages(self):
        result = paired("test,01,A,1,0.4\ntest,1,A,0,\nother,01,B,1,0.5\n"
                        "test,1,B,1,0.6\ntest,01,B,0,0.9\ntest,2,C,1,\n")
        self.assertEqual(result["lost_cases"], ["01"])
        self.assertEqual(result["gained_cases"], ["1"])
        self.assertEqual(result["speed"]["compared"], 0)

    def test_only_compare_measured_speeds_on_shared_passes(self):
        result = paired("test,a,A,1,0.4\ntest,a,B,1,0.40\ntest,b,A,1,0.2\ntest,b,B,1,0.1\n"
                        "test,c,A,1,0\ntest,c,B,1,\ntest,d,A,1,0\ntest,d,B,1,0.3\n")
        self.assertEqual(result["both_passed"], 4)
        self.assertEqual(result["speed"], dict(compared=3, at_least_reference=2,
                                               slower_cases=["b"], missing_cases=["c"]))

    def test_reject_duplicate_unpaired_empty_or_short_sets(self):
        pair = "test,x,A,1,\ntest,x,B,0,\n"
        for data in ("", pair + "test,x,A,1,\n", pair + "test,y,B,1,\n",
                     "test,x,A,1,\ntest,y,B,0,\n", "test,,A,1,\ntest,,B,1,\n"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                paired(data)
        with self.assertRaisesRegex(ValueError, "expected 2 cases"):
            paired(pair, expected_cases=2)

    def test_reject_invalid_flags_speeds_and_csv_structure(self):
        for values in ("2,", "1,-1", "1,NaN", "1,Inf", "1,bad", "1", "1,,extra"):
            with self.subTest(values=values), self.assertRaises(ValueError):
                paired(f"test,x,A,{values}\ntest,x,B,1,0.1\n")
        for header in ("stage,case,method", "stage,case,method,passed,passed"):
            with self.subTest(header=header), self.assertRaisesRegex(ValueError, "headers"):
                compare(io.StringIO(header), stage="test", reference="A", candidate="B")


if __name__ == "__main__":
    unittest.main()
