"""Render checks C-12..C-15. Pixel analysis runs on synthetic masks; Chrome tests skip without Chrome."""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_svg  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
CHROME = check_svg.find_chrome()


def mask_from(rows):
    return bytes(1 if ch == "#" else 0 for row in rows for ch in row), len(rows[0]), len(rows)


class PixelAnalysis(unittest.TestCase):
    def test_enclosed_counters(self):
        mask, w, h = mask_from(["#####", "#...#", "#####", "#....", "#####"])
        self.assertEqual(check_svg.enclosed_counters(mask, w, h, min_area=1), [3])

    def test_thin_runs_measure_a_channel(self):
        rows = ["." * 40] + ["." + "#" * 10 + "...." + "#" * 10 + "." * 15 for _ in range(30)] + ["." * 40]
        mask, w, h = mask_from(rows)
        (gap, x, _), = check_svg.thin_runs(mask, w, h, 0, limit=1)
        self.assertEqual(gap, 4)
        self.assertIn(x, (12, 13))
        widths = [run[0] for run in check_svg.thin_runs(mask, w, h, 1)]
        self.assertEqual(min(widths), 10)

    def test_thin_runs_ignore_round_apex(self):
        size = 61
        rows = ["".join("." if (x - 30) ** 2 + (y - 30) ** 2 <= 20 ** 2 else "#" for x in range(size))
                for y in range(size)]
        mask, w, h = mask_from(rows)
        gaps = check_svg.thin_runs(mask, w, h, 0)
        self.assertGreaterEqual(gaps[0][0], 35)   # the disc is ~41 px across; no apex slivers


def png_size(path):
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


@unittest.skipUnless(CHROME, "Chrome or Chromium not found")
class ChromeProbes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names = ("closed-counter.svg", "evenodd-hole.svg", "overlap.svg", "kinked-node.svg")
        opts = check_svg.Options(sizes=[16, 48], render=True)
        reports, warnings, status, _ = check_svg.check_files([FIXTURES / n for n in names], opts)
        cls.reports = {r.doc.path.name: r for r in reports}
        cls.warnings = warnings

    def labels(self, name):
        return {(f.check, f.severity, f.label) for f in self.reports[name].findings}

    def test_no_run_warnings(self):
        self.assertEqual(self.warnings, [])

    def test_c12_counter_closes_at_16(self):
        found = self.labels("closed-counter.svg")
        self.assertIn(("C-12", "error", "counters closed at 16 px"), found)
        self.assertNotIn(("C-12", "error", "counters closed at 48 px"), found)

    def test_c13_fill_rule_dependent_hole(self):
        self.assertIn(("C-13", "warning", "holes that depend on the fill rule"), self.labels("evenodd-hole.svg"))

    def test_c14_overlap(self):
        self.assertIn(("C-14", "warning", "overlapping shapes of one colour"), self.labels("overlap.svg"))

    def test_clean_file_has_no_render_findings(self):
        render = {f[0] for f in self.labels("kinked-node.svg")} & set(check_svg.RENDER_CHECKS)
        self.assertEqual(render, set())
        self.assertTrue(any(n.startswith("pixel probe") for n in self.reports["kinked-node.svg"].notes))

    def test_c15_contact_sheet_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sheet.png"
            opts = check_svg.Options(sizes=[16, 32], render=True, sheet=out, zoom="auto")
            reports, _, _, sheets = check_svg.check_files([FIXTURES / "closed-counter.svg"], opts)
            self.assertEqual(sheets, [str(out)])
            width, height = png_size(out)
            self.assertGreater(width, 600)
            self.assertGreater(height, 300)


if __name__ == "__main__":
    unittest.main()
