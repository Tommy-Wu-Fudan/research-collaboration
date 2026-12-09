"""Regression checks for interval inputs and data-derived coverage figures."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "skills/scientific-figure-workflow/scripts/check_intervals.py"
PLOT = ROOT / "examples/denominator-audit/plot_coverage.py"
SVG = "{http://www.w3.org/2000/svg}"


class FigureWorkflowTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_interval_checks(self):
        cases = [
            ("reversed bounds", "1,2,0.5", "1", "linear", "lower exceeds upper"),
            ("wrong ratio null", "1,0.5,2", "0", "linear", "displayed null of 1"),
            ("zero on linear axis", "0.5,0,1.2", "1", "linear", None),
            ("zero on log axis", "0.5,0,1.2", "1", "log", "requires positive"),
            ("positive bounds on log axis", "1,0.5,2", "1", "log", None),
        ]
        table = self.folder / "intervals.csv"
        for name, values, null, axis, error in cases:
            with self.subTest(name=name):
                table.write_text("label,estimate,lower,upper\nStudy," + values + "\n",
                                 encoding="utf-8")
                run = subprocess.run(
                    [sys.executable, "-B", str(CHECKER), str(table), "--effect-scale",
                     "ratio", "--displayed-null", null, "--axis", axis],
                    capture_output=True, text=True,
                )
                if error:
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn(error, run.stderr)
                else:
                    self.assertEqual(run.returncode, 0, run.stderr)

    def render_changed_data(self):
        source = self.folder / "sites.csv"
        source.write_text("site,eligible,paired,paired_events\n"
                          "West,24,9,1\nEast,16,10,2\n", encoding="utf-8")
        output = self.folder / "coverage.svg"
        subprocess.run([sys.executable, "-B", str(PLOT), "--input", str(source),
                        "--output", str(output)], check=True, capture_output=True, text=True)
        return ET.parse(output).getroot()

    def assert_coverage(self, document):
        ticks = {t.text: float(t.attrib["x"]) for t in document.iter(SVG + "text")
                 if t.text in ("0%", "100%")}
        start, end = ticks["0%"], ticks["100%"]
        self.assertGreater(end, start)

        # The pooled fraction uses total counts. The two sites have different sizes.
        expected = {"Site West": (9, 24), "Site East": (10, 16), "All sites": (19, 40)}
        groups = [g for g in document.iter(SVG + "g")
                  if g.find(f"{SVG}rect[@class='observed']") is not None]
        names = []
        for group in groups:
            labels = [t.text for t in group.findall(SVG + "text")]
            name = next((label for label in labels if label in expected), None)
            self.assertIn(name, expected, labels)
            names.append(name)
            paired, eligible = expected[name]
            self.assertIn(f"{paired} / {eligible}", labels)
            self.assertIn(f"{paired / eligible:.2%}", labels)
            bar = group.find(f"{SVG}rect[@class='observed']")
            left, width = float(bar.attrib["x"]), float(bar.attrib["width"])
            self.assertAlmostEqual(left, start)
            fraction_from_endpoint = (left + width - start) / (end - start)
            self.assertAlmostEqual(fraction_from_endpoint, paired / eligible, places=7)
        self.assertCountEqual(names, expected)

    def test_render_uses_new_input(self):
        self.assert_coverage(self.render_changed_data())

    def test_altered_endpoint_and_stale_label_are_detected(self):
        for defect in ("endpoint", "label"):
            with self.subTest(defect=defect):
                figure = self.render_changed_data()
                if defect == "endpoint":
                    bar = figure.find(f".//{SVG}rect[@class='observed']")
                    bar.set("width", str(float(bar.attrib["width"]) + 5))
                else:
                    label = next(t for t in figure.iter(SVG + "text") if t.text == "9 / 24")
                    label.text = "92 / 120"
                with self.assertRaises(AssertionError):
                    self.assert_coverage(figure)


if __name__ == "__main__":
    unittest.main()
