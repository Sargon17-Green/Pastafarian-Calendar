#!/usr/bin/env python3
"""Stage09/PATCH04 Native gate: snapshot old, execute legacy on clone, overwrite from snapshot."""
import hashlib
import json
import os
import pathlib
import re
import resource
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE_REL = "src/calendar_production.wat"
SOURCE = ROOT / SOURCE_REL
FIXTURE = ROOT / "artifacts/stage08-discovery04-stones-expected-20261207.json"
PARENT_COMMIT = "f0afafbccd1d66d9058c5b9774e30a8d14a5c74c"
STAGE08_SOURCE_COMMIT = "02597bba38227af08275680a56f8e360f619109c"
STAGE08_SOURCE_BLOB = "80661f1bebb2a13032ce7ae12397c10a805a48f9"
STAGE08_SOURCE_SHA256 = "79104158860e5f06d9625ff261987732ca33a7048d534aa13f96686a302fa972"
FIXTURE_BLOB = "b8f7327cfe5f7cd064e66d38a9bb6780250f2c4d"
M = (1 << 127) - 1
MASK = (1 << 30) - 1
SEED = [17, 29, 43, 71, 101]
SNAPSHOT = [5056, 5120, 5184, 5248, 5312]
GUARDS = [
    (8128, 324508639),
    (8188, 610839776),
    (22912, 826366246),
    (22972, 104438169),
    (24512, 1515870810),
    (24572, 19088743),
    (4992, 12648430),
    (5376, 195936478),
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
    count = len(words)
    words += [0] * (5 - count)
    args = " ".join(f"(i32.const {x})" for x in words)
    return (
        f"(call $qa_cell_eq (call $stone (i32.const {row}) (i32.const {slot})) "
        f"(i32.const {count}) {args})"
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
        raise SystemExit("PATCH04_NATIVE_FAILED: " + label)
    return actual


def extract(text, start_marker, end_marker):
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    return text[start:end]


def load_parent():
    local = os.environ.get("STAGE09_LOCAL_PARENT_WAT")
    if local:
        return pathlib.Path(local).read_bytes()
    return subprocess.check_output(
        ["git", "show", PARENT_COMMIT + ":" + SOURCE_REL], cwd=ROOT
    )


def validate_source_delta(source_text, parent_text):
    # The legacy function is retained byte-for-byte.
    parent_legacy = extract(parent_text, "  (func $mutateStonesWrong", "  (func $build_stones")
    source_legacy = extract(source_text, "  (func $mutateStonesWrong", "  (func $patch_stones")
    assert source_legacy == parent_legacy, "mutateStonesWrong changed"

    # Reversing only the five snapshot globals, the new wrapper and the one callsite
    # must reconstruct the exact Stage08 source.
    snapshot_block = """  ;; PATCH04: cinco celdas aisladas para preservar old antes de ejecutar el legado.
  (global $STONE_SNAPSHOT_W i32 (i32.const 5056))
  (global $STONE_SNAPSHOT_B i32 (i32.const 5120))
  (global $STONE_SNAPSHOT_S i32 (i32.const 5184))
  (global $STONE_SNAPSHOT_M i32 (i32.const 5248))
  (global $STONE_SNAPSHOT_R i32 (i32.const 5312))

"""
    assert source_text.count(snapshot_block) == 1
    restored = source_text.replace(snapshot_block, "", 1)
    patch_start = restored.index("  (func $patch_stones")
    build_start = restored.index("  (func $build_stones", patch_start)
    restored = restored[:patch_start] + restored[build_start:]
    assert restored.count("(call $patch_stones (local.get $i))") == 1
    restored = restored.replace(
        "(call $patch_stones (local.get $i))",
        "(call $mutateStonesWrong (local.get $i))",
        1,
    )
    assert restored == parent_text, "PATCH04 reverse delta is not byte-exact"

    patch = extract(source_text, "  (func $patch_stones", "  (func $build_stones")
    snapshots = [
        "(call $copy_r (global.get $STONE_SNAPSHOT_W) (call $stone (local.get $i) (i32.const 1)))",
        "(call $copy_r (global.get $STONE_SNAPSHOT_B) (call $stone (local.get $i) (i32.const 2)))",
        "(call $copy_r (global.get $STONE_SNAPSHOT_S) (call $stone (local.get $i) (i32.const 3)))",
        "(call $copy_r (global.get $STONE_SNAPSHOT_M) (call $stone (local.get $i) (i32.const 4)))",
        "(call $copy_r (global.get $STONE_SNAPSHOT_R) (call $stone (local.get $i) (i32.const 5)))",
    ]
    positions = [patch.index(x) for x in snapshots]
    legacy_call = patch.index("(call $mutateStonesWrong (local.get $i))")
    assert positions == sorted(positions) and max(positions) < legacy_call
    assert patch.count("(call $mutateStonesWrong (local.get $i))") == 1
    post_legacy = patch[legacy_call + len("(call $mutateStonesWrong (local.get $i))"):]
    assert post_legacy.count("(call $copy_r (call $stone (local.get $i)") == 4
    assert "(call $r_add_small (call $stone (local.get $i) (i32.const 1))" in post_legacy
    assert all(post_legacy.count("(global.get $STONE_SNAPSHOT_" + x + ")") >= 1
               for x in ("W", "B", "S", "M", "R"))
    # Only the five destination pointers may refer to the mutated row.
    for slot in range(1, 6):
        post_legacy = post_legacy.replace(
            f"(call $stone (local.get $i) (i32.const {slot}))", "", 1
        )
    assert "(call $stone (local.get $i)" not in post_legacy

    build = extract(source_text, "  (func $build_stones", "  (func $build_hidden")
    assert build.count("(call $patch_stones (local.get $i))") == 1
    assert "(call $mutateStonesWrong (local.get $i))" not in build
    row_copies = [
        f"(call $copy_r (call $stone (local.get $i) (i32.const {k}))"
        for k in range(1, 6)
    ]
    row_copy_positions = [build.index(item) for item in row_copies]
    patch_position = build.index("(call $patch_stones (local.get $i))")
    assert row_copy_positions == sorted(row_copy_positions)
    assert max(row_copy_positions) < patch_position, "legacy must receive a complete cloned row"
    sauce = extract(source_text, "  (func $sauce_wide", "  (func $w_copy")
    assert "(call $init_m) (call $build_stones) (call $work_counts_wide" in sauce
    assert source_text.count("(func $mutateStonesWrong ") == 1
    assert [5056, 5120, 5184, 5248, 5312] == SNAPSHOT
    assert all(x % 64 == 0 for x in SNAPSHOT)
    assert SNAPSHOT[0] > 4608 + 64 and SNAPSHOT[-1] + 64 < 8192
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
      (then (local.set $ok (i32.and (local.get $ok)
        (i32.eq (call $limb (local.get $p) (i32.const 0)) (local.get $v0))))))
    (if (i32.gt_u (local.get $n) (i32.const 1))
      (then (local.set $ok (i32.and (local.get $ok)
        (i32.eq (call $limb (local.get $p) (i32.const 1)) (local.get $v1))))))
    (if (i32.gt_u (local.get $n) (i32.const 2))
      (then (local.set $ok (i32.and (local.get $ok)
        (i32.eq (call $limb (local.get $p) (i32.const 2)) (local.get $v2))))))
    (if (i32.gt_u (local.get $n) (i32.const 3))
      (then (local.set $ok (i32.and (local.get $ok)
        (i32.eq (call $limb (local.get $p) (i32.const 3)) (local.get $v3))))))
    (if (i32.gt_u (local.get $n) (i32.const 4))
      (then (local.set $ok (i32.and (local.get $ok)
        (i32.eq (call $limb (local.get $p) (i32.const 4)) (local.get $v4))))))
    (local.get $ok))

  (func $qa_cell_same (param $a i32) (param $b i32) (result i32)
    (local $n i32) (local $j i32)
    (if (i32.ne (call $len (local.get $a)) (call $len (local.get $b)))
      (then (return (i32.const 0))))
    (local.set $n (call $len (local.get $a)))
    (local.set $j (i32.const 0))
    (block $same_done (loop $same_loop
      (br_if $same_done (i32.ge_u (local.get $j) (local.get $n)))
      (if (i32.ne (call $limb (local.get $a) (local.get $j))
                  (call $limb (local.get $b) (local.get $j)))
        (then (return (i32.const 0))))
      (local.set $j (i32.add (local.get $j) (i32.const 1)))
      (br $same_loop)))
    (i32.const 1))

  (func $qa_build_normative
    (call $init_m)
    (call $build_stones))

  (func $qa_build_legacy
    (local $i i32)
    (call $init_m)
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 1)) (i64.const 17))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 2)) (i64.const 29))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 3)) (i64.const 43))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 4)) (i64.const 71))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 5)) (i64.const 101))
    (local.set $i (i32.const 2))
    (block $legacy_done (loop $legacy_loop
      (br_if $legacy_done (i32.gt_u (local.get $i) (i32.const 46)))
      (call $copy_r (call $stone (local.get $i) (i32.const 1))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 1)))
      (call $copy_r (call $stone (local.get $i) (i32.const 2))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 2)))
      (call $copy_r (call $stone (local.get $i) (i32.const 3))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 3)))
      (call $copy_r (call $stone (local.get $i) (i32.const 4))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 4)))
      (call $copy_r (call $stone (local.get $i) (i32.const 5))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 5)))
      (call $mutateStonesWrong (local.get $i))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $legacy_loop))))

  (func $qa_snapshot_build (result i32)
    (local $i i32) (local $total i32)
    (call $init_m)
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 1)) (i64.const 17))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 2)) (i64.const 29))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 3)) (i64.const 43))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 4)) (i64.const 71))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 5)) (i64.const 101))
    (local.set $i (i32.const 2))
    (local.set $total (i32.const 0))
    (block $snapshot_done (loop $snapshot_loop
      (br_if $snapshot_done (i32.gt_u (local.get $i) (i32.const 46)))
      (call $copy_r (call $stone (local.get $i) (i32.const 1))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 1)))
      (call $copy_r (call $stone (local.get $i) (i32.const 2))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 2)))
      (call $copy_r (call $stone (local.get $i) (i32.const 3))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 3)))
      (call $copy_r (call $stone (local.get $i) (i32.const 4))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 4)))
      (call $copy_r (call $stone (local.get $i) (i32.const 5))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 5)))
      (call $patch_stones (local.get $i))
      (local.set $total
        (i32.add (local.get $total)
          (i32.add
            (i32.add
              (call $qa_cell_same (global.get $STONE_SNAPSHOT_W)
                (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 1)))
              (call $qa_cell_same (global.get $STONE_SNAPSHOT_B)
                (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 2))))
            (i32.add
              (i32.add
                (call $qa_cell_same (global.get $STONE_SNAPSHOT_S)
                  (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 3)))
                (call $qa_cell_same (global.get $STONE_SNAPSHOT_M)
                  (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 4))))
              (call $qa_cell_same (global.get $STONE_SNAPSHOT_R)
                (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 5)))))))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $snapshot_loop)))
    (local.get $total))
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
        '    (call $qa_build_legacy)\n    ' + sum_expr(all_legacy) + ')'
    )
    exports.append(
        '  (func (export "qa_normative_exact_count") (result i32)\n'
        '    (call $qa_build_normative)\n    ' + sum_expr(all_normative) + ')'
    )
    exports.append(
        '  (func (export "qa_seed_exact_count") (result i32)\n'
        '    (call $qa_build_normative)\n    ' +
        sum_expr([cell_eq_call(1, slot, SEED[slot - 1]) for slot in range(1, 6)]) + ')'
    )
    exports.append(
        '  (func (export "qa_snapshot_exact_count") (result i32)\n'
        '    (call $qa_snapshot_build))'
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
        '    (call $qa_build_normative)\n    ' + sum_expr(guard_checks) + ')'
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
    parent = load_parent()
    parent_text = parent.decode("utf-8")
    source_text = raw.decode("utf-8")
    if not os.environ.get("STAGE09_LOCAL_PARENT_WAT"):
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
        assert subprocess.run(
            ["git", "merge-base", "--is-ancestor", PARENT_COMMIT, "HEAD"], cwd=ROOT
        ).returncode == 0
        assert subprocess.check_output(["git", "rev-parse", "HEAD:" + SOURCE_REL], cwd=ROOT).decode().strip() == blob(raw)
        assert subprocess.check_output(["git", "rev-parse", PARENT_COMMIT + ":" + SOURCE_REL], cwd=ROOT).decode().strip() == STAGE08_SOURCE_BLOB
        expected_head = os.environ.get("GITHUB_SHA")
        if expected_head:
            assert head == expected_head
        assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT).decode().strip()
    assert blob(parent) == STAGE08_SOURCE_BLOB
    assert sha(parent) == STAGE08_SOURCE_SHA256
    validate_source_delta(source_text, parent_text)

    fixture_raw = FIXTURE.read_bytes()
    assert blob(fixture_raw) == FIXTURE_BLOB
    fixture = json.loads(fixture_raw.decode("utf-8"))
    assert fixture["project"] == "PC-BRANCH-WAT-SPANISH"
    assert fixture["classification"] == "INDEPENDENT_HOST_EXPECTATIONS_NOT_NATIVE"
    assert fixture["source_blob"] == "a3b0f1be457613f13336400279a4b701e8fbc101"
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
    assert fixture["expected"] == {
        "rows": 46, "cells": 230, "divergent_rows": 45,
        "divergent_cells": 224, "coincident_cells": 6,
    }
    assert (divergent_rows, divergent_cells) == (45, 224)

    overlay, extra = make_probe(source_text, normative, legacy)
    (out / "source.wat").write_bytes(raw)
    (out / "parent.wat").write_bytes(parent)
    (out / "expected.json").write_bytes(fixture_raw)
    (out / "probe.wat").write_text(overlay, encoding="utf-8")

    wasmkit = shutil.which("wasmkit") or "wasmkit"
    wabt = shutil.which("wat2wasm") and shutil.which("wasm-validate")
    if not wabt:
        raise SystemExit("WABT_REQUIRED: wat2wasm and wasm-validate must be installed")
    production_wasm = out / "production.wasm"
    probe_wasm = out / "probe.wasm"
    run(["wat2wasm", str(SOURCE), "-o", str(production_wasm)], out, "production-compile")
    run(["wasm-validate", str(production_wasm)], out, "production-validate")
    run(["wat2wasm", str(out / "probe.wat"), "-o", str(probe_wasm)], out, "probe-compile")
    run(["wasm-validate", str(probe_wasm)], out, "probe-validate")
    module = str(probe_wasm)

    observed = {}
    for name, want in (
        ("qa_modulus_exact", 1),
        ("qa_legacy_exact_count", 230),
        ("qa_normative_exact_count", 230),
        ("qa_seed_exact_count", 5),
        ("qa_snapshot_exact_count", 225),
        ("qa_guard_count", 8),
    ):
        observed[name] = run([wasmkit, "run", module, name], out, name, want)

    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    case_rows = [json.loads(line) for line in (out / "cases.jsonl").read_text().splitlines()]
    assert len(case_rows) == 10 and all(row["passed"] and row["rc"] == 0 for row in case_rows)
    summary = {
        "project": "PC-BRANCH-WAT-SPANISH",
        "stage": 9,
        "patch": "PATCH04",
        "classification": "STAGE09_PATCH04_BOUNDED_NATIVE_PASS_NOT_WHOLE_STAGE_ACCEPTANCE",
        "parent_commit": PARENT_COMMIT,
        "parent_source_blob": blob(parent),
        "parent_source_sha256": sha(parent),
        "source_blob": blob(raw),
        "source_sha256": sha(raw),
        "stage08_source_blob": STAGE08_SOURCE_BLOB,
        "stage08_legacy_function_byte_identical": True,
        "legacy_call_on_clone_before_overwrite": True,
        "all_five_formula_inputs_from_snapshot": True,
        "rows": 46,
        "cells": 230,
        "legacy_exact_cells": observed["qa_legacy_exact_count"],
        "normative_exact_cells": observed["qa_normative_exact_count"],
        "snapshot_exact_cells": observed["qa_snapshot_exact_count"],
        "row1_seed_exact": observed["qa_seed_exact_count"],
        "modulus_exact": observed["qa_modulus_exact"],
        "guards_intact": observed["qa_guard_count"],
        "expected_legacy_normative_divergent_cells": divergent_cells,
        "expected_legacy_normative_divergent_rows": divergent_rows,
        "production_path_verified": True,
        "reverse_diff_exact": True,
        "tracked_dut_compiled_and_validated": True,
        "native_command_count": len(case_rows),
        "all_native_exit0": True,
        "all_stderr_empty": True,
        "limits_per_command": {"timeout_seconds": 30, "address_space_bytes": 1073741824},
        "scope_note": "Bounded Stage09/PATCH04 DUT gate only; Stage09 whole-stage acceptance remains pending independent CI artifact and historical regressions.",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("STAGE09_PATCH04_NATIVE_BOUNDED_PASS_NOT_ACCEPTANCE", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("usage: stage09_patch04_snapshot.py OUTPUT_DIR")
    main(pathlib.Path(sys.argv[1]).resolve())
