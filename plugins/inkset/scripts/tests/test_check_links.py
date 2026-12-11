import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_links  # noqa: E402

LINKS = Path(__file__).resolve().parent / "fixtures" / "links"


class CheckLinks(unittest.TestCase):
    def test_broken_links_are_found(self):
        broken = {(md.name, target, reason) for md, _, target, reason in check_links.broken_links(LINKS)}
        self.assertEqual(broken, {
            ("README.md", "docs/missing.md", "missing file"),
            ("README.md", "docs/guide.md#nowhere", "no such heading"),
            ("guide.md", "gone.png", "missing file"),
        })

    def test_exit_code(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check_links.main([str(LINKS)]), 1)
            self.assertEqual(check_links.main([str(LINKS / "docs" / "nothing")]), 2)

    def test_fixtures_folders_are_skipped(self):
        tests_dir = LINKS.parents[1]
        self.assertEqual(list(check_links.broken_links(tests_dir)), [])

    def test_slug(self):
        self.assertEqual(check_links.slug("2. Choose the *guide* family"), "2-choose-the-guide-family")
        self.assertEqual(check_links.slug("Año y señal"), "año-y-señal")


if __name__ == "__main__":
    unittest.main()
