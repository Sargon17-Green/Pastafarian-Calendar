#!/usr/bin/env python3
"""Build and run bounded, QA-only Stage02 B06 boundary diagnostics.

The normative WAT and production files are never modified. Four temporary
WAT layouts isolate the two observed fixed-region overlaps, then the repaired
copy is compared against independent full-word and five-field oracles.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import resource
import signal
import struct
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import run_stage02_b03_callsite_qa as callsite_qa
import stage02_b06_boundary_oracle as boundary
import stage02_calendar_weave_independent_oracle as weave

PROJECT = "PC-BRANCH-WAT-SPANISH"
BRANCH = "WAT+Español"
SOURCE_BLOB = "70267bb5730678f81d6138a2224d6b8d9a193eb8"
WEAVE_ORACLE_BLOB = "5793a3a9e310f6515d33fd86362324ba0f577a34"
OPTION_B_BLOB = "acbbd15e24c2f7eec8f8cabe49df10292f9a880e"
CALLSITE_GENERATOR_BLOB = "2a0df9cf48a6ab0e7203af141798c298f4fc5648"
OPTION_B_ADAPTER_BLOB = "807ed2ab0e529e5457fe7dad3e88da1e366fb129"
ALIAS_SAFE_GENERATOR_BLOB = "ecb8db4a2d2547dba3605ef1032b23401a98950e"
SIGNED_YEAR_ORACLE_BLOB = "5e74848e5a121af6968c6bddf0989f66007b6fbb"
HISTORICAL_QA_ALIAS_SAFE_WAT_SHA256 = "fc38d8003546df2d745a1ff895aedf376b3fb51bb0f7513211a772a449b442c2"
HISTORICAL_QA_CALLSITE_TMP8_WAT_SHA256 = "eab007e0d161e41c049144e1c03feca07a786ddf8386254b94dced02daf8695c"
HISTORICAL_QA_CALLSITE_WAT_SHA256 = "4f608dbf985d4d4cf210bf9ce70f638e35991a4d2eab2a287a75b7ee62f3d6b7"
HISTORICAL_QA_CALLSITE_WASM_SHA256 = "09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5"
HISTORICAL_BOUNDARY_EVIDENCE = {
    "drive_file_id": "1WHbwl1Mh7_yWUu7k2Bxxz-hsl6hDMJuh",
    "zip_sha256": "63a3e1a1fe99e6e12ab09a7d941e4fd5e2c3e86a621c9b24ca383a62a93082b7",
    "zip_size_bytes": 48093,
    "source_option_b_artifact_id": "15538077087",
    "source_option_b_run_id": "46741817438",
    "source_option_b_archive_sha256_as_recorded_in_readme": "0dfd4ecad9f489f102ca3861aa91b1b433526ba3",
    "option_b_qa_zip_sha256": "89c9cf5f6d8a72241e5834dde51d42f37f99214ea18c1c131bca6bde4e32f245",
    "boundary_zip_option_b_wasm_sha256": "09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5",
    "boundary_diagnostic_jsonl_sha256": "045fcd570041ca1f4073bc3887a24d77c384d003b6aee238ff41c7c47d1a1f70",
    "boundary_native_runner_sha256": "eb53aa8207a2bb9790ac82dc0b425d4d4de2eb990c2b5f901eb3f34eee24e36c",
    "boundary_oracle_sha256": "ec1bb8c5ad7ea17de2680a8824a1ae5110ee1175453a5e2eabfcaf956522fb91",
    "historical_qa_alias_safe_wat_sha256": HISTORICAL_QA_ALIAS_SAFE_WAT_SHA256,
    "historical_qa_callsite_tmp8_wat_sha256": HISTORICAL_QA_CALLSITE_TMP8_WAT_SHA256,
    "historical_qa_callsite_wat_sha256": HISTORICAL_QA_CALLSITE_WAT_SHA256,
    "historical_qa_callsite_wasm_sha256": HISTORICAL_QA_CALLSITE_WASM_SHA256,
}
MAX_YEAR_LENGTH = 5778
I32_BYTES = 4
CAPACITY_BYTES = MAX_YEAR_LENGTH * I32_BYTES
TRACE_BASE = 49_600_000
TRACE_RECORD_BASE = TRACE_BASE + 80
TRACE_RECORD_CAPACITY = 256
TRACE_RECORD_BYTES = 32
TRACE_BUFFER_END = TRACE_RECORD_BASE + TRACE_RECORD_CAPACITY * TRACE_RECORD_BYTES
OUTPUT_BASE = 49_000_000
SLOTS_A_BASE = 49_040_000
SLOTS_B_BASE = 49_064_000
GUARD_BYTES = 64
GUARD_WORDS = GUARD_BYTES // I32_BYTES
GUARDS = {
    "output_before": (OUTPUT_BASE - GUARD_BYTES, 31001),
    "output_after": (OUTPUT_BASE + CAPACITY_BYTES, 31002),
    "slots_a_before": (SLOTS_A_BASE - GUARD_BYTES, 31003),
    "slots_a_after": (SLOTS_A_BASE + CAPACITY_BYTES, 31004),
    "slots_b_before": (SLOTS_B_BASE - GUARD_BYTES, 31005),
    "slots_b_after": (SLOTS_B_BASE + CAPACITY_BYTES, 31006),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one exact match, found {count}")
    return source.replace(old, new, 1)


def global_addr(source: str, name: str) -> int:
    match = re.search(rf"\(global \${re.escape(name)} i32 \(i32\.const ([0-9]+)\)\)", source)
    if not match:
        raise RuntimeError(f"missing or nonliteral i32 global: {name}")
    return int(match.group(1))


def build_expected(out: pathlib.Path) -> dict:
    weave.selftest()
    gates = boundary.Gates()
    open_index, close_index = boundary.foundation(gates)
    if (open_index, close_index, gates.get(open_index) + boundary.ANCHOR,
            gates.get(close_index) + boundary.ANCHOR) != (-4, 4, -15057703, -15053459):
        raise RuntimeError("independent foundation gate sentinels changed")

    previous = boundary.year_structure(gates, 4999, boundary.neighbor(gates, open_index, False), open_index)
    current = boundary.year_structure(gates, 5000, open_index, close_index)
    following = boundary.year_structure(gates, 5001, close_index, boundary.neighbor(gates, close_index, True))
    years = [previous, current, following]

    for year in years:
        full = weave.unrank_weave_at(
            year["month_lengths"], int(year["weave_rank"]), year["length"] - 1, full=True
        )
        if full["family_size"] != year["weave_count"]:
            raise RuntimeError(f"independent weave cardinality disagreement for year {year['year']}")
        word = full["word"]
        if len(word) != year["length"]:
            raise RuntimeError(f"full weave length mismatch for year {year['year']}")
        for month_id, required_count in enumerate(year["month_lengths"], 1):
            if word.count(month_id) != required_count:
                raise RuntimeError(f"month multiplicity mismatch: year {year['year']} month {month_id}")
        first_positions = [word.index(month_id) for month_id in range(1, len(year["month_lengths"]) + 1)]
        last_positions = [len(word) - 1 - word[::-1].index(month_id)
                          for month_id in range(1, len(year["month_lengths"]) + 1)]
        if first_positions != sorted(first_positions) or last_positions != sorted(last_positions):
            raise RuntimeError(f"ordered first/last occurrence invariant failed for year {year['year']}")
        packed = struct.pack("<" + "I" * len(word), *word)
        year["weave_word"] = word
        year["weave_word_sha256"] = sha256(packed)
        year["weave_positions_verified"] = len(word)
        year["weave_family_size_verified"] = full["family_size"]
        open_relative = gates.get(year["open_index"])
        gate_offsets = [gates.get(k) - open_relative
                        for k in range(year["open_index"], year["close_index"] + 1)]
        if gate_offsets[0] != 0 or gate_offsets[-1] != year["length"]:
            raise RuntimeError(f"gate offset endpoints disagree for year {year['year']}")
        if sum(year["cutlet_partition"]) != len(gate_offsets) - 1:
            raise RuntimeError(f"cutlet partition does not cover all gate intervals for year {year['year']}")
        if sum(year["month_lengths"]) != year["length"]:
            raise RuntimeError(f"month lengths do not cover year {year['year']}")
        year["gate_offsets"] = gate_offsets

    def fields_from_full_word(year: dict, offset: int) -> list:
        word = year["weave_word"]
        if not 0 <= offset < len(word):
            raise RuntimeError("boundary offset outside independent full weave")
        month_id = word[offset]
        day_in_month = word[:offset + 1].count(month_id)
        gate_start = 0
        for cutlet_index, gate_count in enumerate(year["cutlet_partition"]):
            start_day = year["gate_offsets"][gate_start]
            gate_end = gate_start + gate_count
            end_day = year["gate_offsets"][gate_end]
            if start_day <= offset < end_day:
                return [str(year["year"]), year["cutlet_names"][cutlet_index],
                        offset - start_day + 1, year["month_names"][month_id - 1], day_in_month]
            gate_start = gate_end
        raise RuntimeError(f"no cutlet covers day offset {offset} in year {year['year']}")

    cases = [
        {"label": "previous-close", "target": previous["close_day"], "year": 4999,
         "target_offset_zero_based": previous["length"] - 1,
         "expected": [str(previous["last"][0]), *previous["last"][1:]]},
        {"label": "current-open+1", "target": current["open_day"] + 1, "year": 5000,
         "target_offset_zero_based": 0,
         "expected": [str(current["first"][0]), *current["first"][1:]]},
        {"label": "current-close", "target": current["close_day"], "year": 5000,
         "target_offset_zero_based": current["length"] - 1,
         "expected": [str(current["last"][0]), *current["last"][1:]]},
        {"label": "next-open+1", "target": following["open_day"] + 1, "year": 5001,
         "target_offset_zero_based": 0,
         "expected": [str(following["first"][0]), *following["first"][1:]]},
    ]
    year_map = {year["year"]: year for year in years}
    for case in cases:
        fields_from_weave = fields_from_full_word(year_map[case["year"]], case["target_offset_zero_based"])
        if fields_from_weave != case["expected"]:
            raise RuntimeError(f"boundary oracle/full-weave disagreement for {case['label']}: {fields_from_weave} != {case['expected']}")

    data = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "calculation_day": boundary.ANCHOR,
        "scope": "INDEPENDENT_FULL_LARGE_WEAVE_AND_FIVE_FIELD_BOUNDARY_ORACLE",
        "max_year_length": MAX_YEAR_LENGTH,
        "oracle_contract": {
            "year_boundaries": "independent fixed-day gate/sauce/selector derivation; forward seal 11 and backward seal 12 enumerated directionally",
            "weave_count": "independent closed-form family count in boundary oracle",
            "full_weave": "completion_table plus suffix_unrank_by_month_subsets; full=True; exhaustive small-family selftest",
            "boundary_vs_weave": "five-field endpoint records independently reconstructed from full month word and gate offsets, cross-checked against separate calendar oracle",
            "wat_input_used": False,
        },
        "years": years,
        "cases": cases,
    }
    path = out / "boundary-expected.json"
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    return data


def build_expected_bounded(out: pathlib.Path) -> tuple[dict, dict]:
    address_soft, address_hard = resource.getrlimit(resource.RLIMIT_AS)
    cpu_soft, cpu_hard = resource.getrlimit(resource.RLIMIT_CPU)
    address_limit = 768 * 1024 * 1024
    cpu_limit = 90
    if address_hard != resource.RLIM_INFINITY:
        address_limit = min(address_limit, address_hard)
    if cpu_hard != resource.RLIM_INFINITY:
        cpu_limit = min(cpu_limit, cpu_hard)
    resource.setrlimit(resource.RLIMIT_AS, (address_limit, address_hard))
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_hard))
    started = time.monotonic()
    old_alarm_handler = signal.getsignal(signal.SIGALRM)
    def alarm_handler(signum, frame):
        raise TimeoutError("independent full-weave oracle exceeded 120s wall watchdog")
    signal.signal(signal.SIGALRM, alarm_handler)
    signal.alarm(120)
    try:
        data = build_expected(out)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old_alarm_handler)
        resource.setrlimit(resource.RLIMIT_AS, (address_soft, address_hard))
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_soft, cpu_hard))
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    if peak_rss > 768 * 1024 * 1024:
        raise RuntimeError(f"independent full-weave oracle exceeded 768MiB RSS: {peak_rss}")
    return data, {
        "wall_seconds": round(time.monotonic() - started, 6),
        "cpu_limit_seconds": cpu_limit,
        "wall_watchdog_seconds": 120,
        "address_space_limit_bytes": address_limit,
        "peak_sampled_rss_bytes": peak_rss,
    }


TRACE_INSTRUMENTATION = """     (i32.store (i32.const 1520000) (local.get $s_b))
     (i32.store offset=4 (i32.const 1520000) (local.get $s_R))
     (i32.store offset=8 (i32.const 1520000) (local.get $s_pos))
     (i32.store offset=12 (i32.const 1520000) (global.get $s_YEAR_LENGTH))
     (i32.store offset=16 (i32.const 1520000) (global.get $s_MONTH_COUNT))
     (i32.store offset=20 (i32.const 1520000) (global.get $s_CT_SLOTS_A))
     (i32.store offset=24 (i32.const 1520000) (global.get $s_CT_SLOTS_B))
     (i32.store offset=28 (i32.const 1520000) (global.get $s_WF_OUT))
     (i32.store offset=32 (i32.const 1520000) (global.get $s_WF_COUNTS))
     (i32.store offset=36 (i32.const 1520000) (global.get $s_WF_FIRSTPOS))
     (i32.store offset=40 (i32.const 1520000) (global.get $s_WF_LASTPOS))
     (i32.store offset=44 (i32.const 1520000) (global.get $s_CT_Q))
     (i32.store offset=48 (i32.const 1520000) (global.get $s_CT_PREFIX_BASE))
     (i32.store offset=52 (i32.const 1520000) (i32.mul (local.get $s_R) (i32.const 4)))
     (i32.store offset=56 (i32.const 1520000) (global.get $s_CELL))
     (i32.store offset=60 (i32.const 1520000) (i32.const 5778))
     (if (i32.gt_u (local.get $s_R) (i32.const 5778)) (then unreachable))
     (if (i32.gt_u (global.get $s_YEAR_LENGTH) (i32.const 5778)) (then unreachable))
