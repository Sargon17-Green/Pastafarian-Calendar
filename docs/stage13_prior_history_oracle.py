#!/usr/bin/env python3
"""Independent Stage13 production/seeded-legacy verification for PriorHistoryRead."""
import csv
import sys
from pathlib import Path
import stage12_prior_history_oracle as stage12

PRODUCTION_HEADER = ["c", "t", "i", "back", "actual"]
LEGACY_HEADER = ["c", "t", "i", "back", "actual"]
CLASS_HEADER = ["c", "t", "i", "back", "normative", "production", "legacy", "classification"]

def read_rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream, delimiter=chr(9)))

def generate(path):
    stage12.generate(Path(path))

def verify(expected_path, production_path, legacy_path, classification_path):
    expected = read_rows(expected_path)
    rows = list(stage12.vectors())
    if expected != [stage12.HEADER] + rows:
        raise ValueError("expected corpus differs from independent Python regeneration")
    production = read_rows(production_path)
    legacy = read_rows(legacy_path)
    if not production or production[0] != PRODUCTION_HEADER or len(production) != len(rows) + 1:
        raise ValueError("production TSV header/count")
    if not legacy or legacy[0] != LEGACY_HEADER or len(legacy) != len(rows) + 1:
        raise ValueError("legacy TSV header/count")

    seen = set()
    production_green = 0
    legacy_red = 0
    legacy_match = 0
    classification = [CLASS_HEADER]
    for expected_row, production_row, legacy_row in zip(rows, production[1:], legacy[1:]):
        key = tuple(expected_row[:4])
        if key in seen:
            raise ValueError("duplicate ordered key")
        seen.add(key)
        if len(production_row) != 5 or production_row[:4] != expected_row[:4]:
            raise ValueError("production row order/key mismatch")
        if len(legacy_row) != 5 or legacy_row[:4] != expected_row[:4]:
            raise ValueError("legacy row order/key mismatch")

        normative = expected_row[5]
        seeded = expected_row[6]
        actual_production = production_row[4]
        actual_legacy = legacy_row[4]
        if actual_production != normative:
            raise ValueError(f"production mismatch at {key}")
        if actual_legacy != seeded:
            raise ValueError(f"legacy mismatch at {key}")

        is_boundary = int(expected_row[2]) == int(expected_row[3])
        is_seeded_red = normative != seeded
        if is_boundary != is_seeded_red:
            raise ValueError("seeded classification is not limited to p=0")
        production_green += actual_production == normative
        legacy_red += actual_legacy != normative
        legacy_match += actual_legacy == normative
        classification.append(expected_row[:4] + [normative, actual_production, actual_legacy,
                                                    "SEEDED_RED" if is_seeded_red else "MATCH"])

    pairs = {tuple(row[:2]) for row in rows}
    if (len(rows), len(seen), len(pairs)) != (19872, 19872, 144):
        raise ValueError("corpus shape/uniqueness mismatch")
    if (production_green, legacy_red, legacy_match) != (19872, 432, 19440):
        raise ValueError("production/legacy counts mismatch")

    with open(classification_path, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter=chr(9), lineterminator=chr(10))
        writer.writerows(classification)
    return "144 pairs; 19872 production GREEN; 432 SEEDED_RED; 19440 legacy MATCH; 0 unexpected"

def main(argv):
    if len(argv) == 3 and argv[1] == "generate":
        generate(argv[2])
    elif len(argv) == 6 and argv[1] == "verify":
        print(verify(argv[2], argv[3], argv[4], argv[5]))
    else:
        raise SystemExit(2)

if __name__ == "__main__":
    main(sys.argv)
