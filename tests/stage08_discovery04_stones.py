#!/usr/bin/env python3
"""DISCOVERY04 Native gate: sequential in-place stones on the exact tracked WAT DUT."""
import hashlib
import json
import os
import pathlib
import re
import resource
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE_REL = "src/calendar_production.wat"
SOURCE = ROOT / SOURCE_REL
FIXTURE = ROOT / "artifacts/stage08-discovery04-stones-expected-20261207.json"
PARENT_COMMIT = "2471be3a6c1475c8e8293eb93add7efc22c1d91c"
PARENT_BLOB = "a3b0f1be457613f13336400279a4b701e8fbc101"
SOURCE_COMMIT = "02597bba38227af08275680a56f8e360f619109c"
SOURCE_PARENT_COMMIT = "cad0333d97b3f10eaa0b00586c0ae022efa97b45"
SOURCE_BLOB = "80661f1bebb2a13032ce7ae12397c10a805a48f9"
FIXTURE_BLOB = "b8f7327cfe5f7cd064e66d38a9bb6780250f2c4d"
M = (1 << 127) - 1
MASK = (1 << 30) - 1
SEED = [17, 29, 43, 71, 101]
GUARDS = [
    (8128, 324508639),
    (8188, 610839776),
    (22912, 826366246),
    (22972, 104438169),
    (24512, 1515870810),
    (24572, 19088743),
]


def blob(data):
    return hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(value):
    return 1 + ((value - 1) % M)


def independent_oracles():
    normative = [SEED[:]]
    legacy = [SEED[:]]
    for i in range(2, 47):
        p = normative[-1]
        normative.append([
            save(p[0] * p[0] + 3 * p[1] + i),
            save(p[1] * p[1] + 5 * p[2] + p[0]),
            save(p[2] * p[2] + 7 * p[3] + p[1]),
            save(p[3] * p[3] + 11 * p[4] + p[2]),
            save(p[4] * p[4] + 13 * p[0] + p[3]),
        ])
        row = legacy[-1][:]
        row[0] = save(row[0] * row[0] + 3 * row[1] + i)
        row[1] = save(row[1] * row[1] + 5 * row[2] + row[0])
        row[2] = save(row[2] * row[2] + 7 * row[3] + row[1])
        row[3] = save(row[3] * row[3] + 11 * row[4] + row[2])
        row[4] = save(row[4] * row[4] + 13 * row[0] + row[3])
        legacy.append(row)
    return normative, legacy


def limbs(value):
    out = []
    while value:
        out.append(value & MASK)
        value >>= 30
    return out


def sum_expr(expressions):
    layer = list(expressions)
    if not layer:
        return "(i32.const 0)"
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            if i + 1 < len(layer):
                nxt.append(f"(i32.add {layer[i]} {layer[i + 1]})")
            else:
                nxt.append(layer[i])
        layer = nxt
    return layer[0]


def cell_eq_call(row, slot, value):
    words = limbs(value)
    assert len(words) <= 5
    words += [0] * (5 - len(words))
    args = " ".join(f"(i32.const {x})" for x in words)
    return (
        f"(call $qa_cell_eq (call $stone (i32.const {row}) (i32.const {slot})) "
        f"(i32.const {len(limbs(value))}) {args})"
    )