""".replace("1520000", str(TRACE_BASE))

QA_EXPORTS = """
  (func (export "qa_trace_ptr") (result i32) (i32.const 1520000))
  (func (export "qa_structure_ptr") (result i32) (global.get $s_STRUCTURE))
  (func (export "qa_output_ptr") (result i32) (global.get $s_WF_OUT))
  (func $qa_is_trace_index (param $index i32) (param $last i32) (result i32)
    (i32.or
      (i32.eq (local.get $index) (i32.const 4999))
      (i32.or
        (i32.eq (local.get $index) (i32.const 5000))
        (i32.or
          (i32.eq (local.get $index) (i32.const 5001))
          (i32.eq (local.get $index) (local.get $last))))))
  (func $qa_trace_store
    (param $function i32) (param $index i32) (param $base i32) (param $value i32) (param $extra i32)
    (local $count i32) (local $record i32)
    (local.set $count (i32.load offset=64 (i32.const 1520000)))
    (if (i32.ge_u (local.get $count) (i32.const 256))
      (then
        (i32.store offset=68 (i32.const 1520000) (i32.const 1))
        (return)))
    (local.set $record
      (i32.add (i32.const 1520080) (i32.mul (local.get $count) (i32.const 32))))
    (i32.store (local.get $record) (local.get $count))
    (i32.store offset=4 (local.get $record) (local.get $function))
    (i32.store offset=8 (local.get $record) (local.get $index))
    (i32.store offset=12 (local.get $record) (local.get $base))
    (i32.store offset=16 (local.get $record)
      (i32.add (local.get $base) (i32.mul (local.get $index) (i32.const 4))))
    (i32.store offset=20 (local.get $record) (local.get $value))
    (i32.store offset=24 (local.get $record) (local.get $extra))
    (i32.store offset=28 (local.get $record) (i32.const 5000))
    (i32.store offset=64 (i32.const 1520000)
      (i32.add (local.get $count) (i32.const 1))))
  (func $qa_reset_trace (export "qa_reset_trace")
    (i32.store (i32.const 1520000) (i32.const 0))
    (i32.store offset=4 (i32.const 1520000) (i32.const 0))
    (i32.store offset=8 (i32.const 1520000) (i32.const 0))
    (i32.store offset=12 (i32.const 1520000) (i32.const 0))
    (i32.store offset=16 (i32.const 1520000) (i32.const 0))
    (i32.store offset=20 (i32.const 1520000) (i32.const 0))
    (i32.store offset=24 (i32.const 1520000) (i32.const 0))
    (i32.store offset=28 (i32.const 1520000) (i32.const 0))
    (i32.store offset=32 (i32.const 1520000) (i32.const 0))
    (i32.store offset=36 (i32.const 1520000) (i32.const 0))
    (i32.store offset=40 (i32.const 1520000) (i32.const 0))
    (i32.store offset=44 (i32.const 1520000) (i32.const 0))
    (i32.store offset=48 (i32.const 1520000) (i32.const 0))
    (i32.store offset=52 (i32.const 1520000) (i32.const 0))
    (i32.store offset=56 (i32.const 1520000) (i32.const 0))
    (i32.store offset=60 (i32.const 1520000) (i32.const 0))
    (i32.store offset=64 (i32.const 1520000) (i32.const 0))
    (i32.store offset=68 (i32.const 1520000) (i32.const 0))
    (i32.store offset=72 (i32.const 1520000) (i32.const 1))
    (i32.store offset=76 (i32.const 1520000) (i32.const 256)))
  (func $qa_fill_guard (param $base i32) (param $value i32)
    (local $i i32)
    (local.set $i (i32.const 0))
    (block $done
      (loop $loop
        (br_if $done (i32.ge_u (local.get $i) (i32.const 16)))
        (i32.store
          (i32.add (local.get $base) (i32.mul (local.get $i) (i32.const 4)))
          (local.get $value))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $loop))))
  (func $qa_check_guard (param $base i32) (param $value i32) (result i32)
    (local $i i32)
    (local.set $i (i32.const 0))
    (block $done
      (loop $loop
        (br_if $done (i32.ge_u (local.get $i) (i32.const 16)))
        (if (i32.ne
              (i32.load (i32.add (local.get $base) (i32.mul (local.get $i) (i32.const 4))))
              (local.get $value))
          (then (return (i32.const 0))))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $loop)))
    (i32.const 1))
  (func (export "qa_reset_guards")
    (call $qa_reset_trace)
    (call $qa_fill_guard (i32.const 48999936) (i32.const 31001))
    (call $qa_fill_guard (i32.const 49023112) (i32.const 31002))
    (call $qa_fill_guard (i32.const 49039936) (i32.const 31003))
    (call $qa_fill_guard (i32.const 49063112) (i32.const 31004))
    (call $qa_fill_guard (i32.const 49063936) (i32.const 31005))
    (call $qa_fill_guard (i32.const 49087112) (i32.const 31006)))
  (func (export "qa_guards_ok") (result i32)
    (i32.and
      (call $qa_check_guard (i32.const 48999936) (i32.const 31001))
      (i32.and
        (call $qa_check_guard (i32.const 49023112) (i32.const 31002))
        (i32.and
          (call $qa_check_guard (i32.const 49039936) (i32.const 31003))
          (i32.and
            (call $qa_check_guard (i32.const 49063112) (i32.const 31004))
            (i32.and
              (call $qa_check_guard (i32.const 49063936) (i32.const 31005))
              (call $qa_check_guard (i32.const 49087112) (i32.const 31006))))))))
