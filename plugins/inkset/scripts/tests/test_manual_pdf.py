"""Tests for build_manual.py (Markdown converter, brand tokens, PDF build) and check_pdf.py.

    python3 -m unittest discover -s plugins/inkset/scripts/tests -p "test_manual_pdf.py"

The end-to-end test builds the Umbral Sur manual into a temporary folder and is
skipped when Chrome or Chromium is not installed.
"""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import build_manual as bm  # noqa: E402
import check_pdf as cp  # noqa: E402

UMBRAL = SCRIPTS.parent / "examples" / "umbral-sur"


def md(text, **hooks):
    return bm.Markdown(**hooks).convert(text)


class InlineTests(unittest.TestCase):
    def test_bold_italic_code(self):
        out = md("Use **bold**, *italic*, _also italic_ and `a*b*c`.")
        self.assertIn("<strong>bold</strong>", out)
        self.assertIn("<em>italic</em>", out)
        self.assertIn("<em>also italic</em>", out)
        self.assertIn("<code>a*b*c</code>", out)

    def test_underscores_inside_words_stay(self):
        self.assertIn("brand_role_variant", md("Name files brand_role_variant.svg"))

    def test_escapes_and_html(self):
        out = md(r"Not \*emphasis\* and <script>x</script> & co")
        self.assertIn("*emphasis*", out)
        self.assertNotIn("<em>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("&amp; co", out)

    def test_links_and_autolinks(self):
        out = md('See [WCAG **2.2**](https://www.w3.org/TR/WCAG22/ "spec") or <https://example.org>.')
        self.assertIn('<a href="https://www.w3.org/TR/WCAG22/" title="spec">WCAG <strong>2.2</strong></a>', out)
        self.assertIn('<a href="https://example.org">https://example.org</a>', out)

    def test_link_hook_turns_local_links_into_text(self):
        out = md("Open [symbol.svg](symbol.svg) or [the spec](https://x.org).",
                 link_hook=lambda url: None if not url.startswith("http") else url)
        self.assertIn('<span class="file-ref">symbol.svg</span>', out)
        self.assertIn('<a href="https://x.org">', out)

    def test_inline_image(self):
        out = md('Text ![alt *text*](<a b.svg>) after', image_hook=lambda s: ("x/" + s, "width: 5px"))
        self.assertIn('<img src="x/a b.svg" alt="alt text" style="width: 5px">', out)

    def test_hard_break(self):
        self.assertIn("one<br>", md("one  \ntwo"))


class BlockTests(unittest.TestCase):
    def test_headings_ids_unique_and_ascii(self):
        conv = bm.Markdown()
        out = conv.convert("# Título Ñandú\n\n## Colour\n\n## Colour\n\n### Custom {#mine}\n")
        self.assertIn('<h1 id="titulo-nandu">Título Ñandú</h1>', out)
        self.assertIn('<h2 id="colour">', out)
        self.assertIn('<h2 id="colour-2">', out)
        self.assertIn('<h3 id="mine">Custom</h3>', out)
        self.assertEqual([h[0] for h in conv.headings], [1, 2, 2, 3])

    def test_setext_heading(self):
        self.assertIn("<h2", md("Section\n-------\n\nBody"))
        self.assertIn("<h1", md("Title\n=====\n"))

    def test_paragraphs(self):
        out = md("First line\ncontinues.\n\nSecond.")
        self.assertEqual(out.count("<p>"), 2)
        self.assertIn("First line\ncontinues.", out)

    def test_figure_from_lone_image(self):
        out = md('![Two arches on a grid](construction.svg)')
        self.assertTrue(out.startswith("<figure><img"))
        self.assertIn("<figcaption>Two arches on a grid</figcaption>", out)
        out = md('![alt](a.svg "Caption from title")')
        self.assertIn("<figcaption>Caption from title</figcaption>", out)

    def test_table_alignment_code_and_escaped_pipe(self):
        out = md("| Role | Hex | Ratio |\n| :--- | :---: | ---: |\n| ink | `#1F4D3F` | 8.8:1 |\n"
                 "| a \\| b | `x|y` | 3 |\n")
        self.assertIn("<thead><tr><th style=\"text-align:left\">Role</th>", out)
        self.assertIn('<td style="text-align:center"><code>#1F4D3F</code></td>', out)
        self.assertIn('<td style="text-align:right">8.8:1</td>', out)
        self.assertIn("a | b", out)
        self.assertIn("<code>x|y</code>", out)
        self.assertEqual(out.count("<tr>"), 3)

    def test_table_short_rows_padded(self):
        out = md("| a | b |\n| - | - |\n| 1 |\n")
        self.assertIn("<td>1</td><td></td>", out)

    def test_unordered_and_nested_list(self):
        out = md("- one\n- two\n  - two a\n  - two b\n- three\n")
        self.assertEqual(out.count("<ul>"), 2)
        self.assertIn("<li>one</li>", out)
        self.assertIn("<li>two a</li>", out)

    def test_ordered_list_start_and_loose(self):
        out = md("3. three\n4. four\n")
        self.assertIn('<ol start="3">', out)
        self.assertIn("<li>three</li>", out)
        loose = md("1. one\n\n2. two\n")
        self.assertIn("<li><p>one</p></li>", loose)

    def test_list_lazy_continuation(self):
        out = md("- a long item\ncontinued here\n- b\n")
        self.assertIn("a long item\ncontinued here", out)

    def test_blockquote_with_list(self):
        out = md("> The grid is for rebuilds.\n>\n> - one\n> - two\n")
        self.assertTrue(out.startswith("<blockquote>"))
        self.assertIn("<p>The grid is for rebuilds.</p>", out)
        self.assertIn("<ul>", out)

    def test_horizontal_rules(self):
        for rule in ("---", "***", "___", "- - -"):
            self.assertEqual(md(f"a\n\n{rule}\n\nb").count("<hr>"), 1, rule)

    def test_fenced_code_is_escaped(self):
        out = md("```python\nif a < b:\n    print('**')\n```\n")
        self.assertIn('<pre><code class="language-python">if a &lt; b:\n    print(\'**\')</code></pre>', out)

    def test_raw_html_block_passes_through(self):
        self.assertIn('<div class="page-break"></div>', md('<div class="page-break"></div>\n\nText'))


class BrandTests(unittest.TestCase):
    def test_palette_roles_and_dict_values(self):
        tokens = bm.palette_roles({"palette": {"ink": {"hex": "#1F4D3F"}, "paper": "#F4F6F3", "accent": "#5A3E9B"}})
        self.assertEqual(tokens["ink"], "#1F4D3F")
        self.assertEqual(tokens["paper"], "#F4F6F3")
        self.assertEqual(tokens["head"], "#1F4D3F")

    def test_light_ink_does_not_set_headings(self):
        tokens = bm.palette_roles({"palette": {"ink": "#F2C14E"}})
        self.assertEqual(tokens["head"], "#1d1d1b")

    def test_font_stacks_from_string_and_dict(self):
        body, head, _, _ = bm.font_stacks({"type": {"sheets": "Atkinson Hyperlegible (SIL OFL), fallback Segoe UI, Arial"}})
        self.assertEqual(body, ["Atkinson Hyperlegible", "Segoe UI", "Arial"])
        self.assertEqual(head, body)
        body, head, _, _ = bm.font_stacks({"type": {"body": {"family": "Source Serif 4", "fallback": ["Georgia"]},
                                              "display": "Barlow Condensed"}})
        self.assertEqual(body, ["Source Serif 4", "Georgia"])
        self.assertEqual(head, ["Barlow Condensed"])
        self.assertEqual(bm.css_stack(body, "serif"), '"Source Serif 4", "Georgia", serif')

    def test_type_shapes_from_real_brand_files(self):
        # Umbral Sur: one string role
        body, head, _, _ = bm.font_stacks({"type": {"sheets": "Atkinson Hyperlegible (SIL OFL), fallback Arial"}})
        self.assertEqual(body[0], "Atkinson Hyperlegible")
        # Ostra / Lido: display + reading dicts, a logotype block with no family, metadata keys
        brand = {"type": {"name": "Lido type", "license": "OFL",
                          "display": {"family": "Barlow Condensed", "weights": [500, 600], "fallback": "'Arial Narrow', sans-serif"},
                          "reading": {"family": "Barlow", "weight": 400, "fallback": ["Arial"]},
                          "logotype": {"drawing": "outlined", "pairs": {"AV": 6}}}}
        body, head, weights, _ = bm.font_stacks(brand)
        self.assertEqual(body, ["Barlow", "Arial"])
        self.assertEqual(head, ["Barlow Condensed", "Arial Narrow", "sans-serif"])
        self.assertEqual(weights["barlow condensed"], {500, 600})
        # Oxbow: a list of specs with slash-separated roles and axes
        brand = {"type": [{"role": "wordmark source", "family": "Archivo", "axes": {"wght": 900.0}},
                          {"role": "display/body/label", "family": "Archivo", "fallback": "Helvetica Neue, Arial"},
                          {"role": "data", "family": "IBM Plex Mono"}]}
        body, head, weights, _ = bm.font_stacks(brand)
        self.assertEqual(body, ["Archivo", "Helvetica Neue", "Arial"])
        self.assertEqual(head, body)
        self.assertIn(900, weights["archivo"])
        # Tessera: the wordmark role is artwork and never sets text
        brand = {"type": {"wordmark": {"family": "Alegreya Sans SC"}, "ui": {"family": "Alegreya Sans"}}}
        self.assertEqual(bm.font_stacks(brand)[0], ["Alegreya Sans"])
        # Odd shapes do not crash
        for raw in ({"name": "x"}, {"display": 12}, [], "", {"family": "Solo"}, [1, "Inter"]):
            bm.font_stacks({"type": raw})
        self.assertEqual(bm.font_stacks({"type": {"family": "Solo"}})[0], ["Solo"])

    def test_parse_instances(self):
        self.assertEqual(bm.parse_instances(["Zilla Slab:wght=700", "Archivo:wght=900,wdth=118"]),
                         {"zilla slab": [{"wght": 700.0}], "archivo": [{"wght": 900.0, "wdth": 118.0}]})

    def test_contrast(self):
        self.assertAlmostEqual(bm.contrast("#000000", "#ffffff"), 21, places=3)
        self.assertGreater(bm.contrast("#1F4D3F", "#F4F6F3"), 8)


# ---- check_pdf on hand-made PDFs ---------------------------------------------------------------
def make_pdf(pages, font_embedded=False, title="Test"):
    """Write a minimal PDF. pages: list of (width, height, content bytes)."""
    objects = {}
    font_file = b""
    objects[3] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    if font_embedded:
        objects[3] = b"<< /Type /Font /Subtype /TrueType /BaseFont /ABCDEF+Brand /FontDescriptor 4 0 R >>"
        objects[4] = b"<< /Type /FontDescriptor /FontName /ABCDEF+Brand /FontFile2 5 0 R >>"
        font_file = zlib.compress(b"fake font program")
        objects[5] = b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(font_file) + font_file + b"\nendstream"
    kids = []
    num = 10
    for width, height, content in pages:
        body = zlib.compress(content)
        objects[num + 1] = b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(body) + body + b"\nendstream"
        objects[num] = (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R "
                        b"/Resources << /Font << /F1 3 0 R >> >> >>" % (width, height, num + 1))
        kids.append(b"%d 0 R" % num)
        num += 2
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[2] = b"<< /Type /Pages /Kids [" + b" ".join(kids) + b"] /Count %d >>" % len(pages)
    objects[9] = b"<< /Title (" + title.encode() + b") >>"
    out, offsets = bytearray(b"%PDF-1.4\n"), {}
    for key in sorted(objects):
        offsets[key] = len(out)
        out += b"%d 0 obj\n" % key + objects[key] + b"\nendobj\n"
    xref = len(out)
    size = max(objects) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % size
    for key in range(1, size):
        out += (b"%010d 00000 n \n" % offsets[key]) if key in offsets else b"0000000000 65535 f \n"
    out += b"trailer\n<< /Size %d /Root 1 0 R /Info 9 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, xref)
    return bytes(out)


TEXT = b"BT /F1 12 Tf 72 720 Td (Hello \\(world\\)) Tj ET 0 0 100 100 re f"


class CheckPdfTests(unittest.TestCase):
    def check(self, data, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.pdf"
            path.write_bytes(data)
            report = cp.inspect(path)
            return report, cp.evaluate(report, **kwargs)

    def test_clean_document(self):
        report, (errors, warnings) = self.check(make_pdf([(595, 842, TEXT)] * 2, font_embedded=True))
        self.assertEqual(errors, [])
        self.assertEqual(len(report["pages"]), 2)
        self.assertEqual(report["title"], "Test")
        self.assertEqual(report["pages"][0]["marks"]["text"], 1)
        self.assertEqual(report["pages"][0]["marks"]["paths"], 1)
        self.assertEqual(report["fonts"][0]["name"], "Brand")
        self.assertTrue(report["fonts"][0]["subset"])

    def test_unembedded_font_fails_unless_allowed(self):
        _, (errors, _) = self.check(make_pdf([(595, 842, TEXT)]))
        self.assertTrue(any("not embedded: Helvetica" in e for e in errors))
        _, (errors, warnings) = self.check(make_pdf([(595, 842, TEXT)]), allow_unembedded=True)
        self.assertEqual(errors, [])
        self.assertTrue(any("not embedded" in w for w in warnings))

    def test_blank_page_and_size_mismatch(self):
        _, (errors, _) = self.check(make_pdf([(595, 842, TEXT), (612, 792, b"q Q")], font_embedded=True))
        self.assertTrue(any("blank pages: p. 2" in e for e in errors))
        self.assertTrue(any("page sizes differ" in e for e in errors))

    def test_expect_size(self):
        _, (errors, _) = self.check(make_pdf([(612, 792, TEXT)], font_embedded=True), expect_size="a4")
        self.assertTrue(any("not A4" in e for e in errors))

    def test_no_pages(self):
        _, (errors, _) = self.check(make_pdf([]))
        self.assertIn("the document has no pages", errors)

    def test_page_range_format(self):
        self.assertEqual(cp.fmt_pages([1, 2, 3, 5, 7, 8]), "1–3, 5, 7–8")

    def test_not_a_pdf(self):
        with self.assertRaises(cp.PDFError):
            cp.PDF(b"hello")


# ---- End to end ---------------------------------------------------------------------------------
@unittest.skipUnless(cp.find_chrome(), "Chrome or Chromium is not installed")
class EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = Path(cls.tmp.name)
        cls.html, cls.pdf, cls.info = bm.build(UMBRAL / "manual.md", out_dir=out, log=lambda *a: None)
        cls.report = cp.inspect(cls.pdf)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pdf_passes_the_checker(self):
        errors, _ = cp.evaluate(self.report, expect_size="a4")
        self.assertEqual(errors, [])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cp.main([str(self.pdf), "--expect-size", "a4"]), 0)
        self.assertIn("0 error(s)", out.getvalue())

    def test_structure(self):
        chapters = self.info["chapters"]
        self.assertGreaterEqual(len(chapters), 8)
        # cover + contents + one page per chapter at least
        self.assertGreaterEqual(len(self.report["pages"]), len(chapters) + 2)
        self.assertEqual(self.report["title"], "Umbral Sur · Symbol manual · 2.0")
        self.assertTrue(all(f["embedded"] for f in self.report["fonts"]))
        self.assertGreater(sum(1 for p in self.report["pages"] if p["marks"]["paths"]), 5, "SVG figures stay vector")

    def test_contents_page_numbers_match_the_pdf(self):
        pages = bm.chapter_pages(self.pdf, {c["id"] for c in self.info["chapters"]})
        html = self.html.read_text(encoding="utf-8")
        for chapter in self.info["chapters"]:
            self.assertIn(chapter["id"], pages)
            self.assertIn(f'<span class="p">{pages[chapter["id"]]}</span>', html)
        self.assertEqual(pages[self.info["chapters"][0]["id"]], 3)

    def test_local_links_do_not_leak_paths(self):
        self.assertEqual(sum(p["links"]["local"] for p in self.report["pages"]), 0)
        self.assertNotIn(b"file://", self.pdf.read_bytes())

    def test_letter_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, pdf, _ = bm.build(UMBRAL / "manual.md", out_dir=tmp, size="letter", continuous=True,
                                 log=lambda *a: None)
            report = cp.inspect(pdf)
            self.assertEqual(cp.evaluate(report, expect_size="letter")[0], [])


if __name__ == "__main__":
    unittest.main()
