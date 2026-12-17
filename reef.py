"""Summarize coral coverage samples by reef."""

import argparse
import csv
import json
import math
from collections import defaultdict


def summarize_csv(path):
    """Return sample counts and mean coverage for each reef.

    CSV columns: reef, cover_pct. Coverage must be finite and within 0–100.
    A leading UTF-8 byte order mark is accepted.
    """
    samples = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if not {"reef", "cover_pct"}.issubset(reader.fieldnames or []):
            raise ValueError("Required columns: reef, cover_pct")
        for row in reader:
            reef = (row.get("reef") or "").strip()
            if not reef:
                raise ValueError("Reef name cannot be blank")
            coverage = float(row.get("cover_pct") or "")
            if not math.isfinite(coverage) or not 0 <= coverage <= 100:
                raise ValueError("Coverage must be finite and within 0–100")
            samples[reef].append(coverage)
    return {
        reef: {
            "samples": len(values),
            "mean_cover_pct": round(math.fsum(values) / len(values), 2),
        }
        for reef, values in sorted(samples.items())
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", help="CSV with reef and cover_pct columns")
    args = parser.parse_args()
    print(json.dumps(summarize_csv(args.csv_path), indent=2))