""".replace("1520000", str(TRACE_BASE)).replace("1520080", str(TRACE_RECORD_BASE))


def instrument_wat(source: str) -> str:
    if "qa_trace_ptr" in source or "1520000" in source:
        raise RuntimeError("QA trace instrumentation already present")
    for export_name in ["qa_structure_ptr", "qa_output_ptr", "qa_reset_trace", "qa_reset_guards", "qa_guards_ok"]:
        if f'(export "{export_name}")' in source:
            raise RuntimeError(f"duplicate QA export would be introduced: {export_name}")

    closure_needle = (
        "    (local $s_actualPos i32) (local $s_lower i32)\n\n"
        "    (if (i32.ne (local.get $s_R) (i32.sub (global.get $s_YEAR_LENGTH) (local.get $s_pos))) (then unreachable))"
    )
    closure_replacement = (
        "    (local $s_actualPos i32) (local $s_lower i32)\n\n"
        + TRACE_INSTRUMENTATION.rstrip("\n") + "\n"
        + "     (if (i32.ne (local.get $s_R) (i32.sub (global.get $s_YEAR_LENGTH) (local.get $s_pos))) (then unreachable))"
    )
    source = once(source, closure_needle, closure_replacement, "closure entry trace")

    unrank_needle = (
        "    (local $s_searching i32)\n"
        "    (local.set $s_a (i32.const 0))"
    )
    unrank_replacement = (
        "     (local $s_searching i32)\n"
        "     (if (i32.gt_u (global.get $s_YEAR_LENGTH) (i32.const 5778)) (then unreachable))\n"
        "     (local.set $s_a (i32.const 0))"
    )
    source = once(source, unrank_needle, unrank_replacement, "unrank year-length guard")

    slot_count_needle = (
        "    (local.set $s_slotCount (local.get $s_R))\n"
        "    (local.set $s_i (i32.const 0))"
    )
    slot_count_replacement = (
        "    (local.set $s_slotCount (local.get $s_R))\n"
        "    (if (i32.gt_u (local.get $s_slotCount) (i32.const 5778)) (then unreachable))\n"
        "    (local.set $s_i (i32.const 0))"
    )
    source = once(source, slot_count_needle, slot_count_replacement, "closure slot-count guard")

    next_pattern = re.compile(
        r"(?m)^(\s*)\(i32\.store\n(\s*)\(i32\.add \(local\.get \$s_nextBase\) "
        r"\(i32\.mul \(local\.get \$s_nextCount\) \(i32\.const 4\)\)\)\n"
        r"(\s*)\(local\.get \$s_actualPos\)\)"
    )
    def next_replace(m):
        indent, addr_indent, value_indent = m.group(1), m.group(2), m.group(3)
        store = m.group(0)
        trace = (
            f"\n{indent}(if (call $qa_is_trace_index (local.get $s_nextCount) "
            f"(i32.sub (local.get $s_slotCount) (i32.const 1)))\n"
            f"{indent}  (then (call $qa_trace_store (i32.const 2) (local.get $s_nextCount) "
            f"(local.get $s_nextBase) "
            f"(i32.load (i32.add (local.get $s_nextBase) (i32.mul (local.get $s_nextCount) (i32.const 4)))) "
            f"(local.get $s_slotCount))))"
        )
        guard = f"{indent}(if (i32.ge_u (local.get $s_nextCount) (i32.const 5778)) (then unreachable))\n"
        return guard + store + trace
    source, next_count = next_pattern.subn(next_replace, source)
    if next_count != 2:
        raise RuntimeError(f"expected two next-slot stores, instrumented {next_count}")

    pos_pattern = re.compile(
        r"(?m)^(\s*)\(i32\.store\n(\s*)\(i32\.add \(global\.get \$s_WF_OUT\) "
        r"\(i32\.mul \(local\.get \$s_pos\) \(i32\.const 4\)\)\)\n"
        r"(\s*)\(i32\.add \(local\.get \$s_(?:selected|a)\) \(i32\.const 1\)\)\)"
    )
    def pos_replace(m):
        indent = m.group(1)
        store = m.group(0)
        trace = (
            f"\n{indent}(if (call $qa_is_trace_index (local.get $s_pos) "
            f"(i32.sub (global.get $s_YEAR_LENGTH) (i32.const 1)))\n"
            f"{indent}  (then (call $qa_trace_store (i32.const 1) (local.get $s_pos) "
            f"(global.get $s_WF_OUT) "
            f"(i32.load (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_pos) (i32.const 4)))) "
            f"(global.get $s_YEAR_LENGTH))))"
        )
        guard = f"{indent}(if (i32.ge_u (local.get $s_pos) (i32.const 5778)) (then unreachable))\n"
        return guard + store + trace
    source, pos_count = pos_pattern.subn(pos_replace, source)
    if pos_count != 2:
        raise RuntimeError(f"expected two direct weave-output stores, instrumented {pos_count}")

    actual_pattern = re.compile(
        r"(?m)^(\s*)\(i32\.store\n(\s*)\(i32\.add \(global\.get \$s_WF_OUT\) "
        r"\(i32\.mul \(local\.get \$s_actualPos\) \(i32\.const 4\)\)\)\n"
        r"(\s*)\(i32\.add \(local\.get \$s_(?:K|b)\) \(i32\.const 1\)\)\)"
    )
    def actual_replace(m):
        indent = m.group(1)
        store = m.group(0)
        trace = (
            f"\n{indent}(if (call $qa_is_trace_index (local.get $s_actualPos) "
            f"(i32.sub (global.get $s_YEAR_LENGTH) (i32.const 1)))\n"
            f"{indent}  (then (call $qa_trace_store (i32.const 3) (local.get $s_actualPos) "
            f"(global.get $s_WF_OUT) "
            f"(i32.load (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_actualPos) (i32.const 4)))) "
            f"(local.get $s_R))))"
        )
        guard = f"{indent}(if (i32.ge_u (local.get $s_actualPos) (i32.const 5778)) (then unreachable))\n"
        return guard + store + trace
    source, actual_count = actual_pattern.subn(actual_replace, source)
    if actual_count != 3:
        raise RuntimeError(f"expected three closure weave-output stores, instrumented {actual_count}")

    slot_pattern = re.compile(
        r"(?m)^(\s*)\(i32\.store\n(\s*)\(i32\.add \(local\.get \$s_slotBase\) "
        r"\(i32\.mul \(local\.get \$s_i\) \(i32\.const 4\)\)\)\n"
        r"(\s*)\(i32\.add \(local\.get \$s_pos\) \(local\.get \$s_i\)\)\)"
    )
    def slot_replace(m):
        indent = m.group(1)
        store = m.group(0)
        trace = (
            f"\n{indent}(if (call $qa_is_trace_index (local.get $s_i) "
            f"(i32.sub (local.get $s_slotCount) (i32.const 1)))\n"
            f"{indent}  (then (call $qa_trace_store (i32.const 4) (local.get $s_i) "
            f"(local.get $s_slotBase) "
            f"(i32.load (i32.add (local.get $s_slotBase) (i32.mul (local.get $s_i) (i32.const 4)))) "
            f"(local.get $s_slotCount))))"
        )
        guard = f"{indent}(if (i32.ge_u (local.get $s_i) (i32.const 5778)) (then unreachable))\n"
        return guard + store + trace
    source, slot_count = slot_pattern.subn(slot_replace, source)
    if slot_count != 1:
        raise RuntimeError(f"expected one closure slot-base initialization store, instrumented {slot_count}")

    source = source.rstrip()
    if not source.endswith(")"):
        raise RuntimeError("unexpected WAT module terminator")
    source = source[:-1] + "\n" + QA_EXPORTS + "\n)\n"
    return source


def set_global(source: str, name: str, old: int, new: int) -> str:
    return once(
        source,
        f"  (global ${name} i32 (i32.const {old}))",
        f"  (global ${name} i32 (i32.const {new}))",
        f"relocate {name}",
    )


def layout_variants(instrumented: str, out: pathlib.Path) -> dict:
    variants = {
        "baseline": {},
        "output_only": {"s_WF_OUT": OUTPUT_BASE},
        "slots_only": {"s_CT_SLOTS_A": SLOTS_A_BASE, "s_CT_SLOTS_B": SLOTS_B_BASE},
        "repaired": {"s_WF_OUT": OUTPUT_BASE, "s_CT_SLOTS_A": SLOTS_A_BASE, "s_CT_SLOTS_B": SLOTS_B_BASE},
    }
    old = {
        "s_WF_OUT": 213000,
        "s_CT_SLOTS_A": 1000000,
        "s_CT_SLOTS_B": 1020000,
    }
    result = {}
    for name, moves in variants.items():
        text = instrumented
        for symbol, address in moves.items():
            text = set_global(text, symbol, old[symbol], address)
        wat_path = out / f"qa_boundary_{name}.wat"
        wasm_path = out / f"qa_boundary_{name}.wasm"
        wat_path.write_text(text, encoding="utf-8")
        result[name] = {"wat": wat_path, "wasm": wasm_path, "wat_sha256": sha256(wat_path.read_bytes())}
    return result


def assert_layout(source: str) -> dict:
    addresses = {
        name: global_addr(source, name)
        for name in ["s_WF_OUT", "s_WF_COUNTS", "s_WF_FIRSTPOS", "s_WF_LASTPOS",
                     "s_CT_SLOTS_A", "s_CT_SLOTS_B", "s_CT_Q", "s_CT_PREFIX_BASE", "s_CELL",
                     "s_WS_ROW_A", "s_WS_ROW_B", "s_STRUCTURE", "s_RESULT_RECORD",
                     "s_WF_FULL_BASE", "s_WP_ARENA_START"]
    }
    if addresses != {
        "s_WF_OUT": 213000,
        "s_WF_COUNTS": 233000,
        "s_WF_FIRSTPOS": 234000,
        "s_WF_LASTPOS": 235000,
        "s_CT_SLOTS_A": 1000000,
        "s_CT_SLOTS_B": 1020000,
        "s_CT_Q": 1040000,
        "s_CT_PREFIX_BASE": 1100000,
        "s_CELL": 4416,
        "s_WS_ROW_A": 1000000,
        "s_WS_ROW_B": 22500000,
        "s_STRUCTURE": 46100000,
        "s_RESULT_RECORD": 46100100,
        "s_WF_FULL_BASE": 50000000,
        "s_WP_ARENA_START": 50000000,
    }:
        raise RuntimeError("locked static memory layout changed: " + repr(addresses))
    prefix_end = addresses["s_CT_PREFIX_BASE"] + 48 * addresses["s_CELL"]
    if prefix_end > OUTPUT_BASE - GUARD_BYTES:
        raise RuntimeError("relocated output pre-guard overlaps prefix-product table")
    if any(base % 64 for base in (OUTPUT_BASE, SLOTS_A_BASE, SLOTS_B_BASE)):
        raise RuntimeError("relocated QA buffers are not 64-byte aligned")
    static_globals = {
        name: int(address)
        for name, address in re.findall(r"\(global \$([^ ]+) i32 \(i32\.const ([0-9]+)\)\)", source)
    }
    permitted_in_relocated_band = {"s_WF_OUT", "s_CT_SLOTS_A", "s_CT_SLOTS_B"}
    collisions = {
        name: address for name, address in static_globals.items()
        if OUTPUT_BASE - GUARD_BYTES <= address < SLOTS_B_BASE + CAPACITY_BYTES + GUARD_BYTES and name not in permitted_in_relocated_band
    }
    if collisions:
        raise RuntimeError("unaccounted static global in relocated QA memory band: " + repr(collisions))
    trace_collisions = {
        name: address for name, address in static_globals.items()
        if TRACE_BASE <= address < TRACE_BUFFER_END
    }
    if trace_collisions:
        raise RuntimeError("unaccounted static global in QA trace reservation: " + repr(trace_collisions))
    if TRACE_BASE % 64:
        raise RuntimeError("QA trace base is not 64-byte aligned")
    if OUTPUT_BASE + CAPACITY_BYTES + GUARD_BYTES > SLOTS_A_BASE - GUARD_BYTES:
        raise RuntimeError("output post-guard overlaps slots A pre-guard")
    if SLOTS_A_BASE + CAPACITY_BYTES + GUARD_BYTES > SLOTS_B_BASE - GUARD_BYTES:
        raise RuntimeError("slots A post-guard overlaps slots B pre-guard")
    if SLOTS_B_BASE + CAPACITY_BYTES + GUARD_BYTES > TRACE_BASE:
        raise RuntimeError("slots B post-guard overlaps QA trace")
    if not (addresses["s_WS_ROW_B"] < addresses["s_STRUCTURE"] < TRACE_BASE < addresses["s_WF_FULL_BASE"]):
        raise RuntimeError("QA trace is not in the verified gap after the workspace/structure and before the full-weave arena")
    # s_ws_prepare allocates (sum(length-1)+1) cells in each rolling row.
    workspace_end = addresses["s_WS_ROW_B"] + (MAX_YEAR_LENGTH + 1) * addresses["s_CELL"]
    safe_start = max(workspace_end, addresses["s_RESULT_RECORD"] + 4096)
    if OUTPUT_BASE - GUARD_BYTES <= safe_start:
        raise RuntimeError("QA buffers overlap maximum workspace or result-record range")
    if TRACE_BASE <= safe_start:
        raise RuntimeError("QA trace overlaps maximum workspace or result-record range")
    if TRACE_BUFFER_END >= 1024 * 65536:
        raise RuntimeError("QA trace is outside the module's initial 64 MiB linear memory")
    if TRACE_BUFFER_END >= addresses["s_WF_FULL_BASE"]:
        raise RuntimeError("QA trace overlaps the full-weave arena")
    return {
        "original_addresses": addresses,
        "trace_reservation": {
            "verified_gap_start_exclusive": safe_start,
            "workspace_end_conservative": workspace_end,
            "verified_gap_end_exclusive": addresses["s_WF_FULL_BASE"],
            "trace_base": TRACE_BASE,
            "trace_end_exclusive": TRACE_BUFFER_END,
            "initial_memory_bytes": 1024 * 65536,
            "workspace_rows": [addresses["s_WS_ROW_A"], addresses["s_WS_ROW_B"]],
        },
        "max_year_length": MAX_YEAR_LENGTH,
        "i32_bytes": I32_BYTES,
        "required_bytes_per_buffer": CAPACITY_BYTES,
        "prefix_table_end_exclusive": prefix_end,
        "repaired_regions": {
            "weave_output": [OUTPUT_BASE, OUTPUT_BASE + CAPACITY_BYTES],
            "closure_slots_a": [SLOTS_A_BASE, SLOTS_A_BASE + CAPACITY_BYTES],
            "closure_slots_b": [SLOTS_B_BASE, SLOTS_B_BASE + CAPACITY_BYTES],
            "trace_base": TRACE_BASE,
        },
        "guard_zones": {k: {"start": v[0], "bytes": GUARD_BYTES, "words": GUARD_WORDS, "value": v[1]}
                         for k, v in GUARDS.items()},
        "trace_event_buffer": {"header_base": TRACE_BASE, "header_words": 20,
                               "record_base": TRACE_RECORD_BASE, "record_capacity": TRACE_RECORD_CAPACITY,
                               "record_bytes": TRACE_RECORD_BYTES, "end_exclusive": TRACE_BUFFER_END,
                               "function_ids": {"1": "s_wf_unrank3.output", "2": "s_ct_finish_closure.nextBase",
                                                "3": "s_ct_finish_closure.WF_OUT", "4": "s_ct_finish_closure.slotBase"}},
        "original_year5001_overlap": {
            "year_length": 5567,
            "weave_output_bytes": 5567 * I32_BYTES,
            "weave_output_to_counts_overlap_bytes": max(0, 5567 * I32_BYTES - (addresses["s_WF_COUNTS"] - addresses["s_WF_OUT"])),
            "weave_output_to_firstpos_overlap_bytes": max(0, 5567 * I32_BYTES - (addresses["s_WF_FIRSTPOS"] - addresses["s_WF_OUT"])),
            "weave_output_to_lastpos_overlap_bytes": max(0, 5567 * I32_BYTES - (addresses["s_WF_LASTPOS"] - addresses["s_WF_OUT"])),
            "max_capacity_bytes": CAPACITY_BYTES,
            "slots_a_to_b_overlap_at_max_bytes": max(0, CAPACITY_BYTES - (addresses["s_CT_SLOTS_B"] - addresses["s_CT_SLOTS_A"])),
            "slots_b_to_q_overlap_at_max_bytes": max(0, CAPACITY_BYTES - (addresses["s_CT_Q"] - addresses["s_CT_SLOTS_B"])),
        },
    }


def rss_bytes(pid: int) -> int | None:
    try:
        for line in pathlib.Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        pass
    return None


def run_node(mode: str, args: list[str], out: pathlib.Path, label: str,
             timeout_seconds: int = 180, rss_limit_bytes: int = 1024 ** 3) -> dict:
    stdout_path = out / f"{label}.stdout.jsonl"
    stderr_path = out / f"{label}.stderr.txt"
    command = ["node", "--expose-gc", "--max-old-space-size=256", "tests/stage02_b06_boundary_qa.mjs", mode, *args]
    started = time.monotonic()
    deadline = started + timeout_seconds
    peak = 0
    timed_out = False
    over_limit = False
    with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
        process = subprocess.Popen(command, cwd=ROOT, stdout=stdout, stderr=stderr,
                                   start_new_session=True, text=True)
        while process.poll() is None:
            current = rss_bytes(process.pid)
            if current is not None:
                peak = max(peak, current)
                if current > rss_limit_bytes:
                    over_limit = True
            if over_limit or time.monotonic() > deadline:
                timed_out = not over_limit
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                break
            time.sleep(0.05)
        try:
            code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            code = process.wait()
    receipt = {
        "command": command,
        "exit_code": code,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "watchdog_seconds": timeout_seconds,
        "rss_limit_bytes": rss_limit_bytes,
        "peak_sampled_rss_bytes": peak,
        "timed_out": timed_out,
        "rss_limit_exceeded": over_limit,
        "stdout_sha256": sha256(stdout_path.read_bytes()),
        "stderr_sha256": sha256(stderr_path.read_bytes()),
    }
    (out / f"{label}.receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    if code != 0 or timed_out or over_limit:
        raise RuntimeError(f"bounded Node run failed ({label}): " + json.dumps(receipt, separators=(",", ":")))
    return receipt


def parse_one_json_line(path: pathlib.Path) -> dict:
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) != 1:
        raise RuntimeError(f"expected exactly one JSON diagnostic line in {path.name}, got {len(lines)}")
    return json.loads(lines[0])


def compile_variant(wat_path: pathlib.Path, wasm_path: pathlib.Path, out: pathlib.Path) -> dict:
    compile_log = out / (wasm_path.stem + ".compile.txt")
    validate_log = out / (wasm_path.stem + ".validate.txt")
    try:
        with compile_log.open("w", encoding="utf-8") as log:
            subprocess.run(["wat2wasm", "--debug-names", str(wat_path), "-o", str(wasm_path)],
                           cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=60)
    except subprocess.CalledProcessError:
        print(compile_log.read_text(encoding="utf-8"), file=sys.stderr)
        raise
    with validate_log.open("w", encoding="utf-8") as log:
        subprocess.run(["wasm-validate", str(wasm_path)], cwd=ROOT,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=30)
    return {"wat_sha256": sha256(wat_path.read_bytes()), "wasm_sha256": sha256(wasm_path.read_bytes()),
            "wasm_bytes": wasm_path.stat().st_size}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir")
    args = parser.parse_args()

    os.chdir(ROOT)
    out = pathlib.Path(args.evidence_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    branch_name = subprocess.check_output(["git", "branch", "--show-current"], text=True).strip()
    head_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    source_blob = subprocess.check_output(["git", "rev-parse", "HEAD:oracle/normative_calendar_wide.wat"], text=True).strip()
    weave_blob = subprocess.check_output(["git", "rev-parse", "HEAD:tests/stage02_calendar_weave_independent_oracle.py"], text=True).strip()
    if source_blob != SOURCE_BLOB:
        raise RuntimeError(f"locked normative WAT blob changed: {source_blob}")
    if weave_blob != WEAVE_ORACLE_BLOB:
        raise RuntimeError(f"independent weave oracle blob changed: {weave_blob}")
    option_b_blob = subprocess.check_output(["git", "rev-parse", "HEAD:candidates/option-b/alias_safe_residue.wat"], text=True).strip()
    callsite_blob = subprocess.check_output(["git", "rev-parse", "HEAD:tests/run_stage02_b03_callsite_qa.py"], text=True).strip()
    adapter_blob = subprocess.check_output(["git", "rev-parse", "HEAD:tests/prepare_stage02_option_b_callsite.py"], text=True).strip()
    alias_blob = subprocess.check_output(["git", "rev-parse", "HEAD:tests/run_stage02_b03_alias_safe_qa.py"], text=True).strip()
    signed_blob = subprocess.check_output(["git", "rev-parse", "HEAD:tests/stage02_b03_signed_year_oracle.py"], text=True).strip()
    if (option_b_blob != OPTION_B_BLOB or callsite_blob != CALLSITE_GENERATOR_BLOB
            or adapter_blob != OPTION_B_ADAPTER_BLOB or alias_blob != ALIAS_SAFE_GENERATOR_BLOB
            or signed_blob != SIGNED_YEAR_ORACLE_BLOB):
        raise RuntimeError("pinned Option B candidate/generator/oracle drift")
    if os.environ.get("GITHUB_REF_NAME") and os.environ["GITHUB_REF_NAME"] != BRANCH:
        raise RuntimeError("workflow is not running on the exact WAT+Español branch")
    if os.environ.get("GITHUB_SHA") and os.environ["GITHUB_SHA"] != head_sha:
        raise RuntimeError("checkout HEAD does not match GITHUB_SHA")
    if branch_name != BRANCH:
        raise RuntimeError(f"wrong local branch: {branch_name}")

    expected, oracle_receipt = build_expected_bounded(out)
    # Prepare only: do not rerun the previously accepted B03 Native callsite test.
    callsite_qa.prepare(out)
    subprocess.run([sys.executable, "tests/prepare_stage02_option_b_callsite.py", str(out)],
                   cwd=ROOT, check=True, timeout=60)
    source = (out / "qa_callsite.wat").read_text(encoding="utf-8")
    historical_generated_hashes = {
        "qa_alias_safe.wat": HISTORICAL_QA_ALIAS_SAFE_WAT_SHA256,
        "qa_callsite_tmp8_baseline.wat": HISTORICAL_QA_CALLSITE_TMP8_WAT_SHA256,
        "qa_callsite.wat": HISTORICAL_QA_CALLSITE_WAT_SHA256,
    }
    for filename, expected_hash in historical_generated_hashes.items():
        actual_hash = sha256((out / filename).read_bytes())
        if actual_hash != expected_hash:
            raise RuntimeError(f"pinned historical Option B generator output drift: {filename} {actual_hash}")
    audit = json.loads((out / "callsite-audit.json").read_text(encoding="utf-8"))
    if audit.get("candidate_git_blob") != OPTION_B_BLOB or audit.get("residue_implementation") != "OPTION_B_LOCAL_LIMBS_LEGACY_CELL_ADAPTER":
        raise RuntimeError("generated QA module is not the pinned Option B local-limbs candidate")
    if "qa_log_reset" not in source or "qa_log_count" not in source or "qa_r_add_small" not in source:
        raise RuntimeError("Option B callsite instrumentation missing from temporary module")

    layout = assert_layout(source)
    instrumented = instrument_wat(source)
    variants = layout_variants(instrumented, out)
    layout["variant_layouts"] = {
        "baseline": {"s_WF_OUT": 213000, "s_CT_SLOTS_A": 1000000, "s_CT_SLOTS_B": 1020000},
        "output_only": {"s_WF_OUT": OUTPUT_BASE, "s_CT_SLOTS_A": 1000000, "s_CT_SLOTS_B": 1020000},
        "slots_only": {"s_WF_OUT": 213000, "s_CT_SLOTS_A": SLOTS_A_BASE, "s_CT_SLOTS_B": SLOTS_B_BASE},
        "repaired": {"s_WF_OUT": OUTPUT_BASE, "s_CT_SLOTS_A": SLOTS_A_BASE, "s_CT_SLOTS_B": SLOTS_B_BASE},
    }
    (out / "layout-and-guards.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")


    wabt_version = subprocess.check_output(["wat2wasm", "--version"], text=True).strip()
    compiled = {name: compile_variant(v["wat"], v["wasm"], out) for name, v in variants.items()}

    diagnostic_results = {}
    for name in ("baseline", "output_only", "slots_only"):
        run_node("diagnostic", [name, str(variants[name]["wasm"]), str(out / "boundary-expected.json")],
                 out, f"diagnostic-{name}", timeout_seconds=90)
        diagnostic_results[name] = parse_one_json_line(out / f"diagnostic-{name}.stdout.jsonl")

    baseline = diagnostic_results["baseline"]
    # Historical public-API OOB and instrumented closure trap are distinct observations.
    # This diagnostic directly calls build_year_structure_wide.
    if (baseline.get("success") is not False
            or baseline.get("structure_ptr") != 0
            or baseline.get("error") != "RuntimeError: unreachable"
            or "at s_ct_finish_closure " not in str(baseline.get("stack", ""))
            or "at s_wf_unrank3 " not in str(baseline.get("stack", ""))):
        raise RuntimeError("instrumented old layout did not reproduce the measured closure trap")
    baseline["historical_public_api_oob_reproduced"] = False
    baseline["instrumented_closure_trap_reproduced"] = True
    if not (0 < int(baseline.get("callsite_event_count", 0)) <= 131072):
        raise RuntimeError("baseline diagnostic did not record bounded Option B callsite events")
    trace = baseline.get("trace", [])
    if len(trace) < 16 or trace[3] != 5567 or trace[4] != 46 or trace[1] + trace[2] != trace[3]:
        raise RuntimeError("baseline closure trace does not match year 5001's measured suffix")
    if (trace[3] != 5567 or trace[4] != 46 or not (0 < trace[1] <= MAX_YEAR_LENGTH)
            or not (0 <= trace[2] < trace[3]) or trace[1] + trace[2] != trace[3]):
        raise RuntimeError("baseline year5001 closure suffix/position outside the locked 5778 contract")
    if trace[14] != 4416 or trace[15] != MAX_YEAR_LENGTH or trace[11] != 1040000 or trace[12] != 1100000:
        raise RuntimeError("baseline closure cell/capacity/scratch addresses differ from the locked layout")
    if trace[7] != 213000 or trace[8] != 233000 or trace[5] != 1000000 or trace[6] != 1020000:
        raise RuntimeError("baseline trace addresses differ from the locked memory map")
    if trace[17] != 0 or trace[18] != 1 or trace[19] != TRACE_RECORD_CAPACITY:
        raise RuntimeError("baseline address trace header invalid or overflowed")
    events = baseline.get("trace_events", [])
    if len(events) != trace[16]:
        raise RuntimeError("baseline trace event count does not match event records")
    wf_out_crossing = next((event for event in events
                            if event["function_id"] == 1 and event["index"] == 5000), None)
    # The failing execution enters closure before the main unrank loop reaches 5000.
    # Do not fabricate a function-1 event: require the measured function-3 write.
    if wf_out_crossing is not None and (
            wf_out_crossing["base"] != trace[7] or wf_out_crossing["address"] != trace[8]
            or wf_out_crossing["old_capacity"] != 5000):
        raise RuntimeError("baseline index-5000 main output store address mismatch")
    slot_crossings = [event for event in events
                      if event["function_id"] in (2, 4) and event["index"] == 5000]
    closure_output_crossings = [event for event in events
                                if event["function_id"] == 3 and event["index"] == 5000]
    if not closure_output_crossings or any(
            e["base"] != trace[7] or e["address"] != trace[8] or e["old_capacity"] != 5000
            for e in closure_output_crossings):
        raise RuntimeError("missing or incorrect measured closure output store into s_WF_COUNTS")
    expected_slot_crossings = {(4, trace[5], trace[6]), (2, trace[6], trace[11])}
    actual_slot_crossings = {(e["function_id"], e["base"], e["address"])
                             for e in slot_crossings if e["old_capacity"] == 5000}
    if not expected_slot_crossings.issubset(actual_slot_crossings):
        raise RuntimeError("missing measured A-to-B or B-to-Q closure slot crossing")
    if any(e["address"] != e["base"] + 5000 * I32_BYTES or e["old_capacity"] != 5000
           for e in slot_crossings):
        raise RuntimeError("incorrect closure slot crossing address or historical capacity")
    baseline["measured_store_boundaries"] = {
        "wf_out_index_5000": wf_out_crossing,
        "closure_output_index_5000": closure_output_crossings,
        "closure_slot_index_5000": slot_crossings,
        "closure_suffix_slots": trace[1],
        "closure_suffix_bytes": trace[13],
        "slot_capacity_overlap_bytes": max(0, trace[13] - 20000),
        "trace_event_count": trace[16],
    }
    diagnostic_results["baseline"]["derived_overlap"] = {
        "output_required_bytes": trace[3] * I32_BYTES,
        "output_reserved_bytes_before_counts": trace[8] - trace[7],
        "output_overlap_bytes": max(0, trace[3] * I32_BYTES - (trace[8] - trace[7])),
        "output_overlap_firstpos_bytes": max(0, trace[3] * I32_BYTES - (trace[9] - trace[7])),
        "output_overlap_lastpos_bytes": max(0, trace[3] * I32_BYTES - (trace[10] - trace[7])),
        "closure_suffix_required_bytes": trace[1] * I32_BYTES,
        "slots_a_to_b_stride_bytes": trace[6] - trace[5],
        "slots_a_to_b_overlap_bytes": max(0, trace[1] * I32_BYTES - (trace[6] - trace[5])),
        "slots_b_to_q_stride_bytes": trace[11] - trace[6],
        "slots_b_to_q_overlap_bytes": max(0, trace[1] * I32_BYTES - (trace[11] - trace[6])),
    }
    output_only_passes = diagnostic_results["output_only"].get("success") is True
    slots_only_passes = diagnostic_results["slots_only"].get("success") is True
    if output_only_passes and not slots_only_passes:
        classification = "OUTPUT_REGION_RELOCATION_ALONE_REMOVES_BASELINE_TRAP"
    elif slots_only_passes and not output_only_passes:
        classification = "CLOSURE_SLOT_RELOCATION_ALONE_REMOVES_BASELINE_TRAP"
    elif output_only_passes and slots_only_passes:
        classification = "EITHER_SINGLE_REGION_RELOCATION_REMOVES_BASELINE_TRAP"
    else:
        classification = "BOTH_RELOCATIONS_REQUIRED_OR_INTERACT; COMBINED_VARIANT_MUST_PASS"
    diagnostic_results["causal_classification"] = classification
    (out / "diagnostic-comparison.json").write_text(json.dumps(diagnostic_results, indent=2) + "\n", encoding="utf-8")

    run_node("full", [str(variants["repaired"]["wasm"]), str(out / "boundary-expected.json")],
             out, "boundary-full-native", timeout_seconds=180)
    full_lines = [line for line in (out / "boundary-full-native.stdout.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(full_lines) != 5:
        raise RuntimeError(f"full Native run must emit four case records plus one gate record; got {len(full_lines)}")
    full_records = [json.loads(line) for line in full_lines]
    gate = full_records[-1]
    case_records = full_records[:-1]
    expected_labels = ["previous-close", "current-open+1", "current-close", "next-open+1"]
    if [record.get("case") for record in case_records] != expected_labels:
        raise RuntimeError("full Native case order/identity mismatch")
    for record in case_records:
        for field in ["all_five_accessors_match", "full_weave_match", "guard_zones_intact", "year_length_bound_5778"]:
            if record.get(field) is not True:
                raise RuntimeError(f"full Native case {record.get('case')} missing {field}")
    if gate.get("gate") != "B06_BOUNDARY_FULL_WEAVE_AND_FIVE_FIELD_PASS" or gate.get("cases") != 4:
        raise RuntimeError("full boundary Native gate did not pass")

    files = [
        "oracle/normative_calendar_wide.wat",
        "tests/run_stage02_b03_alias_safe_qa.py",
        "tests/run_stage02_b03_callsite_qa.py",
        "tests/prepare_stage02_option_b_callsite.py",
        "tests/stage02_b03_signed_year_oracle.py",
        "tests/stage02_b06_boundary_oracle.py",
        "tests/stage02_calendar_weave_independent_oracle.py",
        "candidates/option-b/alias_safe_residue.wat",
        "tests/run_stage02_b06_boundary_qa.py",
        "tests/stage02_b06_boundary_qa.mjs",
        ".github/workflows/wat-stage02-weave-boundary-qa.yml",
    ]

    receipt = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "source_git_blob": source_blob,
        "weave_oracle_blob": weave_blob,
        "option_b_candidate_blob": OPTION_B_BLOB,
        "callsite_generator_blob": CALLSITE_GENERATOR_BLOB,
        "option_b_adapter_blob": OPTION_B_ADAPTER_BLOB,
        "historical_option_b_callsite_wasm_sha256": HISTORICAL_QA_CALLSITE_WASM_SHA256,
        "alias_safe_generator_blob": ALIAS_SAFE_GENERATOR_BLOB,
        "signed_year_oracle_blob": SIGNED_YEAR_ORACLE_BLOB,
        "wabt_version": wabt_version,
        "max_year_length": MAX_YEAR_LENGTH,
        "required_i32_buffer_bytes": CAPACITY_BYTES,
        "independent_oracle_build": oracle_receipt,
        "temporary_qa_only": True,
        "b03_native_reexecuted": False,
        "production_source_modified": False,
        "historical_failure_evidence": HISTORICAL_BOUNDARY_EVIDENCE,
        "trace_event_function_ids": {"1": "s_wf_unrank3.output", "2": "s_ct_finish_closure.nextBase",
                                      "3": "s_ct_finish_closure.WF_OUT", "4": "s_ct_finish_closure.slotBase"},
        "historical_failure_evidence": HISTORICAL_BOUNDARY_EVIDENCE,
        "merge_main_or_publication": False,
        "diagnostics": diagnostic_results,
        "compiled_variants": compiled,
        "full_native_gate": gate,
        "full_native_cases": case_records,
        "full_native_receipt": json.loads((out / "boundary-full-native.receipt.json").read_text(encoding="utf-8")),
        "stage02_accepted": False,
    }
    (out / "boundary-qa-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sums = []
    for relative in files:
        path = ROOT / relative
        sums.append(f"{sha256(path.read_bytes())}  source/{relative}")
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sums.append(f"{sha256(path.read_bytes())}  evidence/{path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps({"gate": gate["gate"], "cases": gate["cases"], "stage02_accepted": False,
                      "head_sha": head_sha, "repaired_wasm_sha256": compiled["repaired"]["wasm_sha256"]},
                     separators=(",", ":"), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("B06_BOUNDARY_QA_FAIL: " + str(exc), file=sys.stderr)
        raise
