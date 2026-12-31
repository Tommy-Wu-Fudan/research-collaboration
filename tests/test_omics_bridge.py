"""Data identity and final SVG checks for the omics template."""

import csv
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

TEMPLATE = Path(__file__).resolve().parents[1] / "skills/scientific-figure-workflow/templates/omics-bridge"
SVG = "{http://www.w3.org/2000/svg}"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class OmicsBridge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "input tables"
        shutil.copytree(TEMPLATE / "demo", self.data)
        self.args = ["--input", self.data, "--n", "4800", "1200", "--synthetic"]

    def plot(self, *args, error=None):
        path = self.root / f"copy {len(list(self.root.glob('*.svg')))}.svg"
        original = path.read_bytes() if path.exists() else None
        run = subprocess.run([sys.executable, "-B", TEMPLATE / "draw.py", *args, "--out", path],
                             cwd=self.root, capture_output=True, text=True)
        if error:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(error, run.stderr)
            self.assertEqual(path.read_bytes() if path.exists() else None, original)
        else:
            self.assertEqual(run.returncode, 0, run.stderr)
            return path.read_text(encoding="utf-8")

    def test_installed_style_demo_and_reversed_tables(self):
        expected = (TEMPLATE / "preview.svg").read_text(encoding="utf-8")
        self.assertEqual(self.plot(), expected)
        for name in ("discovery.csv", "replication.csv"):
            path = self.data / name
            write(path, list(reversed(read(path))))
        self.assertEqual(self.plot(*self.args), expected)

    def test_key_failures(self):
        for filename in ("discovery.csv", "replication.csv"):
            path = self.data / filename
            rows = read(path)
            for changed, reason in [(rows[:-1], "missing row"),
                                    (rows + rows[:1], "duplicate"),
                                    ([dict(rows[0], feature="alien")] + rows[1:], "unknown"),
                                    ([dict(rows[0], beta="nan")] + rows[1:], "non-finite"),
                                    ([dict(rows[0], status="not_measured")] + rows[1:], "disagree")]:
                with self.subTest(filename=filename, reason=reason):
                    write(path, changed)
                    self.plot(*self.args, error=reason)
            write(path, rows)
        self.plot(*self.args, "--limit", ".2", error="covering all")
        self.plot("--input", self.data, error="provide --n")
        self.plot("--n", "100", "10", error="fixed")

    def test_mixed_traits_and_invalid_intervals(self):
        path = self.data / "replication.csv"
        rows = read(path)
        write(path, [dict(rows[0], trait="alt")] + rows[1:])
        self.plot(*self.args, error="one target")
        write(path, [dict(rows[0], lower="2.5")] + rows[1:])
        self.plot(*self.args, error="interval")
        write(path, [dict(rows[0], beta="0.0004", upper="0.1")] + rows[1:])
        self.plot(*self.args, error="display as zero")

    def test_other_dimensions_long_labels_and_missingness(self):
        for name, field, keys in [("traits", "id", ("tg", "hdl", "fat", "alt")),
                                   ("features", "id", ("p1", "p2", "l3"))]:
            path = self.data / (name + ".csv")
            indexed = {r[field]: r for r in read(path)}
            write(path, [indexed[k] for k in keys])
        path = self.data / "features.csv"
        features = read(path)
        features[0]["label"] = "Long marker name & another descriptor"
        write(path, features)
        for name in ("discovery", "replication"):
            path = self.data / (name + ".csv")
            rows = [r for r in read(path) if r["feature"] in ("p1", "p2", "l3")
                    and r["trait"] in ("tg", "hdl", "fat", "alt")]
            if name == "replication":
                rows[0].update(status="not_estimable", beta="", lower="", upper="")
            write(path, rows)
        xml = self.plot("--input", self.data, "--n", "750", "360",
                        "--palette", "dusk", "--numbers", "--layout", "labels-first")
        root = ET.fromstring(xml)
        self.assertEqual(len(root.findall(SVG + "g")), 3)
        self.assertEqual(len(root.findall(".//*[@data-trait]")), 12)
        self.assertEqual(len(root.findall(".//" + SVG + "circle")), 2)
        self.assertIn("Not estimable", xml)
        self.assertIn("750 participants", xml)
        self.assertIn("360 participants", xml)
        self.assertIn("descriptor", xml)
        self.assertIn("&amp;", xml)
        self.assertNotIn("SYNTHETIC DATA", xml)

    def audit(self, root):
        ticks = {node.text: float(node.get("x")) for node in root.findall(SVG + "text")
                 if node.text in ("−0.40", "0.40", "0") and float(node.get("x")) > 600}
        zero, right = ticks["0"], ticks["0.40"]
        self.assertAlmostEqual(zero - ticks["−0.40"], right - zero)
        self.assertGreater(right, zero)

        def beta(x):
            return (float(x) - zero) * 0.4 / (right - zero)

        groups = root.findall(SVG + "g")
        self.assertEqual(len(groups), 14)
        effects = {(r["feature"], r["trait"]): r for r in read(self.data / "discovery.csv")}
        estimates = {r["feature"]: r for r in read(self.data / "replication.csv")}
        keys = [r["id"] for r in read(self.data / "traits.csv")]
        last_y = 0
        for feature, group in zip(read(self.data / "features.csv"), groups):
            fid = feature["id"]
            self.assertEqual(group.get("id"), "row-" + fid)
            labels = group.findall(SVG + "text")
            self.assertEqual(labels[0].text, feature["label"])
            y = float(labels[0].get("y")) - 16 * .34
            self.assertGreater(y, last_y)
            last_y = y
            cells = group.findall(SVG + "rect")
            self.assertEqual([r.get("data-trait") for r in cells], keys)
            for rect, trait in zip(cells, keys):
                self.assertEqual(float(rect.get("y")) + float(rect.get("height")) / 2, y)
                d = effects[fid, trait]
                cx = float(rect.get("x")) + float(rect.get("width")) / 2
                txt = [node.text for node in labels if float(node.get("x")) == cx]
                if d["status"] != "estimated":
                    self.assertEqual(txt, [{"not_measured": "NM", "not_estimable": "NE"}[d["status"]]])
                    self.assertEqual(rect.get("fill"), "#e5ebee")
                    continue
                value = float(d["beta"])
                extreme = (0, 102, 120) if value < 0 else (179, 51, 34)
                rgb = bytes.fromhex(rect.get("fill")[1:])
                for actual, near, far in zip(rgb, (249, 248, 244), extreme):
                    self.assertLessEqual(abs(actual - (near + (far-near)*abs(value)/.4)), .501)
                if trait == "fat":
                    self.assertEqual(txt, [d["beta"].replace("-", "−")])
                elif not value:
                    self.assertEqual(txt, ["0"])
                else:
                    signs = [s for s in group.findall(SVG + "line")
                             if abs(float(s.get("x1")) - cx) <= 4]
                    self.assertEqual(len(signs), 2 if value > 0 else 1)
            r = estimates[fid]
            dot = group.find(SVG + "circle")
            ci = group.find(f"{SVG}line[@class='interval']")
            if r["status"] != "estimated":
                self.assertIsNone(dot)
                self.assertIsNone(ci)
                self.assertEqual(labels[-1].text, "Not measured")
                continue
            for field, coord in (("beta", dot.get("cx")), ("lower", ci.get("x1")), ("upper", ci.get("x2"))):
                self.assertTrue(math.isclose(beta(coord), float(r[field]), abs_tol=.00001))
            for cy in (dot.get("cy"), ci.get("y1"), ci.get("y2")):
                self.assertAlmostEqual(float(cy), y)
            self.assertEqual(labels[-2].text, r["beta"].replace("-", "−"))
            self.assertEqual(labels[-1].text, f'({r["lower"]}, {r["upper"]})'.replace("-", "−"))

    def test_ambiguous_labels_and_invalid_text(self):
        path = self.data / "features.csv"
        rows = read(path)
        rows[1]["label"] = "Cytokine  A"
        write(path, rows)
        self.plot(*self.args, error="duplicate")
        rows[1]["label"] = "Bad\x08label"
        write(path, rows)
        self.plot(*self.args, error="invalid XML")

    def test_no_overwrite_or_nonfinite_axis(self):
        path = self.root / "copy 1.svg"
        path.write_bytes(b"preserve this file")
        self.plot(*self.args, error="output exists")
        self.assertEqual(path.read_bytes(), b"preserve this file")
        path = self.data / "discovery.csv"
        rows = read(path)
        rows[0]["beta"] = "1e308"
        write(path, rows)
        self.plot(*self.args, error="outside the supported scale")

    def test_svg_from_effects_and_labels(self):
        xml = self.plot()
        self.audit(ET.fromstring(xml))
        for attr, value, tag in [("fill", "#ffffff", "rect"), ("cx", "700", "circle"),
                                 ("cy", "125", "circle"), ("x2", "825", "line[@class='interval']")]:
            root = ET.fromstring(xml)
            root.find(SVG + "g").find(SVG + tag).set(attr, value)
            with self.assertRaises(AssertionError):
                self.audit(root)


if __name__ == "__main__":
    unittest.main()
