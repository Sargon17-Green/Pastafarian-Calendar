#!/usr/bin/env python3
"""Independent Stage21 snapshot/pending audit using the accepted Stage20 oracle."""
from pathlib import Path
import sys
from stage20_discovery10_audit import expected_records

def parse_rows(lines, tag, key_size, value_size):
    rows = {}
    for line in lines:
        fields = line.split("|")
        if fields[0] != tag:
            continue
        if len(fields) != 1 + key_size + value_size:
            raise ValueError(f"Malformed {tag}: {line}")
        values = tuple(map(int, fields[1:]))
        key = values[:key_size]
        if key in rows:
            raise ValueError(f"Duplicate {tag}: {key}")
        rows[key] = values[key_size:]
    return rows

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: stage21_patch10_audit.py NATIVE_LOG")
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=0", "STAGE_21_PATCH10_GREEN=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError(f"Missing/duplicate {marker}")

    expected_inputs, stage20_rows = expected_records()
    inputs = parse_rows(lines, "STAGE_21_INPUT", 1, 4)
    observed = parse_rows(lines, "STAGE_21_BOWL", 2, 6)
    expected = {
        key: (bowl, old, pour, snapshot, snapshot, stage20_working)
        for key, (bowl, old, pour, stage20_working, snapshot) in stage20_rows.items()
    }
    if inputs != expected_inputs:
        raise ValueError("Stage19 handoff mismatch")
    if observed != expected:
        raise ValueError("Patch10 snapshot/pending values or preserved Stage20 scar mismatch")

    patched = sum(row[3] == row[4] for row in observed.values())
    controls = sum(stage20_rows[(case, 1)][-2] == stage20_rows[(case, 1)][-1]
                   for case in range(1, 7))
    required_red = sum(stage20_rows[(case, pos)][-2] != stage20_rows[(case, pos)][-1]
                       for case in range(1, 7) for pos in (2, 3, 6))
    additional_red = sum(stage20_rows[(case, pos)][-2] != stage20_rows[(case, pos)][-1]
                         for case in range(1, 7) for pos in (4, 5))
    if (len(inputs), len(observed), patched, controls, required_red, additional_red) != (
        6, 36, 36, 6, 18, 12
    ):
        raise ValueError("Unexpected Stage21 coverage")

    print("STAGE_21_DIFFERENTIAL_RESULT=PASS")
    print(f"STAGE_21_COVERAGE|patched={patched}/36|stage20_controls={controls}/6|"
          f"required_red_preserved={required_red}/18|additional_red_preserved={additional_red}/12")

if __name__ == "__main__":
    main()
