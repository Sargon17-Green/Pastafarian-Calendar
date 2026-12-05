#!/usr/bin/env python3
"""Незалежна перевірка Stage 9 PATCH04 за виведеними Native-рядками."""

from __future__ import annotations

import sys
from pathlib import Path

MODULUS = (1 << 127) - 1
SEED = (17, 29, 43, 71, 101)
EXPECTED_LEGACY_ROW_2 = (378, 1434, 3780, 9932, 25047)


def save(value: int) -> int:
    return 1 + ((value - 1) % MODULUS)


def build_snapshot_rows() -> dict[int, tuple[int, ...]]:
    rows = {1: SEED}
    for index in range(2, 47):
        wheat, barley, salt, bitter, red = rows[index - 1]
        rows[index] = (
            save(wheat * wheat + 3 * barley + index),
            save(barley * barley + 5 * salt + wheat),
            save(salt * salt + 7 * bitter + barley),
            save(bitter * bitter + 11 * red + salt),
            save(red * red + 13 * wheat + bitter),
        )
    return rows


def build_legacy_rows() -> dict[int, tuple[int, ...]]:
    rows = {1: SEED}
    for index in range(2, 47):
        wheat, barley, salt, bitter, red = rows[index - 1]
        new_wheat = save(wheat * wheat + 3 * barley + index)
        new_barley = save(barley * barley + 5 * salt + new_wheat)
        new_salt = save(salt * salt + 7 * bitter + new_barley)
        new_bitter = save(bitter * bitter + 11 * red + new_salt)
        new_red = save(red * red + 13 * new_wheat + new_bitter)
        rows[index] = (new_wheat, new_barley, new_salt, new_bitter, new_red)
    return rows


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: stage09_patch04_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")
    actual_rows: dict[int, tuple[int, ...]] = {}
    legacy_row_2 = None

    for line in log.splitlines():
        if line.startswith("PATCH04_ROW|"):
            parts = line.split("|")
            if len(parts) != 7:
                raise SystemExit("malformed PATCH04_ROW line")
            index = int(parts[1])
            if index in actual_rows:
                raise SystemExit(f"duplicate PATCH04_ROW index: {index}")
            actual_rows[index] = tuple(int(value) for value in parts[2:])
        elif line.startswith("STAGE08_ROW2|"):
            parts = line.split("|")
            if len(parts) != 7 or legacy_row_2 is not None:
                raise SystemExit("malformed or duplicate STAGE08_ROW2 line")
            legacy_row_2 = tuple(int(value) for value in parts[2:])

    expected = build_snapshot_rows()
    legacy = build_legacy_rows()
    if set(actual_rows) != set(range(1, 47)):
        raise SystemExit("Native output must contain each patched row 1..46 exactly once")
    if actual_rows != expected:
        mismatches = [
            index for index in range(1, 47)
            if actual_rows.get(index) != expected[index]
        ]
        raise SystemExit(f"independent snapshot mismatch at rows: {mismatches}")
    if legacy_row_2 != EXPECTED_LEGACY_ROW_2 or legacy[2] != EXPECTED_LEGACY_ROW_2:
        raise SystemExit("Stage 8 legacy row 2 scar was not preserved")
    if expected[2] != (378, 1073, 2375, 6195, 10493):
        raise SystemExit("independent first snapshot transition is inconsistent")

    divergent_rows = sum(legacy[i] != expected[i] for i in range(1, 47))
    divergent_fields = sum(
        left != right
        for i in range(1, 47)
        for left, right in zip(legacy[i], expected[i])
    )
    row2_divergent_fields = sum(
        left != right for left, right in zip(legacy[2], expected[2])
    )
    if (divergent_rows, divergent_fields, row2_divergent_fields) != (45, 224, 4):
        raise SystemExit("Stage 8 expected-red scar changed unexpectedly")

    print("STAGE_09_INDEPENDENT_AUDIT|rows=46|fields=230|mismatches=0")
    print(
        "STAGE_09_STAGE08_SCAR_AUDIT|divergent_rows=45|"
        "divergent_fields=224|row2=4/5"
    )
    print("STAGE_09_DIFFERENTIAL_RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
