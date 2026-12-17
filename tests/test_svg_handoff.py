"""Exercise the installed-style SVG checker on copies of the synthetic chart."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/scientific-figure-workflow/scripts/check_svg_handoff.py"
EXAMPLE = ROOT / "examples/denominator-audit/coverage.svg"


class HandoffTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.original = EXAMPLE.read_text(encoding="utf-8")
        self.export = Path(folder.name) / "final copy.svg"

    def compare(self, content, reverse=False):
        self.export.write_bytes(content.encode("utf-8"))
        paths = (self.export, EXAMPLE) if reverse else (EXAMPLE, self.export)
        run = subprocess.run([sys.executable, "-B", str(CHECK), *map(str, paths)],
                             text=True, capture_output=True)
        self.assertEqual(self.export.read_bytes(), content.encode("utf-8"))
        return run

    def test_preserves_meaning_after_id_and_whitespace_changes(self):
        final = (self.original.replace("coverage-title", "a")
                 .replace("coverage-description", "b")
                 .replace("145 of 200", "145\n  of 200"))
        run = self.compare(final)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_fails_when_only_the_counts_change(self):
        # Both fractions are 72.50%. All visible labels and bars are untouched.
        final = self.original.replace("145 of 200", "290 of 400")
        run = self.compare(final)
        self.assertEqual(run.returncode, 1)
        self.assertIn("<desc> text changed", run.stderr)
        self.assertNotIn("290", run.stderr)

    def test_damaged_export(self):
        title = '<title id="coverage-title">Paired measurement coverage</title>'
        cases = [
            ('role="img"', '', 'role="img"'),
            ('role="img"', 'role="img" aria-hidden="true"', "aria-hidden"),
            ('id="coverage-title"', '', "target is missing"),
            ('<rect ', '<rect id="coverage-title" ', "duplicated"),
            ('aria-describedby="coverage-description"', '', "one ID"),
            ('aria-labelledby="coverage-title"', 'aria-labelledby="coverage-title x"', "one ID"),
            ('aria-labelledby="coverage-title"', 'aria-labelledby="coverage-title&#160;"', "missing"),
            ('aria-labelledby="coverage-title"', 'aria-labelledby="coverage-description"', "point to"),
            (title, f"<g>{title}</g>", "direct <title>"),
            ('Paired measurement coverage</title>', ' </title>', "empty <title>"),
            ('Paired measurement coverage</title>', 'New</title>', "<title> text changed"),
            ('<desc ', '<desc>Extra</desc><desc ', "direct <desc>"),
            ('</svg>', '', "invalid XML"),
        ]
        for old, new, error in cases:
            with self.subTest(change=old, replacement=new):
                final = self.original.replace(old, new, 1)
                run = self.compare(final)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertIn(error, run.stderr)

    def test_invalid_approved_copy_is_reported_first(self):
        run = self.compare(self.original.replace('role="img"', ''), reverse=True)
        self.assertEqual(run.returncode, 1)
        self.assertIn("Approved SVG:", run.stderr)

    def test_requires_a_separate_readable_export(self):
        for path, error in [(EXAMPLE, "separate files"), (self.export, "cannot read file")]:
            with self.subTest(error=error):
                run = subprocess.run([sys.executable, "-B", str(CHECK), str(EXAMPLE), str(path)],
                                     text=True, capture_output=True)
                self.assertEqual(run.returncode, 1)
                self.assertIn(error, run.stderr)

    def test_changed_visible_mark_needs_a_separate_check(self):
        final = self.original.replace("#087568", "#753349")
        self.assertNotEqual(final, self.original)
        run = self.compare(final)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Check data, marks and delivery separately", run.stdout)


if __name__ == "__main__":
    unittest.main()
