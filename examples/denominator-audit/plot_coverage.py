"""Plot paired measurement coverage from a site-level CSV using the standard library."""

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from check import read_site_counts


def describe_coverage(label, eligible, paired):
    subject = "Overall coverage" if label == "All sites" else f"Coverage for {label}"
    if not eligible:
        return f"{subject} is undefined because no participants were eligible (0 of 0)."
    return f"{subject} was {paired / eligible:.2%} ({paired} of {eligible})."


def coverage_svg(sites):
    if not sites:
        raise ValueError("At least one site is required")
    rows = [(f"Site {name}", eligible, paired) for name, (eligible, paired, _) in sites.items()]
    rows.append(("All sites", sum(row[1] for row in rows), sum(row[2] for row in rows)))
    description = "Synthetic data. Each percentage gives the share of eligible participants with both measurements. "
    description += " ".join(describe_coverage(*row) for row in rows)

    plot_left, plot_width = 128, 288
    first_row, row_step = 136, 39
    height = first_row + (len(rows) - 1) * row_step + 27
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{height}" '
        f'viewBox="0 0 680 {height}" role="img" aria-labelledby="coverage-title" '
        'aria-describedby="coverage-description" '
        'font-family="Arial, Helvetica, sans-serif" fill="#193340">',
        '<title id="coverage-title">Paired measurement coverage</title>',
        f'<desc id="coverage-description">{escape(description)}</desc>',
        f'<rect width="680" height="{height}" fill="#ffffff"/>',
        '<text x="24" y="36" font-size="25" font-weight="bold">Paired measurement coverage</text>',
        '<text x="24" y="62" font-size="15">Synthetic example. Eligible participants with both measurements, by site and overall.</text>',
        '<g font-size="14" font-weight="bold">',
        '<text x="24" y="102">Group</text>',
        '<text x="549" y="102" text-anchor="end">Paired / eligible</text>',
        '<text x="655" y="102" text-anchor="end">Coverage</text></g>',
    ]
    for percent in (0, 50, 100):
        x = plot_left + plot_width * percent / 100
        svg.append(f'<text x="{x:g}" y="102" text-anchor="middle" font-size="13">{percent}%</text>')
    svg.append('<path d="M24 112 H656" stroke="#a3b4ba"/>')

    for index, (label, eligible, paired) in enumerate(rows):
        y = first_row + index * row_step
        svg.append(f'<g id="row-{index + 1}" font-size="16">')
        if index == len(rows) - 1:
            svg.append(f'<path d="M24 {y - 20} H656" stroke="#a3b4ba"/>')
        svg.append(f'<text x="24" y="{y + 5}">{escape(label)}</text>')
        percentage = "N/A"
        if eligible:
            fraction = paired / eligible
            percentage = f"{fraction:.2%}"
            svg.append(f'<rect class="track" x="{plot_left}" y="{y - 5}" '
                       f'width="{plot_width}" height="10" fill="#e5edee"/>')
            svg.append(f'<rect class="observed" x="{plot_left}" y="{y - 5}" '
                       f'width="{fraction * plot_width:.6f}" height="10" fill="#087568"/>')
        svg.append(f'<text x="549" y="{y + 5}" text-anchor="end">{paired} / {eligible}</text>')
        svg.append(f'<text x="655" y="{y + 5}" text-anchor="end" font-weight="bold">{percentage}</text></g>')
    return "\n".join([*svg, "</svg>", ""])


def main():
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=directory / "aggregate.csv")
    parser.add_argument("--output", type=Path, default=directory / "coverage.svg")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Choose a separate output file to preserve the input CSV")
    figure = coverage_svg(read_site_counts(args.input))
    args.output.write_bytes(figure.encode("utf-8"))


if __name__ == "__main__":
    main()
