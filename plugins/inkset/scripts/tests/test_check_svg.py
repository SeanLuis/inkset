"""Geometry checks (no browser needed). One fixture per check class in fixtures/."""
import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_svg  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(*names, manifest=None, role=None, **options):
    opts = check_svg.Options(sizes=options.pop("sizes", [16, 24, 32, 48]), **options)
    loaded = check_svg.load_manifest(FIXTURES / manifest) if manifest else None
    reports, *_ = check_svg.check_files([FIXTURES / n for n in names], opts, role, loaded)
    return reports


def labels(report, severity=None):
    return {(f.check, f.label) for f in report.findings if severity in (None, f.severity)}


def checks(report, severity=None):
    return {f.check for f in report.findings if severity in (None, f.severity)}


class Roles(unittest.TestCase):
    def test_role_from_file_name(self):
        cases = {"fake-counter-one-color.svg": "one-color", "stroke-positive.svg": "positive",
                 "off-grid-icon.svg": "icon", "kinked-node.svg": "master", "family/mark-negative.svg": "negative"}
        for name, role in cases.items():
            self.assertEqual(run(name)[0].role, role, name)

    def test_role_from_content_and_override(self):
        sheet = FIXTURES / "sheet.svg"
        self.addCleanup(sheet.unlink)
        sheet.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"><rect width="100" '
                         'height="50" fill="#fff"/><text x="5" y="20">Label</text></svg>')
        report = run("sheet.svg")[0]
        self.assertEqual(report.role, "sheet")
        self.assertNotIn("error", {f.severity for f in report.findings})
        forced = run("sheet.svg", role="master")[0]
        self.assertIn(("C-10", "live text in a mark file"), labels(forced, "error"))

    def test_manifest_role_wins_over_name(self):
        report = run("family/mark-negative.svg", manifest="family/brand.json")[0]
        self.assertEqual((report.role, report.role_source), ("negative", "brand.json"))


