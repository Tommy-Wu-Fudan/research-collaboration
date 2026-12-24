"""Audit the actual SVG against independent counts and displayed tick positions."""

import csv
import math
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/scientific-figure-workflow/scripts/check_intervals.py"
EXAMPLE = ROOT / "examples/forest-plot"
SVG = "{http://www.w3.org/2000/svg}"


class WindowTests(unittest.TestCase):
    def check(self, values, bounds=("0.5", "2"), scale="ratio", axis="log", null="1"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            data = "label,estimate,lower,upper\nExample," + values + "\n"
            path.write_bytes(data.encode())
            run = subprocess.run([sys.executable, "-B", str(CHECK), str(path),
                                  "--effect-scale", scale, "--displayed-null", null,
                                  "--axis", axis, "--xlim", *bounds],
                                 capture_output=True, text=True)
            self.assertEqual(path.read_bytes(), data.encode())
            return run

    def test_clipped_ends_are_independent(self):
        for values, expected in [("1,0.5,2", ""), ("0.75,0.25,2", "left"),
                                 ("1.3,0.5,3", "right"), ("1,0.1,4", "left and right")]:
            with self.subTest(values=values):
                run = self.check(values)
                self.assertEqual(run.returncode, 0, run.stderr)
                if expected:
                    self.assertIn(f"line 2: interval extends {expected}.", run.stdout)
                else:
                    self.assertNotIn("REVIEW line 2", run.stdout)

    def test_hidden_points_and_invisible_intervals(self):
        for values, message in [("0.4,0.3,0.9", "point estimate outside"),
                                ("3,2.7,4", "entirely outside"),
                                ("0.4,0.2,0.5", "only touches")]:
            with self.subTest(values=values):
                run = self.check(values)
                self.assertEqual(run.returncode, 1)
                self.assertIn(message, run.stderr)
                self.assertIn("line 2", run.stderr)

    def test_review_instead_of_rewriting(self):
        for values, message in [("1.6,0.65,1.2", "outside interval"),
                                ("2,1.3,2.5", "on axis edge")]:
            run = self.check(values)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(message, run.stdout)

    def test_bounds_use_input_units(self):
        for bounds, reason in [(("2", "1"), "increasing"), (("0", "2"), "positive"),
                               (("2", "3"), "reference"), (("nan", "2"), "finite")]:
            run = self.check("1,0.8,1.2", bounds)
            self.assertEqual(run.returncode, 1)
            self.assertIn(reason, run.stderr)
        run = self.check("0,-1.2,0.5", ("-1", "1"), "log-ratio", "linear", "0")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("extends left.", run.stdout)


class ForestPlotTests(unittest.TestCase):
    def test_linked_output_cannot_overwrite_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "counts.csv"
            data = (EXAMPLE / "counts.csv").read_bytes()
            source.write_bytes(data)
            try:
                (Path(folder) / "intervals.csv").hardlink_to(source)
            except OSError as exc:
                self.skipTest(f"hard links unavailable: {exc}")
            run = subprocess.run([sys.executable, "-B", str(EXAMPLE / "plot.py"),
                                  "--input", str(source), "--out-dir", folder],
                                 capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("unlinked output", run.stderr)
            self.assertEqual(source.read_bytes(), data)
            self.assertFalse((Path(folder) / "forest.svg").exists())

    def test_regenerate_and_inspect(self):
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, "-B", str(EXAMPLE / "plot.py"), "--out-dir", folder],
                           check=True)
            for name in ("intervals.csv", "forest.svg"):
                self.assertEqual((Path(folder) / name).read_text(encoding="utf-8"),
                                 (EXAMPLE / name).read_text(encoding="utf-8"))
        self.audit(ET.parse(EXAMPLE / "forest.svg").getroot())

    def audit(self, root):
        ticks = {t.text: float(t.get("x")) for t in root.findall(SVG + "text")
                 if t.text in {"0.5", "1", "2"}}
        left, right = ticks["0.5"], ticks["2"]
        self.assertLess(left, right)
        self.assertEqual(ticks["1"], (left + right) / 2)
        for end in ("x1", "x2"):
            self.assertEqual([float(g.get(end)) for g in root.findall(SVG + "line")],
                             [left, ticks["1"], right])

        def recover(px):
            return 2 ** ((float(px) - ticks["1"]) / (right - ticks["1"]))

        with (EXAMPLE / "counts.csv").open(encoding="utf-8") as f:
            counts = list(csv.reader(f))[1:]
        with (EXAMPLE / "intervals.csv").open(encoding="utf-8") as f:
            results = list(csv.DictReader(f))
        groups = root.findall(SVG + "g")
        self.assertEqual((len(counts), len(results), len(groups)), (5, 5, 5))
        desc = root.find(SVG + "desc").text
        for index, ((site, a, n, b, m), row, group) in enumerate(zip(counts, results, groups)):
            texts = group.findall(SVG + "text")
            labels = [t.text for t in texts]
            y = 136 + index * 46
            self.assertEqual([int(t.get("y")) for t in texts[:3]], [y + 6] * 3)
            self.assertEqual(labels[:3], [f"Site {site}", f"{a}/{n}", f"{b}/{m}"])
            prefix = f"Site {site}: {a}/{n} vs {b}/{m}."
            self.assertEqual(labels[0], row["label"])
            a, n, b, m = map(int, [a, n, b, m])
            if a == b == 0:
                self.assertEqual(row["status"], "not_estimable")
                self.assertFalse(any(row[k] for k in ("estimate", "lower", "upper")))
                self.assertEqual(labels[3:], ["Not estimable", row["reason"]])
                self.assertIn(f'{prefix} Not estimable. {row["reason"]}.', desc)
                self.assertFalse(group.findall(".//*[@class]"))
                continue
            self.assertEqual(row["status"], "estimated")
            rr = (a * m) / (b * n)
            se = math.sqrt((n - a) / (a * n) + (m - b) / (b * m))
            low, high = [math.exp(math.log(rr) + z * se) for z in (-1.95996398454, 1.95996398454)]
            for key, expected in zip(("estimate", "lower", "upper"), (rr, low, high)):
                self.assertAlmostEqual(float(row[key]), expected, places=10)
            self.assertEqual(labels[3], f"{rr:.2f} ({low:.2f} – {high:.2f})")
            self.assertIn(f"{prefix} {labels[3]}.", desc)
            self.assertEqual(int(texts[3].get("y")), y + 6)
            dot = group.find(SVG + "circle")
            segment = group.find(f"{SVG}line[@class='interval']")
            self.assertAlmostEqual(recover(dot.get("cx")), rr, places=6)
            self.assertEqual(float(dot.get("cy")), y)
            self.assertEqual(dot.get("cy"), segment.get("y1"))
            self.assertEqual(segment.get("y1"), segment.get("y2"))
            for side, attr, value in [("left", "x1", low), ("right", "x2", high)]:
                px = float(segment.get(attr))
                self.assertAlmostEqual(recover(px), min(max(value, 0.5), 2), places=6)
                arrow = group.find(f"{SVG}polygon[@class='arrow-{side}']")
                cap = group.find(f"{SVG}line[@class='cap-{side}']")
                if 0.5 <= value <= 2:
                    self.assertIsNone(arrow)
                    for field in ("x1", "x2"):
                        self.assertEqual(float(cap.get(field)), px)
                    self.assertEqual((int(cap.get("y1")) + int(cap.get("y2"))) / 2, y)
                else:
                    self.assertIsNone(cap)
                    tip, top, bottom = [tuple(map(float, pair.split(",")))
                                        for pair in arrow.get("points").split()]
                    self.assertEqual(tip, (px, y))
                    self.assertEqual(top[0], bottom[0])
                    self.assertEqual((top[1] + bottom[1]) / 2, y)
                    self.assertEqual(tip[0] < top[0], side == "left")

    def test_row_alignment_and_description(self):
        original = (EXAMPLE / "forest.svg").read_text(encoding="utf-8")
        for source, target in [('x2="492.0"', 'x2="600"'),
                               ("360.0,182 369.0,177 369.0,187", "360,136 369,131 369,141"),
                               ('="182"', '="136"'),
                               ("1.20 (0.85 – 1.70)", "0.59 (0.40 – 0.89)")]:
            with self.subTest(source=source):
                changed = original.replace(source, target, 1 if source != '="182"' else -1)
                self.assertNotEqual(original, changed)
                with self.assertRaises(AssertionError):
                    self.audit(ET.fromstring(changed))

    def test_detect_tampering(self):
        for selector, attr, value in [("circle", "cx", "480"),
                                      ("line[@class='interval']", "x2", "500"),
                                      ("polygon", "points", "360,182 351,177 351,187"),
                                      ("text", "text", "49/160")]:
            root = ET.parse(EXAMPLE / "forest.svg").getroot()
            if attr == "text":
                root.find(SVG + "g").findall(SVG + "text")[1].text = value
            else:
                root.find(".//" + SVG + selector).set(attr, value)
            with self.assertRaises(AssertionError):
                self.audit(root)

    def test_exact_upper_boundary_and_marker_overlap(self):
        draw = runpy.run_path(str(EXAMPLE / "plot.py"))["draw_interval"]
        result = "".join(draw(dict(estimate=0.75, lower=0.25, upper=2), 120))
        self.assertIn("arrow-left", result)
        self.assertIn("cap-right", result)
        self.assertNotIn("arrow-right", result)
        with self.assertRaisesRegex(ValueError, "obscure"):
            draw(dict(estimate=2, lower=1.3, upper=2.5), 120)


if __name__ == "__main__":
    unittest.main()
