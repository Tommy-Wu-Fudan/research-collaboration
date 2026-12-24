"""Rebuild the synthetic survey response example using the standard library."""

import argparse
import csv
import math
from pathlib import Path
from statistics import NormalDist
from xml.sax.saxutils import escape


HERE = Path(__file__).resolve().parent
MIN_RR, MAX_RR = 0.5, 2.0
LEFT, RIGHT = 360, 624
Z = NormalDist().inv_cdf(0.975)
FIELDS = ("label", "estimate", "lower", "upper", "status", "reason")


def read_sites(path):
    """Use independent groups, one fixed window and no continuity correction."""
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        if next(reader, []) != ["site", "email_responses", "email_total",
                                "letter_responses", "letter_total"]:
            raise ValueError("expected the five columns in counts.csv order")
        for site, email, email_total, letter, letter_total in reader:
            site = site.strip()
            if not site or site in seen:
                raise ValueError("expected distinct, nonempty sites")
            seen.add(site)
            a, n, b, m = map(int, (email, email_total, letter, letter_total))
            if not (0 <= a <= n and 0 <= b <= m and n > 0 and m > 0):
                raise ValueError("check the responses and totals for each group")
            row = dict(label=f"Site {site}", email=f"{a}/{n}", letter=f"{b}/{m}",
                       estimate="", lower="", upper="", status="not_estimable", reason="")
            if a == b == 0:
                row["reason"] = "No responses in either group"
            elif min(a, b, n - a, m - b) == 0:
                raise ValueError("other zero cells need a separate method review")
            else:
                ratio = (a / n) / (b / m)
                spread = Z * math.sqrt(1 / a - 1 / n + 1 / b - 1 / m)
                if not MIN_RR <= ratio <= MAX_RR:
                    raise ValueError("expand the axis to include every point estimate")
                row.update(estimate=ratio, lower=ratio * math.exp(-spread),
                           upper=ratio * math.exp(spread), status="estimated")
            rows.append(row)
    if not rows:
        raise ValueError("no sites")
    return rows


def x(value):
    return LEFT + (RIGHT - LEFT) * math.log(value / MIN_RR) / math.log(MAX_RR / MIN_RR)


def draw_interval(row, y):
    """Only the visible segment stops at the axis. The table retains both limits."""
    low, high = row["lower"], row["upper"]
    start, end = x(max(low, MIN_RR)), x(min(high, MAX_RR))
    point = x(row["estimate"])
    # Leave room for a 9-unit arrow and a 6-unit marker with a white stroke.
    if (low < MIN_RR and point - LEFT < 16) or (high > MAX_RR and RIGHT - point < 16):
        raise ValueError("the point would obscure an arrow, widen the axis")
    parts = [f'<line class="interval" x1="{start:.4f}" x2="{end:.4f}" y1="{y}" y2="{y}" '
             'stroke="#12766c" stroke-width="2.4"/>']
    for side, edge, beyond, offset in [("left", start, low < MIN_RR, 9),
                                      ("right", end, high > MAX_RR, -9)]:
        if beyond:
            parts.append(f'<polygon class="arrow-{side}" fill="#12766c" '
                         f'points="{edge},{y} {edge+offset},{y-5} {edge+offset},{y+5}"/>')
        else:
            parts.append(f'<line class="cap-{side}" x1="{edge:.4f}" x2="{edge:.4f}" '
                         f'y1="{y-5}" y2="{y+5}" stroke="#12766c" stroke-width="2"/>')
    parts.append(f'<circle class="estimate" cx="{point:.4f}" cy="{y}" '
                 'r="6" fill="#075951" stroke="white" stroke-width="1.2"/>')
    return parts


def plot(rows):
    bottom = 110 + 46 * len(rows)
    summary = ["Synthetic 30-day survey responses. Email versus letter invitations.",
               "Risk ratios with 95% confidence intervals. Arrows indicate limits beyond the axis."]
    parts = []

    def text(px, py, value, size=17, anchor="start", weight="normal", color="#183349"):
        parts.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" font-size="{size}" '
                     f'font-weight="{weight}" fill="{color}">{escape(value)}</text>')

    parts.append(f'<rect width="900" height="{bottom+86}" fill="#fff"/>')
    text(28, 38, "Survey response at 30 days", 27, weight="bold")
    text(28, 65, "Email versus letter invitations by site", 17, color="#465f70")
    text(870, 38, "SYNTHETIC EXAMPLE", 14, "end", "bold", "#09675f")
    parts.append('<rect x="20" y="79" width="860" height="34" fill="#ecf3f5"/>')
    text(30, 102, "Site", 16, weight="bold")
    for pos, label in [(152, "Email n/N"), (272, "Letter n/N"), (492, "Risk ratio")]:
        text(pos, 102, label, 16, "middle", "bold")
    text(664, 102, "Risk ratio (95% CI)", 16, weight="bold")

    for value in (MIN_RR, 1, MAX_RR):
        px = x(value)
        color = "#63798a" if value == 1 else "#cad8dd"
        parts.append(f'<line class="guide" x1="{px}" x2="{px}" y1="113" '
                     f'y2="{bottom+5}" stroke="{color}" stroke-width="1.2"/>')
        text(px, bottom+26, f"{value:g}", 16, "middle")

    for i, row in enumerate(rows):
        y = 136 + 46 * i
        parts.append(f'<g id="site-{i+1}">')
        text(30, y+6, row["label"], weight="bold")
        text(152, y+6, row["email"], anchor="middle")
        text(272, y+6, row["letter"], anchor="middle")
        if row["status"] == "estimated":
            parts.extend(draw_interval(row, y))
            result = f'{row["estimate"]:.2f} ({row["lower"]:.2f} – {row["upper"]:.2f})'
            text(664, y+6, result)
        else:
            result = "Not estimable. " + row["reason"]
            text(664, y-2, "Not estimable", 16, weight="bold")
            text(664, y+16, row["reason"], 14, color="#465f70")
        summary.append(f'{row["label"]}: {row["email"]} vs {row["letter"]}. {result}.')
        parts.append(f'<line x1="20" x2="880" y1="{y+23}" y2="{y+23}" stroke="#dfE7ea"/>')
        parts.append("</g>")
    text(28, bottom+53, "n/N = responses / invitations. The risk ratio uses the letter group as reference.",
         15, color="#405a6b")
    text(28, bottom+74, "Arrows show where a 95% interval continues beyond the log axis. Full limits appear at right.",
         15, color="#405a6b")
    header = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{bottom+86}" '
              f'viewBox="0 0 900 {bottom+86}" font-family="Arial, Helvetica, sans-serif" '
              'role="img" aria-labelledby="forest-title" aria-describedby="forest-desc">',
              '<title id="forest-title">Survey response at 30 days</title>',
              f'<desc id="forest-desc">{escape(" ".join(summary))}</desc>']
    return "\n".join(header + parts + ["</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "counts.csv")
    parser.add_argument("--out-dir", type=Path, default=HERE)
    args = parser.parse_args()
    csv_path, svg_path = (args.out_dir / f for f in ("intervals.csv", "forest.svg"))
    for output in (csv_path, svg_path):
        if output.is_symlink() or (output.exists() and output.stat().st_nlink > 1):
            parser.error("use unlinked output files in a separate directory")
        if args.input.resolve() == output.resolve():
            parser.error("keep the source separate from the outputs")
    rows = read_sites(args.input)
    svg = plot(rows)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for row in rows:
            writer.writerow(f"{v:.12g}" if isinstance(v, float) else v
                            for v in (row[key] for key in FIELDS))
    with svg_path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(svg)


if __name__ == "__main__":
    main()
