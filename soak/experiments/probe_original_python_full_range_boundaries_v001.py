#!/usr/bin/env python3
"""Future boundary-only adapter for the frozen, unchanged Python original.

This file is not executed during readiness work. It never calls calendar_date_ids
or F(c,t), and it does not create five-field date transcripts or run a soak.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SOURCE_COMMIT = "0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4"
SOURCE_PATH = "tests/normative_reference.py"
SOURCE_SHA256 = "75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378"
C = -15055671
FIRST_YEAR, LAST_YEAR = 0, 9999


def make_row(calendar, year):
    oi, ci = year.open_gate_index, year.close_gate_index
    if ci - oi < 6:
        raise ValueError("E_PY_V001_MIN_GATE_GAPS")
    calendar.gates.ensure_index(oi)
    calendar.gates.ensure_index(ci)
    gates = [str(calendar.gates.gates[i]) for i in range(oi, ci + 1)]
    od, cd = year.open_gate_day, year.close_gate_day
    if int(gates[0]) != od or int(gates[-1]) != cd:
        raise ValueError("E_PY_V001_GATE_ENDPOINT")
    length = cd - od
    if not 252 <= length <= 5778:
        raise ValueError("E_PY_V001_YEAR_LENGTH")
    if any(not 42 <= int(b) - int(a) <= 963 for a, b in zip(gates, gates[1:])):
        raise ValueError("E_PY_V001_GATE_GAP")
    return {
        "record_type": "year", "calculation_day": str(C), "year": str(year.number),
        "open_gate_index": str(oi), "close_gate_index": str(ci),
        "open_gate_day": str(od), "close_gate_day": str(cd),
        "first_target_day": str(od + 1), "last_target_day": str(cd),
        "length_days": str(length), "gate_days": gates,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("E_PY_V001_NO_OVERWRITE")
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("E_PY_V001_SOURCE_SHA256")

    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("_pinned_python_ref41_v001", args.source)
    if spec is None or spec.loader is None:
        raise RuntimeError("E_PY_V001_IMPORT_SPEC")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if getattr(module, "YEAR_MAX_DAYS", None) != 5778:
        raise ValueError("E_PY_V001_NORMATIVE_MAX_NOT_5778")
    if getattr(module, "FOUNDATION_DAY", None) != C:
        raise ValueError("E_PY_V001_FOUNDATION_DAY")

    calendar = module.NormativeCalendar()
    center = calendar.year5000(C)
    if center.number != 5000:
        raise ValueError("E_PY_V001_CENTER_YEAR")
    years = [None] * (LAST_YEAR + 1)
    years[5000] = center
    current = center
    for number in range(5001, LAST_YEAR + 1):
        current = calendar.next_year(C, current)
        if current.number != number:
            raise ValueError("E_PY_V001_FORWARD_SEQUENCE")
        years[number] = current
    current = center
    for number in range(4999, FIRST_YEAR - 1, -1):
        current = calendar.previous_year(C, current)
        if current.number != number:
            raise ValueError("E_PY_V001_BACKWARD_SEQUENCE")
        years[number] = current

    header = {
        "record_type": "header",
        "schema": "PASTAFARI_FULL_RANGE_BOUNDARY_STREAM_V001/1",
        "source_id": "PYTHON_REF41",
        "source_commit": SOURCE_COMMIT,
        "source_path": SOURCE_PATH,
        "source_sha256": SOURCE_SHA256,
        "source_blob_sha1": None,
        "calculation_day": str(C),
        "first_year": FIRST_YEAR,
        "last_year": LAST_YEAR,
        "year_count": LAST_YEAR - FIRST_YEAR + 1,
    }
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(header, sort_keys=True, separators=(",", ":")) + "\n")
        for number, year in enumerate(years):
            if year is None:
                raise ValueError(f"E_PY_V001_MISSING_YEAR_{number}")
            out.write(json.dumps(make_row(calendar, year), sort_keys=True, separators=(",", ":")) + "\n")
        out.flush()
    print("PYTHON_ORIGINAL_FULL_RANGE_BOUNDARIES_WRITTEN_NOT_DATE_CONVERSIONS", flush=True)


if __name__ == "__main__":
    main()
