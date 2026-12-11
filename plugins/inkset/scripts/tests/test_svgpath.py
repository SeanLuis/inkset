import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svgpath import (Arc, Cubic, Line, PathError, apply, is_conformal, parse_path,  # noqa: E402
                     parse_transform, shape_path_data, turn_degrees)


def close(test, a, b, places=6):
    test.assertAlmostEqual(a.real, b.real, places)
    test.assertAlmostEqual(a.imag, b.imag, places)


class ParsePath(unittest.TestCase):
    def test_absolute_and_relative_commands(self):
        (sub,) = parse_path("M10 10 h10 v10 H10 Z")
        self.assertTrue(sub.closed)
        self.assertEqual([s.end for s in sub.segments], [20 + 10j, 20 + 20j, 10 + 20j, 10 + 10j])

    def test_implicit_lineto_after_moveto(self):
        (sub,) = parse_path("m0 0 10 0 0 10z")
        self.assertEqual([s.end for s in sub.segments], [10 + 0j, 10 + 10j, 0j])

    def test_compact_numbers_and_arc_flags(self):
        (sub,) = parse_path("M0 0L1.5.5a1 1 0 01 2 2")
        self.assertEqual(sub.segments[0].end, 1.5 + 0.5j)
        close(self, sub.segments[1].end, 3.5 + 2.5j)

    def test_smooth_cubic_reflects_previous_handle(self):
        (sub,) = parse_path("M0 0C0 10 10 10 10 0S20 -10 20 0")
        self.assertEqual(sub.segments[1].c1, 10 - 10j)

    def test_quadratic_becomes_exact_cubic(self):
        (sub,) = parse_path("M0 0Q10 10 20 0T40 0")
        first, second = sub.segments
        self.assertIsInstance(first, Cubic)
        close(self, first.point(0.5), 10 + 5j)
        close(self, second.point(0.5), 30 - 5j)

    def test_subpaths_and_drawing_after_close(self):
        subs = parse_path("M0 0H10V10Z L5 5 M20 20H30")
        self.assertEqual(len(subs), 3)
        self.assertEqual(subs[1].start, 0j)
        self.assertFalse(subs[2].closed)

    def test_malformed_data_raises(self):
        for bad in ("L0 0", "M0 0 L1", "M0 0 A1 1 0 2 0 3 3", "M0 0 X"):
            with self.assertRaises(PathError, msg=bad):
                parse_path(bad)


class Geometry(unittest.TestCase):
    def test_arc_centre_form_and_exact_bbox(self):
        (sub,) = parse_path("M8 48A40 40 0 0 1 88 48")
        arc = sub.segments[0]
        self.assertIsInstance(arc, Arc)
        close(self, arc.centre, 48 + 48j)
        bbox = arc.bbox()
        for got, want in zip(bbox, (8, 8, 88, 48)):
            self.assertAlmostEqual(got, want, 6)

    def test_rotated_ellipse_bbox(self):
        (sub,) = parse_path(shape_path_data("ellipse", lambda n: {"rx": 10, "ry": 5}.get(n, 0)))
        rotated = sub.transformed(parse_transform("rotate(45)"))
        half = math.sqrt((100 + 25) / 2)
        for got, want in zip(rotated.bbox(), (-half, -half, half, half)):
            self.assertAlmostEqual(got, want, 6)

    def test_cubic_bbox_uses_extrema(self):
        (sub,) = parse_path("M0 0C0 40 40 40 40 0")
        self.assertAlmostEqual(sub.bbox()[3], 30.0, 6)

    def test_arc_too_small_is_scaled(self):
        (sub,) = parse_path("M0 0A5 5 0 0 1 40 0")
        self.assertAlmostEqual(sub.segments[0].radius_scale, 4.0, 6)

    def test_zero_radius_arc_is_a_line(self):
        (sub,) = parse_path("M0 0A0 5 0 0 1 10 0")
        self.assertIsInstance(sub.segments[0], Line)

    def test_node_tangents(self):
        (sub,) = parse_path("M0 20C0 10 10 0 20 0C30 0.5 40 10 40 20")
        (node,) = sub.nodes()
        self.assertAlmostEqual(node.turn, math.degrees(math.atan(0.05)), 6)
        self.assertAlmostEqual(turn_degrees(1, 1j), 90.0)

    def test_tangent_skips_zero_length_handle(self):
        (sub,) = parse_path("M0 0C0 0 10 10 20 0")
        close(self, sub.segments[0].start_tangent(), 10 + 10j)

    def test_closed_nodes_include_the_start(self):
        (sub,) = parse_path("M0 0H10V10H0Z")
        self.assertEqual(len(sub.nodes()), 4)
        self.assertTrue(all(abs(n.turn - 90) < 1e-9 for n in sub.nodes()))

    def test_transforms(self):
        m = parse_transform("translate(10 0) scale(2)")
        self.assertEqual(apply(m, 1 + 1j), 12 + 2j)
        self.assertTrue(is_conformal(parse_transform("rotate(30) scale(3)")))
        self.assertFalse(is_conformal(parse_transform("scale(1 2)")))
        self.assertFalse(is_conformal(parse_transform("skewX(10)")))
        with self.assertRaises(PathError):
            parse_transform("scale(1 2 3)")

    def test_rounded_rect(self):
        (sub,) = parse_path(shape_path_data("rect", lambda n: {"width": 20, "height": 10, "rx": 2}.get(n, 0)))
        kinds = [s.kind for s in sub.segments]
        self.assertEqual(kinds.count("A"), 4)
        self.assertEqual(sub.bbox(), (0, 0, 20, 10))


if __name__ == "__main__":
    unittest.main()