class GeometryChecks(unittest.TestCase):
    def test_structure(self):
        found = labels(run("broken.svg")[0], "error")
        self.assertTrue({f for f in found if f[0] == "S"})
        messages = " ".join(f.message for f in run("broken.svg")[0].findings)
        for text in ("duplicate id: a", "viewBox", "#missing"):
            self.assertIn(text, messages)

    def test_c1_ink_outside_viewbox(self):
        self.assertIn(("C-1", "ink outside the viewBox"), labels(run("clipped.svg")[0], "error"))

    def test_c1_padding_contract(self):
        report = run("loose-end.svg")[0]
        self.assertIn(("C-1", "padding contract"), labels(report, "warning"))
        self.assertEqual(report.metrics["padding"], {"top": 1, "right": 1, "bottom": 1, "left": 1})

    def test_c2_strokes_in_distribution_file(self):
        found = labels(run("stroke-positive.svg")[0], "warning")
        self.assertIn(("C-2", "stroked elements in a distribution file"), found)
        self.assertIn(("C-2", "miter joins that fall back to bevel"), found)

    def test_c3_skew_is_an_error(self):
        self.assertIn(("C-3", "non-uniform scale or skew"), labels(run("skewed.svg")[0], "error"))

    def test_c3_hidden_empty_and_deep(self):
        found = labels(run("hidden-groups.svg")[0], "warning")
        for label in ("hidden elements", "empty groups", "deep nesting", "transforms to flatten"):
            self.assertIn(("C-3", label), found)

    def test_c4_precision(self):
        self.assertIn(("C-4", "numbers beyond --precision"), labels(run("precision.svg")[0]))
        self.assertNotIn("C-4", checks(run("precision.svg", precision=5)[0]))

    def test_c4_grid_and_half_pixels(self):
        report = run("off-grid-icon.svg", grid=1.0, sizes=[24, 48])[0]
        found = labels(report)
        self.assertIn(("C-4", "nodes off the grid"), found)
        self.assertIn(("C-4", "edges between pixels at 24 px"), found)
        self.assertNotIn(("C-4", "edges between pixels at 48 px"), found)

    def test_c5_node_hygiene(self):
        found = labels(run("hygiene.svg")[0])
        for label in ("duplicate points", "zero-length handles", "collinear nodes", "tiny segments"):
            self.assertIn(("C-5", label), found)

    def test_c5_circles_are_not_degenerate(self):
        self.assertNotIn("C-5", checks(run("closed-counter.svg")[0]))

    def test_c6_almost_smooth_node(self):
        report = run("kinked-node.svg")[0]
        (finding,) = [f for f in report.findings if f.check == "C-6"]
        self.assertEqual(finding.label, "almost smooth nodes")
        self.assertEqual(finding.at, 20 + 0j)

    def test_c6_arc_scaled_up(self):
        self.assertIn(("C-6", "arcs scaled up"), labels(run("arc-small.svg")[0]))

    def test_c7_open_fill_and_loose_ends(self):
        self.assertIn(("C-7", "open filled subpaths"), labels(run("open-fill.svg")[0], "error"))
        loose = [f for f in run("loose-end.svg")[0].findings if f.label == "loose ends"]
        self.assertEqual([f.at for f in loose], [30 + 20j])   # the data-free line is exempt

    def test_c8_one_color_paints(self):
        report = run("paints-one-color.svg")[0]
        self.assertIn(("C-8", "one-color with several paints"), labels(report, "error"))
        self.assertIn(("C-8", "opacity below 1"), labels(report, "warning"))
        self.assertIn(("C-8", "gradients and patterns"), labels(report, "warning"))

    def test_c8_palette(self):
        report = run("paints-one-color.svg", manifest="brand.example.json")[0]
        self.assertIn(("C-8", "colours outside the palette"), labels(report, "error"))

    def test_c9_fake_counter(self):
        self.assertIn(("C-9", "fake counters (ground-coloured shapes over ink)"),
                      labels(run("fake-counter-one-color.svg")[0], "error"))

    def test_c9_lone_full_canvas_shape_is_the_mark(self):
        self.assertNotIn("C-9", checks(run("evenodd-hole.svg")[0]))

    def test_c10_portability(self):
        report = run("portability.svg")[0]
        found = labels(report)
        for label in ("editor namespaces", "metadata", "comments", "data URIs and external links",
                      "unprefixed CSS classes", "ids without a brand prefix"):
            self.assertIn(("C-10", label), found)
        self.assertIn(("C-10", "live text in a mark file"), labels(report, "error"))
        self.assertIn(("C-10", "raster images"), labels(report, "error"))
        allowed = run("portability.svg", allow_text=True)[0]
        self.assertIn(("C-10", "live text"), labels(allowed, "warning"))

    def test_c11_family_mismatch_and_declared_variant(self):
        names = ("family/mark.svg", "family/mark-one-color.svg", "family/mark-negative.svg")
        undeclared = {r.doc.path.name: r for r in run(*names)}
        self.assertIn(("C-11", "geometry differs from the master"), labels(undeclared["mark-negative.svg"], "error"))
        self.assertNotIn("C-11", checks(undeclared["mark-one-color.svg"]))
        declared = {r.doc.path.name: r for r in run(*names, manifest="family/brand.json")}
        self.assertNotIn("C-11", checks(declared["mark-negative.svg"]))
        self.assertTrue(any("declared optical variant" in n for n in declared["mark-negative.svg"].notes))

    def test_c16_only_declared_targets(self):
        report = run("safe-zone-icon.svg")[0]
        self.assertNotIn("C-16", checks(report))
        self.assertTrue(any("no icon targets declared" in n for n in report.notes))

    def test_c16_declared_targets(self):
        manifest = FIXTURES / "icon-brand.json"
        self.addCleanup(manifest.unlink)
        targets = ["material", "android", "maskable"]
        manifest.write_text(json.dumps({"files": {name: {"role": "icon", "targets": targets}
                                                  for name in ("safe-zone-icon.svg", "centred-icon.svg")}}))
        found = labels(run("safe-zone-icon.svg", manifest="icon-brand.json")[0], "error")
        for label in ("outside Material live area", "outside Android 66/108 safe zone", "outside maskable 40% circle"):
            self.assertIn(("C-16", label), found)
        self.assertNotIn("C-16", checks(run("centred-icon.svg", manifest="icon-brand.json")[0]))


