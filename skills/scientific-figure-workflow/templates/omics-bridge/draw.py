"""Join standardized effects by ID and draw a two-cohort, row-aligned SVG."""

import argparse
import csv
import math
from pathlib import Path
import re
from xml.sax.saxutils import escape


HERE = Path(__file__).resolve().parent
PALETTES = {"tide": ("#006678", "#f9f8f4", "#b33322"),
            "dusk": ("#524494", "#f8f7f3", "#aa4b04")}
INK, MUTED, HAIR = "#142c41", "#41586b", "#c6d2d9"
LAYERS = ("#47619b", "#80609b", "#137668", "#986028")
MISSING = {"not_measured": "NM", "not_estimable": "NE"}


def records(folder, name, fields):
    with (folder / name).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, []) != fields.split():
            raise ValueError(f"{name} needs columns in this order: {fields}")
        for row in reader:
            if len(row) != len(fields.split()):
                raise ValueError(f"{name} line {reader.line_num}: wrong column count")
            if any(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", item) for item in row):
                raise ValueError(f"{name}: invalid XML character")
            yield [s.strip() for s in row]


def index(folder, name, group):
    result = {}
    labels = set()
    closed = set()
    previous = None
    for key, label, section in records(folder, name, "id label " + group):
        label, section = " ".join(label.split()), " ".join(section.split())
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", key) or not label or not section:
            raise ValueError(f"{name}: provide a simple ID, a label and a group")
        if key in result or label in labels:
            raise ValueError(f"{name}: duplicate ID or display label")
        if previous != section:
            closed.add(previous)
            if section in closed:
                raise ValueError(f"{name}: keep each group together")
        result[key] = (label, section)
        labels.add(label)
        previous = section
    if not result:
        raise ValueError(f"{name}: empty index")
    return result


def load(folder):
    features = index(folder, "features.csv", "layer")
    traits = index(folder, "traits.csv", "domain")
    tables = []
    for filename, fields in [("discovery.csv", "feature trait beta status"),
                             ("replication.csv", "feature trait beta lower upper status")]:
        data = {}
        for row, col, *numbers, status in records(folder, filename, fields):
            if row not in features or col not in traits:
                raise ValueError(f"{filename}: unknown feature or trait")
            if (row, col) in data:
                raise ValueError(f"{filename}: duplicate feature and trait pair")
            if status in MISSING and not any(numbers):
                value = MISSING[status]
            elif status == "estimated" and all(numbers):
                value = tuple(map(float, numbers))
                if not all(map(math.isfinite, value)):
                    raise ValueError(f"{filename}: non-finite effect")
                if len(value) == 3 and not value[1] <= value[0] <= value[2]:
                    raise ValueError("check the interval against the estimate and method")
            else:
                raise ValueError(f"{filename}: status and numeric fields disagree")
            data[row, col] = value
        tables.append(data)
    discovery, replication = tables
    targets = {col for _, col in replication}
    if len(targets) != 1:
        raise ValueError("replication.csv needs one target trait")
    if len(discovery) != len(features) * len(traits) or len(replication) != len(features):
        raise ValueError("missing row: encode missing results explicitly")
    return features, traits, discovery, replication, targets.pop()


def blend(value, limit, palette):
    low, neutral, high = PALETTES[palette]
    dest = high if value >= 0 else low
    w = abs(value) / limit
    rgb = [round(int(neutral[i:i+2], 16) * (1-w) + int(dest[i:i+2], 16) * w)
           for i in (1, 3, 5)]
    lum = sum(c * (((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 3294.6)
              for c, v in zip((.2126, .7152, .0722), rgb))
    # Use black on middle tones and retain the navy ink on pale cells.
    foreground = "#ffffff" if lum < .18 else ("#000000" if lum < .21 else "#0a1521")
    return "#" + bytes(rgb).hex(), foreground


def fmt(x):
    if x and abs(x) < .005:
        raise ValueError("a nonzero value would display as zero at two decimals")
    return f"{x or 0:.2f}".replace("-", "−")


def group_spans(index):
    spans = []
    for key, (_, group) in index.items():
        if not spans or spans[-1][0] != group:
            spans.append((group, []))
        spans[-1][1].append(key)
    return spans


def lines(label, pixels, size):
    # Approximate glyph widths. Verify the result in the target font.
    def extent(s):
        return size * sum(1.06 if ord(c) > 255 else .33 if c in " iIljt.,:-"
                          else .93 if c in "WMwm" else .74 if c.isupper()
                          else .59 for c in s)
    result, current = [], ""
    for word in label.split():
        if current and extent(current + " " + word) > pixels:
            result.append(current)
            current = ""
        if extent(word) > pixels:
            chunk = ""
            for char in word:
                if extent(chunk + char) > pixels:
                    result.append(chunk)
                    chunk = ""
                chunk += char
            word = chunk
        current = (current + " " + word).strip()
    return result + [current]


def render(args):
    features, traits, values, replication, target = load(args.input)
    maximum = max((abs(x) for table in (values, replication) for item in table.values()
                   if isinstance(item, tuple) for x in item), default=0)
    if maximum > 9:
        raise ValueError("outside the supported scale, check units and use another layout")
    limit = args.limit if args.limit is not None else max(.1, math.ceil(maximum * 10) / 10)
    if not .02 <= limit <= 9 or limit < maximum or round(limit, 2) != limit:
        raise ValueError("use a two-decimal limit from 0.02 to 9 covering all effects and intervals")
    if min(args.n) <= 0 or args.row_height < 30 or args.cell_width < 56:
        raise ValueError("positive sample sizes, row height >= 30 and cell width >= 56 required")
    parts = []

    def text(x, y, s, size=16, color=INK, bold=False, anchor="start"):
        weight = ' font-weight="bold"' if bold else ""
        parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}"'
                     f' text-anchor="{anchor}"{weight}>{escape(s)}</text>')

    def block(x, mid, labels, size=16, color=INK, bold=False, anchor="start"):
        for i, label in enumerate(labels):
            text(x, mid + .34*size + (i-(len(labels)-1)/2)*(size+5),
                 label, size, color, bold, anchor)

    def rect(x, y, w, h, color, extra=""):
        parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"'
                     f' fill="{color}"{extra}/>')

    def line(x, y, u, v, color=HAIR, stroke=1, extra=""):
        parts.append(f'<line x1="{x:g}" y1="{y:g}" x2="{u:g}" y2="{v:g}"'
                     f' stroke="{color}" stroke-width="{stroke:g}"{extra}/>')

    # Both layouts share one scale and one map of feature IDs to vertical positions.
    cw, rh = args.cell_width, args.row_height
    domains = group_spans(traits)
    layers = group_spans(features)
    matrix_w = len(traits)*cw + (len(domains)-1)*8
    if args.label_width < 125:
        raise ValueError("use --label-width of at least 125")
    label_w = max(args.label_width, 485 - matrix_w)
    matrix_x = 135 if args.layout == "bridge" else 135 + label_w
    names_x = 135 + matrix_w + 13 if args.layout == "bridge" else 135
    axis = 135 + matrix_w + label_w + 6
    width = axis + 432
    center = axis + 105
    number_x = axis + 232

    def pos(x):
        return round(center + 105 * x / limit, 4)

    cols, headers = {}, {}
    start = matrix_x
    for domain, keys in domains:
        for key in keys:
            cols[key] = start + cw/2
            headers[key] = lines(traits[key][0], cw-2, 15)
            start += cw
        start += 8
    title = lines("Replication · " + traits[target][0], 366, 21)
    heading = len(title) * 26 + 18
    top = heading + 81 + 20 * max(map(len, headers.values()))
    ys, boxes, names, bands = {}, {}, {}, []
    cursor = top
    for layer, keys in layers:
        beginning = cursor
        for key in keys:
            names[key] = lines(features[key][0], label_w-20, 16)
            h = max(rh, len(names[key])*21+10)
            ys[key], boxes[key] = cursor + h/2, h
            cursor += h
        bands.append((layer, beginning, cursor))
        cursor += 10
    bottom = cursor - 10
    height = bottom + 139
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                 f'viewBox="0 0 {width} {height}" font-family="Arial, Helvetica, sans-serif" '
                 'role="img" aria-labelledby="bridge-title" aria-describedby="bridge-desc">')
    n1, n2 = args.n
    target_name = escape(traits[target][0])
    parts.append(f'<title id="bridge-title">Cross-trait profiles and replication for {target_name}</title>')
    parts.append(f'<desc id="bridge-desc">Standardized coefficients for {len(features)} features '
                 f'and {len(traits)} traits in {n1:,} participants. Read each row across to the '
                 f'{target_name} estimate and 95% confidence interval in {n2:,} other participants. '
                 'The accompanying CSV tables provide values and missingness codes.</desc>')
    rect(0, 0, width, height, "#ffffff")
    for x, letter, label, n in [(22, "a", ["Discovery profiles"], n1),
                                 (axis-5, "b", title, n2)]:
        text(x, 34, letter, 26, INK, True)
        for i, s in enumerate(label):
            text(x+31, 34+26*i, s, 21, INK, True)
        text(x+31, heading+18, f"{n:,} participants", 16, MUTED)
    line(22, heading+31, axis-18, heading+31, INK, 1.6)
    line(axis-5, heading+31, width-22, heading+31, INK, 1.6)
    block(22, top-21, ["Layer"], 16, MUTED, True)
    block(names_x, top-21, ["Feature"], 16, MUTED, True)
    block(center, top-21, ["Standardized β"], 16, MUTED, True, "middle")
    block(number_x+24, top-21, ["β"], 16, MUTED, True, "middle")
    block(number_x+111, top-21, ["95% CI"], 16, MUTED, True, "middle")
    for domain, keys in domains:
        left, right = cols[keys[0]]-cw/2, cols[keys[-1]]+cw/2
        if len(lines(domain, right-left+5, 15)) > 1:
            raise ValueError("shorten the domain header or increase --cell-width")
        text((left+right)/2, heading+55, domain, 15, MUTED, True, "middle")
        line(left+1, heading+64, right-1, heading+64, "#748693", 1.6)
        for col in keys:
            block(cols[col], (heading+64+top)/2, headers[col], 15, INK, col == target, "middle")
    for i, (layer, start, end) in enumerate(bands):
        color = LAYERS[i % len(LAYERS)]
        section = lines(layer, 107, 15)
        if len(section)*20 > end-start:
            raise ValueError("shorten the layer label or increase --row-height")
        block(22, (start+end)/2, section, 15, color, True)
        rect(123, start+1, 4, end-start-2, color)
        if i:
            line(22, start-5, width-22, start-5, HAIR)
        rect(cols[target]-cw/2-1, start-1, cw+2, end-start+2, "none",
             ' stroke="#213e50" stroke-width="1.7"')
    for v in (-limit, 0, limit):
        line(pos(v), top, pos(v), bottom, "#70828f" if v == 0 else "#dae1e5", 1.2)
        text(pos(v), bottom+23, fmt(v) if v else "0", 15, MUTED, False, "middle")
    for row, y in ys.items():
        parts.append(f'<g id="row-{row}">')
        block(names_x, y, names[row])
        for col, x in cols.items():
            cell = values[row, col]
            if isinstance(cell, tuple):
                background, foreground = blend(cell[0], limit, args.palette)
                label = fmt(cell[0])
            else:
                background, foreground, label = "#e5ebee", MUTED, cell
            rect(x-cw/2+1, y-boxes[row]/2+1, cw-2, boxes[row]-2, background,
                 f' data-trait="{col}"')
            if isinstance(cell, tuple) and col != target and not args.numbers:
                # Direction remains visible when printed without color.
                if cell[0] == 0:
                    text(x, y+5, "0", 14, foreground, False, "middle")
                else:
                    foreground = "#0a1521" if foreground == "#000000" else foreground
                    line(x-4, y, x+4, y, foreground, 1.5)
                    if cell[0] > 0:
                        line(x, y-4, x, y+4, foreground, 1.5)
            else:
                text(x, y+5, label, 15, foreground, col == target, "middle")
        result = replication[row, target]
        if isinstance(result, tuple):
            beta, low, high = result
            x1, x2, xp = pos(low), pos(high), pos(beta)
            line(x1, y, x2, y, INK, 2, ' class="interval"')
            for x in (x1, x2):
                line(x, y-4.5, x, y+4.5, INK, 1.65)
            parts.append(f'<circle cx="{xp:.4f}" cy="{y:g}" r="5.5" fill="{INK}" '
                         'stroke="white" stroke-width="1.2"/>')
            text(number_x+41, y+5, fmt(beta), 16, INK, True, "end")
            text(number_x+111, y+5, f"({fmt(low)}, {fmt(high)})", 16, MUTED, False, "middle")
        else:
            text(number_x+86, y+5, "Not measured" if result == "NM" else "Not estimable",
                 15, MUTED, False, "middle")
        parts.append("</g>")
    line(22, bottom+39, width-22, bottom+39)
    text(22, bottom+70, "Discovery β", 16, INK, True)
    for i in range(27):
        rect(135+9*i, bottom+56, 10, 14, blend(limit*(i-13)/13, limit, args.palette)[0])
    for i, v in enumerate((-limit, 0, limit)):
        text(135+121.5*i, bottom+90, fmt(v) if v else "0", 15, MUTED, False, "middle")
    text(418, bottom+70, "Outline = replication trait", 15, INK, True)
    text(418, bottom+93, "NM = not measured   ·   NE = not estimable", 15, MUTED)
    if not args.numbers:
        text(635, bottom+70, "+ / −  = direction only", 15)
    text(22, bottom+122, "β = outcome SD per 1 SD higher feature. Pointwise 95% intervals. No significance filter.", 15, MUTED)
    if args.synthetic:
        text(width-22, bottom+122, "SYNTHETIC DATA", 15, MUTED, True, "end")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="directory with four CSV tables")
    parser.add_argument("--n", nargs=2, type=int, metavar=("DISCOVERY", "REPLICATION"),
                        help="participants per fitted model in each independent cohort")
    parser.add_argument("--out", type=Path, default=Path("omics-bridge.svg"))
    parser.add_argument("--layout", choices=("bridge", "labels-first"), default="bridge")
    parser.add_argument("--palette", choices=PALETTES, default="tide")
    parser.add_argument("--row-height", type=int, default=36)
    parser.add_argument("--cell-width", type=int, default=68)
    parser.add_argument("--label-width", type=int, default=148, help="feature name column width")
    parser.add_argument("--numbers", action="store_true", help="print all discovery estimates")
    parser.add_argument("--limit", type=float, help="shared symmetric absolute bound")
    parser.add_argument("--synthetic", action="store_true", help="mark an additional synthetic input")
    args = parser.parse_args()
    if args.input is None:
        if args.n:
            parser.error("sample sizes for the bundled demo are fixed")
        args.input, args.n, args.synthetic = HERE / "demo", (4800, 1200), True
    elif args.n is None:
        parser.error("provide --n for both cohorts")
    elif args.input.resolve() == (HERE / "demo").resolve():
        parser.error("omit --input for the bundled synthetic data")
    if args.out.suffix.lower() != ".svg" or args.out.is_symlink():
        parser.error("choose an unlinked .svg output")
    try:
        content = render(args)
        with args.out.open("x", encoding="utf-8", newline="\n") as f:
            f.write(content)
    except FileExistsError:
        parser.error("output exists, choose a new SVG name")
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
