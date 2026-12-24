"""Check label,estimate,lower,upper CSV rows before drawing an interval plot.

Status defaults to "estimated". For status=not_estimable, leave all three
numeric fields empty and provide a reason column. Extra columns are allowed.
The axis defaults to linear. Raw ratios can include zero on a linear axis.
A logarithmic axis requires positive estimates, limits and a positive reference.
Optional --xlim bounds use the same scale as the supplied values.
"""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


NULL_BY_SCALE = {"difference": 0, "ratio": 1, "log-ratio": 0}
NUMERIC_FIELDS = ("estimate", "lower", "upper")


def finite_number(raw, field):
    try:
        value = Decimal(raw.strip())
    except InvalidOperation as exc:
        raise ValueError(f"{field} must be a finite number") from exc
    if not value.is_finite():
        raise ValueError(f"{field} must be a finite number")
    return value


def check_row(row, scale, axis, bounds=None, line=None):
    if None in row or None in row.values():
        raise ValueError("column count differs from the header")
    if not row["label"].strip():
        raise ValueError("label is empty")
    status = row.get("status", "").strip() or "estimated"
    if status == "not_estimable":
        if any(row[key].strip() for key in NUMERIC_FIELDS):
            raise ValueError("not_estimable requires empty estimate, lower and upper")
        if not row.get("reason", "").strip():
            raise ValueError("not_estimable requires a reason")
        return status
    if status != "estimated":
        raise ValueError(f"unknown status {status!r}")

    estimate, lower, upper = (finite_number(row[k], k) for k in NUMERIC_FIELDS)
    if lower > upper:
        raise ValueError("lower exceeds upper")
    smallest = min(estimate, lower, upper)
    if axis == "log" and smallest <= 0:
        raise ValueError("a log axis requires positive estimates and limits")
    if scale == "ratio" and smallest < 0:
        raise ValueError("a raw ratio and its plotted limits must be nonnegative")
    if bounds is not None:
        check_window(estimate, lower, upper, bounds, line)
    return status


def check_window(estimate, lower, upper, bounds, line):
    """Distinguish truncated ends from hidden estimates without changing the data."""
    left, right = bounds
    if upper < left or lower > right:
        raise ValueError("interval entirely outside --xlim, widen the axis")
    if (upper == left and lower < left) or (lower == right and upper > right):
        raise ValueError("interval only touches --xlim, widen the axis")
    if not left <= estimate <= right:
        raise ValueError("point estimate outside --xlim, widen the axis")
    if not lower <= estimate <= upper:
        print(f"REVIEW line {line}: estimate outside interval. Check the source and method.")
    if estimate in bounds:
        print(f"REVIEW line {line}: estimate on axis edge. Check marker visibility.")

    # Test ends independently. Equality at the other end must not flip an arrow.
    sides = []
    if lower < left:
        sides.append("left")
    if upper > right:
        sides.append("right")
    if sides:
        print(f"REVIEW line {line}: interval extends {' and '.join(sides)}. "
              "Widen the axis or mark each clipped end and show the full limits.")


def check_table(path, scale, displayed_null, axis, xlim=None):
    expected = NULL_BY_SCALE[scale]
    if finite_number(displayed_null, "--displayed-null") != expected:
        raise ValueError(f"{scale} requires a displayed null of {expected}")
    if axis == "log" and expected == 0:
        raise ValueError(f"a log axis cannot display the {scale} reference of zero")
    bounds = None
    if xlim is not None:
        left, right = (finite_number(v, "--xlim") for v in xlim)
        if left >= right:
            raise ValueError("--xlim requires increasing bounds")
        if axis == "log" and left <= 0:
            raise ValueError("a log axis requires positive --xlim bounds")
        if not left <= expected <= right:
            raise ValueError("--xlim excludes the reference line")
        bounds = left, right
    counts = {"estimated": 0, "not_estimable": 0}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames or []
        missing = set(("label", *NUMERIC_FIELDS)) - set(header)
        if missing:
            raise ValueError("missing required columns: " + ", ".join(sorted(missing)))
        if len(set(header)) != len(header):
            raise ValueError("duplicate column name in header")
        for row in reader:
            try:
                status = check_row(row, scale, axis, bounds, reader.line_num)
            except ValueError as exc:
                raise ValueError(f"line {reader.line_num}: {exc}") from exc
            counts[status] += 1
    if sum(counts.values()) == 0:
        raise ValueError("table contains no data rows")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--effect-scale", required=True, choices=NULL_BY_SCALE,
                        help="Scale of the supplied numbers, before axis formatting.")
    parser.add_argument("--displayed-null", required=True,
                        help="Numeric reference line used by the figure, on that scale.")
    parser.add_argument("--axis", choices=("linear", "log"), default="linear",
                        help="Axis transform applied to the supplied values (default: linear).")
    parser.add_argument("--xlim", nargs=2, metavar=("MIN", "MAX"),
                        help="Check a proposed axis window in the input units, before transformation.")
    args = parser.parse_args()
    try:
        counts = check_table(args.csv_file, args.effect_scale, args.displayed_null, args.axis,
                             args.xlim)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: {counts['estimated']} estimated, "
          f"{counts['not_estimable']} not estimable. "
          f"Scale {args.effect_scale}, {args.axis} axis, reference line {args.displayed_null}.")
    if args.xlim:
        print("Table check only. Resolve any REVIEW lines against the rendered figure.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
