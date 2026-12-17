"""Compare a reviewed static SVG's linked title and description with its export."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


SVG = "{http://www.w3.org/2000/svg}"
LINKS = (("title", "aria-labelledby"), ("desc", "aria-describedby"))


def inspect_svg(path):
    """Read the coverage example's narrow SVG profile without rendering it."""
    try:
        root = ET.parse(path).getroot()
    except OSError:
        return {}, ["cannot read file"]
    except (ET.ParseError, ValueError, LookupError):
        return {}, ["invalid XML or unsupported encoding"]

    if root.tag != SVG + "svg":
        return {}, ["expected a namespaced SVG root"]

    errors = []
    if root.get("role", "").strip(" \t\r\n\f") != "img":
        errors.append('expected role="img"')
    if root.get("aria-hidden", "false").strip(" \t\r\n\f").lower() != "false":
        errors.append("remove aria-hidden or set it to false on the root")

    ids = Counter(node.get("id") for node in root.iter() if "id" in node.attrib)
    values = {}
    for tag, attribute in LINKS:
        # A nonbreaking space is part of the ID, unlike a normal space.
        refs = re.findall(r"\S+", root.get(attribute, ""), flags=re.ASCII)
        if len(refs) != 1:
            errors.append(f"{attribute} must contain one ID")
        elif ids[refs[0]] != 1:
            errors.append(f"{attribute} target is missing or duplicated")

        nodes = root.findall(SVG + tag)
        if len(nodes) != 1:
            errors.append(f"expected one direct <{tag}> child")
            continue
        node = nodes[0]
        if len(refs) == 1 and ids[refs[0]] == 1 and refs[0] != node.get("id"):
            errors.append(f"{attribute} must point to the root <{tag}>")
        if len(node):
            errors.append(f"expected plain text inside <{tag}>")
            continue
        text = " ".join((node.text or "").split())
        if not text:
            errors.append(f"empty <{tag}>")
        else:
            values[tag] = text
    return values, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("approved", type=Path, help="reviewed standalone SVG")
    parser.add_argument("exported", type=Path, help="final standalone SVG")
    args = parser.parse_args()

    try:
        if args.approved.samefile(args.exported):
            print("Use separate files for the approved and exported copies.", file=sys.stderr)
            return 1
    except OSError:
        # The reader below identifies which file could not be opened.
        pass

    baseline, problems = inspect_svg(args.approved)
    if problems:
        print("Approved SVG: " + "; ".join(problems), file=sys.stderr)
        return 1
    actual, problems = inspect_svg(args.exported)
    for tag, value in actual.items():
        if value != baseline[tag]:
            problems.append(f"<{tag}> text changed")
    if problems:
        print("Exported SVG: " + "; ".join(problems), file=sys.stderr)
        return 1
    print("Linked SVG title and description match. Check data, marks and delivery separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