def run(args, out, label, expected=None):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024 ** 3, 1024 ** 3))
    try:
        p = subprocess.run(args, capture_output=True, timeout=30, preexec_fn=cap)
        rc, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as exc:
        rc, stdout, stderr = 124, exc.stdout or b"", exc.stderr or b""
    (out / (label + ".stdout")).write_bytes(stdout)
    (out / (label + ".stderr")).write_bytes(stderr)
    actual = None
    if expected is not None:
        match = re.fullmatch(
            rb"\[(?:I32|i32|WasmTypes\.Value\.i32)\((-?\d+)\)\]",
            stdout.strip(),
        )
        actual = int(match.group(1)) if match else None
    passed = rc == 0 and (expected is None or (actual == expected and not stderr))
    row = {
        "label": label,
        "command": [str(x) for x in args],
        "rc": rc,
        "expected": expected,
        "actual": actual,
        "passed": passed,
    }
    with (out / "cases.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)
    if not passed:
        raise SystemExit("DISCOVERY04_NATIVE_FAILED: " + label)
    return actual


def extract(text, start_marker, end_marker):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[start:end]


def validate_source_delta(source_text, parent_text):
    mutate_start = source_text.index("  (func $mutateStonesWrong")
    build_start = source_text.index("  (func $build_stones", mutate_start)
    hidden_start = source_text.index("  (func $build_hidden", build_start)
    parent_build = extract(parent_text, "  (func $build_stones", "  (func $build_hidden")
    restored = source_text[:mutate_start] + parent_build + source_text[hidden_start:]
    assert restored == parent_text, "Stage08 reverse delta is not byte-exact"

    mutate = source_text[mutate_start:build_start]
    build = source_text[build_start:hidden_start]
    operations = [
        "(call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 1)))",
        "(call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 2)) (i32.const 3))",
        "(call $r_add_small (call $stone (local.get $i) (i32.const 1)) (global.get $TMP2) (local.get $i))",
        "(call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 2)))",
        "(call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 3)) (i32.const 5))",
        "(call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 1)))",
        "(call $copy_r (call $stone (local.get $i) (i32.const 2)) (global.get $TMP2))",
        "(call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 3)))",
        "(call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 4)) (i32.const 7))",
        "(call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 2)))",
        "(call $copy_r (call $stone (local.get $i) (i32.const 3)) (global.get $TMP2))",
        "(call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 4)))",
        "(call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 5)) (i32.const 11))",
        "(call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 3)))",
        "(call $copy_r (call $stone (local.get $i) (i32.const 4)) (global.get $TMP2))",
        "(call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 5)))",
        "(call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 1)) (i32.const 13))",
        "(call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 4)))",
        "(call $copy_r (call $stone (local.get $i) (i32.const 5)) (global.get $TMP2))",
    ]
    positions = [mutate.index(op) for op in operations]
    assert positions == sorted(positions), "Sequential mutation order changed"

    copies = [
        f"(call $copy_r (call $stone (local.get $i) (i32.const {k}))"
        for k in range(1, 6)
    ]
    copy_positions = [build.index(x) for x in copies]
    mutate_position = build.index("(call $mutateStonesWrong (local.get $i))")
    assert copy_positions == sorted(copy_positions) and max(copy_positions) < mutate_position
    assert build.count("(call $mutateStonesWrong (local.get $i))") == 1

    sauce = extract(source_text, "  (func $sauce_wide", "  (func $w_copy")
    assert "(call $init_m) (call $build_stones) (call $work_counts_wide" in sauce
    assert source_text.count("(call $build_stones)") == 1
    assert source_text.count("(func $mutateStonesWrong ") == 1
    return True


def make_probe(source_text, normative, legacy):
    helper = r"""
  (func $qa_cell_eq
    (param $p i32) (param $n i32)
    (param $v0 i32) (param $v1 i32) (param $v2 i32)
    (param $v3 i32) (param $v4 i32)
    (result i32)
    (local $ok i32)
    (local.set $ok (i32.eq (call $len (local.get $p)) (local.get $n)))
    (if (i32.gt_u (local.get $n) (i32.const 0))
      (then
        (local.set $ok
          (i32.and
            (local.get $ok)
            (i32.eq (call $limb (local.get $p) (i32.const 0)) (local.get $v0))
          )
        )
      )
    )
    (if (i32.gt_u (local.get $n) (i32.const 1))
      (then
        (local.set $ok
          (i32.and
            (local.get $ok)
            (i32.eq (call $limb (local.get $p) (i32.const 1)) (local.get $v1))
          )
        )
      )
    )
    (if (i32.gt_u (local.get $n) (i32.const 2))
      (then
        (local.set $ok
          (i32.and
            (local.get $ok)
            (i32.eq (call $limb (local.get $p) (i32.const 2)) (local.get $v2))
          )
        )
      )
    )
    (if (i32.gt_u (local.get $n) (i32.const 3))
      (then
        (local.set $ok
          (i32.and
            (local.get $ok)
            (i32.eq (call $limb (local.get $p) (i32.const 3)) (local.get $v3))
          )
        )
      )
    )
    (if (i32.gt_u (local.get $n) (i32.const 4))
      (then
        (local.set $ok
          (i32.and
            (local.get $ok)
            (i32.eq (call $limb (local.get $p) (i32.const 4)) (local.get $v4))
          )
        )
      )
    )
    (local.get $ok))

  (func $qa_build_stones
    (call $init_m)
    (call $build_stones))
"""
    exports = []
    all_legacy = []
    all_normative = []
    for row in range(1, 47):
        for slot in range(1, 6):
            all_legacy.append(cell_eq_call(row, slot, legacy[row - 1][slot - 1]))
            all_normative.append(cell_eq_call(row, slot, normative[row - 1][slot - 1]))
    exports.append(
        '  (func (export "qa_legacy_exact_count") (result i32)\n'
        '    (call $qa_build_stones)\n    ' + sum_expr(all_legacy) + ')'
    )
    exports.append(
        '  (func (export "qa_normative_exact_count") (result i32)\n'
        '    (call $qa_build_stones)\n    ' + sum_expr(all_normative) + ')'
    )
    exports.append(
        '  (func (export "qa_seed_exact_count") (result i32)\n'
        '    (call $qa_build_stones)\n    ' +
        sum_expr([cell_eq_call(1, slot, SEED[slot - 1]) for slot in range(1, 6)]) + ')'
    )
    for row in range(1, 47):
        row_checks = [
            cell_eq_call(row, slot, normative[row - 1][slot - 1])
            for slot in range(1, 6)
        ]
        exports.append(
            f'  (func (export "qa_normative_matches_{row:02d}") (result i32)\n'
            '    (call $qa_build_stones)\n    ' + sum_expr(row_checks) + ')'
        )
    modulus = (
        '(call $qa_cell_eq (global.get $M) (i32.const 5) '
        '(i32.const 1073741823) (i32.const 1073741823) '
        '(i32.const 1073741823) (i32.const 1073741823) (i32.const 127))'
    )
    exports.append(
        '  (func (export "qa_modulus_exact") (result i32)\n'
        '    (call $init_m) ' + modulus + ')'
    )
    guard_stores = "\n".join(
        f"    (i32.store (i32.const {address}) (i32.const {value}))"
        for address, value in GUARDS
    )
    guard_checks = [
        f"(i32.eq (i32.load (i32.const {address})) (i32.const {value}))"
        for address, value in GUARDS
    ]
    exports.append(
        '  (func (export "qa_guard_count") (result i32)\n'
        + guard_stores + '\n'
        '    (call $qa_build_stones)\n    ' + sum_expr(guard_checks) + ')'
    )
    extra = "\n" + helper + "\n" + "\n".join(exports) + "\n"
    trimmed = source_text.rstrip()
    assert trimmed.endswith(")")
    overlay = trimmed[:-1] + extra + ")" + source_text[len(trimmed):]
    assert overlay.replace(extra + ")", ")", 1) == source_text
    return overlay, extra


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    raw = SOURCE.read_bytes()
    parent = subprocess.check_output(
        ["git", "show", PARENT_COMMIT + ":" + SOURCE_REL], cwd=ROOT
    )
    source_text = raw.decode("utf-8")
    parent_text = parent.decode("utf-8")
    assert blob(raw) == SOURCE_BLOB
    assert blob(parent) == PARENT_BLOB
    assert blob(FIXTURE.read_bytes()) == FIXTURE_BLOB
    assert subprocess.check_output(["git", "rev-parse", SOURCE_COMMIT + "^"], cwd=ROOT).decode().strip() == SOURCE_PARENT_COMMIT
    assert subprocess.check_output(["git", "rev-parse", SOURCE_COMMIT + ":" + SOURCE_REL], cwd=ROOT).decode().strip() == SOURCE_BLOB
    assert subprocess.check_output(["git", "rev-parse", "HEAD:" + SOURCE_REL], cwd=ROOT).decode().strip() == SOURCE_BLOB
    assert subprocess.run(
        ["git", "merge-base", "--is-ancestor", SOURCE_COMMIT, "HEAD"], cwd=ROOT
    ).returncode == 0
    expected_head = os.environ.get("GITHUB_SHA")
    if expected_head:
        assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip() == expected_head
    validate_source_delta(source_text, parent_text)

    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert fixture["project"] == "PC-BRANCH-WAT-SPANISH"
    assert fixture["classification"] == "INDEPENDENT_HOST_EXPECTATIONS_NOT_NATIVE"
    assert fixture["parent"] == PARENT_COMMIT and fixture["source_blob"] == PARENT_BLOB
    normative, legacy = independent_oracles()
    assert len(fixture["rows"]) == 46
    divergent_cells = divergent_rows = 0
    for index, (norm_row, legacy_row) in enumerate(zip(normative, legacy), 1):
        row = fixture["rows"][index - 1]
        assert row["i"] == index
        assert list(map(int, row["normative"])) == norm_row
        assert list(map(int, row["legacy"])) == legacy_row
        differences = sum(a != b for a, b in zip(norm_row, legacy_row))
        assert row["different"] == differences
        divergent_cells += differences
        divergent_rows += int(differences > 0)
    normative_matches = 230 - divergent_cells
    assert fixture["expected"] == {
        "rows": 46, "cells": 230, "divergent_rows": 45,
        "divergent_cells": 224, "coincident_cells": 6,
    }
    assert (divergent_rows, divergent_cells, normative_matches) == (45, 224, 6)

    overlay, extra = make_probe(source_text, normative, legacy)
    (out / "source.wat").write_bytes(raw)
    (out / "parent.wat").write_bytes(parent)
    (out / "expected.json").write_bytes(FIXTURE.read_bytes())
    (out / "probe.wat").write_text(overlay, encoding="utf-8")
    production_wasm = out / "production.wasm"
    probe_wasm = out / "probe.wasm"
    run(["wat2wasm", str(SOURCE), "-o", str(production_wasm)], out, "production-compile")
    run(["wasm-validate", str(production_wasm)], out, "production-validate")
    run(["wat2wasm", str(out / "probe.wat"), "-o", str(probe_wasm)], out, "probe-compile")
    run(["wasm-validate", str(probe_wasm)], out, "probe-validate")

    observed = {}
    for name, want in (
        ("qa_modulus_exact", 1),
        ("qa_legacy_exact_count", 230),
        ("qa_normative_exact_count", 6),
        ("qa_seed_exact_count", 5),
        ("qa_guard_count", 6),
    ):
        observed[name] = run(["wasmkit", "run", str(probe_wasm), name], out, name, want)

    row_matches = {}
    for row in range(1, 47):
        name = f"qa_normative_matches_{row:02d}"
        want = sum(
            normative[row - 1][slot - 1] == legacy[row - 1][slot - 1]
            for slot in range(1, 6)
        )
        row_matches[str(row)] = run(["wasmkit", "run", str(probe_wasm), name], out, name, want)
    assert sum(row_matches.values()) == 6
    assert row_matches["1"] == 5 and row_matches["2"] == 1
    assert all(row_matches[str(i)] == 0 for i in range(3, 47))
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert SOURCE.read_bytes() == raw

    case_rows = [json.loads(line) for line in (out / "cases.jsonl").read_text().splitlines()]
    assert len(case_rows) == 55 and all(row["passed"] and row["rc"] == 0 for row in case_rows)
    summary = {
        "project": "PC-BRANCH-WAT-SPANISH",
        "classification": "DISCOVERY04_NATIVE_EXPECTED_RED",
        "stage08_accepted": True,
        "head": os.environ.get("GITHUB_SHA", subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()),
        "parent_commit": PARENT_COMMIT,
        "source_commit": SOURCE_COMMIT,
        "source_blob": blob(raw),
        "parent_blob": blob(parent),
        "source_sha256": sha(raw),
        "parent_sha256": sha(parent),
        "fixture_blob": blob(FIXTURE.read_bytes()),
        "fixture_sha256": sha(FIXTURE.read_bytes()),
        "rows": 46,
        "cells": 230,
        "legacy_exact_cells": observed["qa_legacy_exact_count"],
        "normative_exact_cells": observed["qa_normative_exact_count"],
        "divergent_cells": divergent_cells,
        "divergent_rows": divergent_rows,
        "normative_matches_by_row": row_matches,
        "row1_seed_exact": observed["qa_seed_exact_count"],
        "modulus_exact": observed["qa_modulus_exact"],
        "guards_intact": observed["qa_guard_count"],
        "production_path_verified": True,
        "reverse_diff_exact": True,
        "overlay_removal_exact": True,
        "tracked_dut_compiled_and_validated": True,
        "native_command_count": len(case_rows),
        "all_native_exit0": True,
        "all_stderr_empty": True,
        "limits_per_command": {"timeout_seconds": 30, "address_space_bytes": 1073741824},
        "scope_note": "This is DISCOVERY04 expected-RED evidence; no PATCH04 or Stage09 implementation is included.",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("DISCOVERY04_NATIVE_EXPECTED_RED_GATE_PASS", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("usage: stage08_discovery04_stones.py OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