class Manifest(unittest.TestCase):
    def test_example_schema_loads(self):
        manifest = check_svg.load_manifest(FIXTURES / "brand.example.json")
        self.assertEqual(manifest.palette["ink"], "#1F4D3F")
        spec = manifest.files["negative.svg"]
        self.assertEqual((spec.variant_of, spec.max_delta), ("symbol.svg", 0.8))
        self.assertEqual(manifest.files["symbol.svg"].padding, (0.0, 0.0, 0.0, 0.0))

    def test_bad_manifests_are_rejected(self):
        bad = FIXTURES / "bad-brand.json"
        self.addCleanup(bad.unlink)
        for text in ('{"palette": {"ink": "teal-ish"}}', '{"files": {"a.svg": {"role": "logo"}}}',
                     '{"files": {"a.svg": {"optical_variant": {"max_delta": 1}}}}'):
            bad.write_text(text)
            with self.assertRaises(ValueError, msg=text):
                check_svg.load_manifest(bad)

    def test_family_reference_is_never_a_declared_variant(self):
        manifest = FIXTURES / "family" / "positive-brand.json"
        self.addCleanup(manifest.unlink)
        manifest.write_text(json.dumps({"files": {
            "mark.svg": {"role": "positive"}, "mark-one-color.svg": {"role": "positive"},
            "mark-negative.svg": {"role": "positive", "optical_variant": {"of": "mark.svg", "max_delta": 0.6}}}}))
        reports = run("family/mark-negative.svg", "family/mark-one-color.svg", "family/mark.svg",
                      manifest="family/positive-brand.json")
        self.assertEqual([checks(r) for r in reports], [set(), set(), set()])
        self.assertIn("geometry matches mark.svg", reports[1].notes)

    def test_unbounded_optical_variant_warns(self):
        manifest = FIXTURES / "family" / "loose-brand.json"
        self.addCleanup(manifest.unlink)
        manifest.write_text(json.dumps({"files": {"mark-negative.svg": {
            "role": "negative", "optical_variant": {"of": "mark.svg", "delta": "counter +0.4"}}}}))
        reports = run("family/mark.svg", "family/mark-negative.svg", manifest="family/loose-brand.json")
        self.assertIn(("C-11", "unbounded optical variants"), labels(reports[1], "warning"))


class CommandLine(unittest.TestCase):
    def main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_svg.main([*map(str, args)])
        return code, out.getvalue()

    def test_exit_codes(self):
        self.assertEqual(self.main(FIXTURES / "kinked-node.svg")[0], 0)
        self.assertEqual(self.main(FIXTURES / "open-fill.svg")[0], 1)

    def test_summary_comes_first_with_counts_and_fixes(self):
        code, text = self.main(FIXTURES / "bad-mark-one-color.svg")
        self.assertEqual(code, 1)
        self.assertLess(text.index("Summary"), text.index("Details"))
        self.assertLess(text.index("Details"), text.index("How to fix"))
        self.assertIn("  C-9   fake counters: 2 errors", text)
        self.assertIn("ERROR: C-9", text)
        self.assertIn(check_svg.CHECKS["C-9"].fix, text)

    def test_json(self):
        code, text = self.main(FIXTURES / "fake-counter-one-color.svg", "--json")
        data = json.loads(text)
        self.assertEqual(code, 1)
        self.assertEqual(data["files"][0]["role"], "one-color")
        self.assertIn("C-9", {f["check"] for f in data["files"][0]["findings"]})
        self.assertGreater(data["errors"], 0)

    def test_render_without_chrome_warns_and_skips(self):
        previous = os.environ.get("INKSET_CHROME")
        os.environ["INKSET_CHROME"] = ""
        self.addCleanup(lambda: os.environ.__setitem__("INKSET_CHROME", previous) if previous is not None
                        else os.environ.pop("INKSET_CHROME", None))
        code, text = self.main(FIXTURES / "kinked-node.svg", "--render")
        self.assertEqual(code, 0)
        self.assertIn("WARNING: render checks C-12..C-15 skipped", text)


if __name__ == "__main__":
    unittest.main()
