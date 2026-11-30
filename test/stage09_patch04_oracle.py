"""Independent arbitrary-precision oracle for Stage09 Patch04; no Fortran imports."""
from pathlib import Path
import subprocess
import sys

M = 2**127 - 1
SEED = (17, 29, 43, 71, 101)


def save(value):
    return (value - 1) % M + 1


def simultaneous(index, old):
    w, b, s, m, r = old
    return (
        save(w * w + 3 * b + index),
        save(b * b + 5 * s + w),
        save(s * s + 7 * m + b),
        save(m * m + 11 * r + s),
        save(r * r + 13 * w + m),
    )


def sequential(index, old):
    w, b, s, m, r = old
    w = save(w * w + 3 * b + index)
    b = save(b * b + 5 * s + w)
    s = save(s * s + 7 * m + b)
    m = save(m * m + 11 * r + s)
    r = save(r * r + 13 * w + m)
    return w, b, s, m, r


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def parse_five(parts, start, label):
    try:
        values = tuple(int(value) for value in parts[start:start + 5])
    except (TypeError, ValueError):
        raise SystemExit(f"{label}: invalid integer fields")
    require(len(values) == 5, f"{label}: expected five fields")
    require(all(1 <= value <= M for value in values), f"{label}: field outside [1,M]")
    return values


def main():
    require(len(sys.argv) == 2, "usage: stage09_patch04_oracle.py NATIVE_EXE")
    evidence = Path("evidence")
    evidence.mkdir(parents=True, exist_ok=True)

    run = subprocess.run(
        [sys.argv[1]], text=True, capture_output=True, timeout=25
    )
    (evidence / "native.stdout").write_text(run.stdout, encoding="utf-8")
    (evidence / "native.stderr").write_text(run.stderr, encoding="utf-8")
    (evidence / "native-exit.txt").write_text(f"{run.returncode}\n", encoding="utf-8")
    require(run.returncode == 0, f"Native exit={run.returncode}")
    require(run.stderr == "", "Native stderr is not empty")

    lines = run.stdout.splitlines()
    table_lines = [line for line in lines if line.startswith("TABLE|")]
    raw_lines = [line for line in lines if line.startswith("RAW|")]
    repeat_lines = [line for line in lines if line.startswith("REPEAT|")]
    require(len(table_lines) == 46, f"table row count={len(table_lines)}")
    require(len(raw_lines) == 45, f"legacy row count={len(raw_lines)}")
    require(len(repeat_lines) == 1, f"repeat row count={len(repeat_lines)}")
    require(lines.count("SAVE_BOUNDARIES=4/4") == 1, "Native SAVE boundary marker")
    require(lines.count("INPUT_UNCHANGED=1") == 1, "input isolation marker")
    require(lines.count("STAGE09_PATCH04_NATIVE_PROBE_COMPLETE") == 1, "probe completion marker")

    actual_table = []
    for expected_index, line in enumerate(table_lines, start=1):
        parts = line.split("|")
        require(len(parts) == 7 and parts[0] == "TABLE", f"malformed TABLE line {expected_index}")
        require(int(parts[1]) == expected_index, f"TABLE index {expected_index}")
        actual_table.append(parse_five(parts, 2, f"TABLE {expected_index}"))

    actual_raw = []
    for expected_index, line in enumerate(raw_lines, start=2):
        parts = line.split("|")
        require(len(parts) == 7 and parts[0] == "RAW", f"malformed RAW line {expected_index}")
        require(int(parts[1]) == expected_index, f"RAW index {expected_index}")
        actual_raw.append(parse_five(parts, 2, f"RAW {expected_index}"))

    repeat_parts = repeat_lines[0].split("|")
    require(
        len(repeat_parts) == 13
        and repeat_parts[0] == "REPEAT"
        and repeat_parts[1] == "2"
        and repeat_parts[7] == "RAW",
        "malformed repeat record",
    )
    repeat_patched = parse_five(repeat_parts, 2, "repeat patched")
    repeat_raw = parse_five(repeat_parts, 8, "repeat raw")

    expected_table = [SEED]
    expected_raw = []
    old = SEED
    divergent_rows = 0
    divergent_fields = 0
    for index in range(2, 47):
        raw = sequential(index, old)
        patched = simultaneous(index, old)
        expected_raw.append(raw)
        expected_table.append(patched)
        differences = sum(a != b for a, b in zip(raw, patched))
        require(raw[0] == patched[0], f"legacy wheat unexpectedly differs at row {index}")
        require(differences == 4, f"legacy divergence count at row {index}: {differences}")
        divergent_rows += 1
        divergent_fields += differences
        old = patched

    require(actual_table == expected_table, "45-row simultaneous table differs from independent oracle")
    require(actual_raw == expected_raw, "legacy clone outputs differ from independent sequential oracle")
    require(repeat_patched == expected_table[1], "repeat patched row differs")
    require(repeat_raw == expected_raw[0], "repeat legacy clone differs")
    require((divergent_rows, divergent_fields) == (45, 180), "legacy divergence census")
    require(
        tuple(save(value) for value in (M, 2 * M, 3 * M, M + 1)) == (M, M, M, 1),
        "SAVE boundary oracle",
    )

    print(
        "STAGE09_PATCH04=45/45; TABLE=46/46; LEGACY_CLONE=45/45; "
        "PATCH_FIELDS=225/225; EXPECTED_RED=45/45; "
        "DIVERGENT_FIELDS=180/225; REPEAT=1/1; INPUT_ISOLATION=1/1; SAVE_BOUNDARIES=4/4"
    )
    print("STAGE09_PATCH04_NATIVE_GATE_PASS")


if __name__ == "__main__":
    main()
