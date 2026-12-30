import unittest

from pin_clearance import measure


def part(*segments, center=(0, 0)):
    return {"center_mm": center, "segments_mm": list(segments)}


class PinClearanceTests(unittest.TestCase):
    def setUp(self):
        self.pin = part([0.2, 0, 0, 0.8, 0, 0.4])

    def test_interior_projection_and_independent_centers(self):
        pin = part([0.2, 13, 24, 10, 20, 0.4], center=(10, 20))
        bore = part([0.3, -5, 8, 1, 8, 0.6], center=(-2, 2))
        result = measure(pin, bore)
        self.assertAlmostEqual(result["pin_radius_mm"], 5.2)
        self.assertAlmostEqual(result["bore_radius_mm"], 5.7)
        self.assertAlmostEqual(result["radial_clearance_mm"], 0.5)

    def test_endpoint_projection_in_both_directions(self):
        for a, b in ((1, 4), (4, 1)):
            with self.subTest(a=a):
                bore = part([0.2, a, 0, b, 0, 0.2])
                self.assertAlmostEqual(measure(self.pin, bore)["radial_clearance_mm"], -0.1)

    def test_worst_layers_need_not_coincide(self):
        pin = part([0.1, 0, 0, 0.8, 0, 0.2], [0.2, 0, 0, 0.8, 0, 0.6])
        bore = part([0.1, -2, 1.2, 2, 1.2, 0.4], [0.2, -2, 1.5, 2, 1.5, 0.2])
        result = measure(pin, bore)
        self.assertEqual((result["pin_z_mm"], result["bore_z_mm"]), (0.2, 0.1))
        self.assertAlmostEqual(result["radial_clearance_mm"], -0.1)

    def test_center_covered_by_extrusion(self):
        result = measure(self.pin, part([0.1, -2, 0, 2, 0, 0.4]))
        self.assertEqual(result["bore_radius_mm"], 0)
        self.assertEqual(result["radial_clearance_mm"], -1)

    def test_point_bead_and_exact_contact(self):
        bore = part([0.3, 0, 1.25, 0, 1.25, 0.5])
        self.assertEqual(measure(self.pin, bore)["radial_clearance_mm"], 0)

    def test_diameter_errors_consume_half_and_axis_offset_consumes_full_amount(self):
        bore = part([0.3, -2, 1.5, 2, 1.5, 0.5])
        nominal = measure(self.pin, bore)
        self.assertNotIn("clearance_lower_bound_mm", nominal)
        for name, expected in (("pin_oversize_mm", 0.20), ("bore_undersize_mm", 0.20),
                               ("axis_offset_mm", 0.15)):
            with self.subTest(name=name):
                result = measure(self.pin, bore, **{name: 0.1})
                self.assertAlmostEqual(result.pop("clearance_lower_bound_mm"), expected)
                self.assertEqual(result, nominal)

    def test_combined_limits_reach_contact_then_exhaust_the_gap(self):
        bore = part([0.1, 0, 1.8, 0, 1.8, 0.4], [0.3, 0, 1.5, 0, 1.5, 0.5])
        for offset, expected in ((0.09, 0.01), (0.1, 0), (0.11, -0.01)):
            with self.subTest(offset=offset):
                result = measure(self.pin, bore, pin_oversize_mm=0.2,
                                 bore_undersize_mm=0.1, axis_offset_mm=offset)
                self.assertEqual(result["bore_z_mm"], 0.3)
                self.assertEqual(result["radial_clearance_mm"], 0.25)
                self.assertAlmostEqual(result["clearance_lower_bound_mm"], expected)

    def test_explicit_zero_limits_and_invalid_limits(self):
        bore = part([0.2, -2, 1.5, 2, 1.5, 0.5])
        for name in ("pin_oversize_mm", "bore_undersize_mm", "axis_offset_mm"):
            result = measure(self.pin, bore, **{name: 0})
            self.assertEqual(result["clearance_lower_bound_mm"], result["radial_clearance_mm"])
            for value in (-0.01, True, float("nan"), float("inf"), "0.1"):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    measure(self.pin, bore, **{name: value})

    def test_invalid_geometry_cannot_produce_a_clearance(self):
        for invalid in (None, part(), part([1, 2]), part([1, 0, 1, 0, 2, 0]),
                        part([1, 0, 1, 0, 2, -1]), part([1, 0, 1, 0, float("nan"), 1]),
                        part([1, 0, 1, 0, 2, 1], center=(0, True))):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    measure(invalid, self.pin)
                with self.assertRaises(ValueError):
                    measure(self.pin, invalid)


if __name__ == "__main__":
    unittest.main()
