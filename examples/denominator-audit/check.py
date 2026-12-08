"""Reproduce the denominator check using the two synthetic site summaries."""

import csv
from pathlib import Path


def read_counts(path):
    eligible = paired = events = 0
    sites = set()

    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            site = row["site"]
            if not site or site in sites:
                raise ValueError(f"Missing or repeated site label: {site!r}")
            sites.add(site)

            site_eligible = int(row["eligible"])
            site_paired = int(row["paired"])
            site_events = int(row["paired_events"])
            if not 0 <= site_events <= site_paired <= site_eligible:
                raise ValueError(f"Counts outside the nested populations at site {site}")
            eligible += site_eligible
            paired += site_paired
            events += site_events

    if paired == 0:
        raise ValueError("The paired set is empty")
    return eligible, paired, events


def main():
    eligible, paired, events = read_counts(Path(__file__).with_name("aggregate.csv"))
    print(f"Eligible: {eligible}; paired: {paired}; events in paired set: {events}")
    print(f"run-01: {events}/{eligible} = {events / eligible:.2%} (eligible denominator)")
    print(f"run-02: {events}/{paired} = {events / paired:.2%} (paired denominator)")
    print(f"Eligible participants outside the paired set: {eligible - paired}")


if __name__ == "__main__":
    main()
