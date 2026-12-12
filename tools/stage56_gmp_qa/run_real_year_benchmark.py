#!/usr/bin/env python3
"""Fail-fast paired BigInt/GMP real-year ranker benchmark; QA only."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
PHP_SCRIPT = ROOT / "tests" / "stage56_gmp_real_year_benchmark.php"
SOURCE_COMMIT = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
CALCULATION_JDN = -13334246
PROJECT = "PC-BRANCH-PHP-MALAY"
RSS_LIMIT_KIB = 524288
PHP_PEAK_LIMIT_BYTES = 536870912
PROCESS_TIMEOUT_SECONDS = 900

class CampaignFailure(RuntimeError):
    pass

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def canonical_json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")

def read_json(path: Path) -> object:
    return json.loads(path.read_bytes())

def require(condition: bool, message: str) -> None:
    if not condition:
        raise CampaignFailure(message)

def verify_provenance(directory: Path, input_path: Path, expected_sha: str) -> dict:
    raw = input_path.read_bytes()
    require(sha256_bytes(raw) == expected_sha, "REFERENCE_INPUT_SHA_MISMATCH")
    sidecar = input_path.with_suffix(input_path.suffix + ".sha256")
    require(sidecar.read_text(encoding="utf-8") == f"{expected_sha}  {input_path.name}\n",
            "REFERENCE_INPUT_SIDECAR_MISMATCH")
    data = json.loads(raw)
    require(data.get("project_id") == PROJECT, "REFERENCE_PROJECT_ID")
    require(data.get("status") == "EXTERNAL_REFERENCE_NOT_PHP_PROVIDER", "REFERENCE_SOURCE_STATUS")
    require(data.get("calculation_jdn") == CALCULATION_JDN, "REFERENCE_CALCULATION_JDN")
    require(data.get("source", {}).get("source_commit") == SOURCE_COMMIT, "REFERENCE_SOURCE_COMMIT")
    require(data.get("source", {}).get("kind") == "external_canonical_reference", "REFERENCE_SOURCE_KIND")
    require(sha256_bytes(canonical_json(data.get("year5000_anchor"))) ==
            data.get("source", {}).get("anchor_sha256"), "REFERENCE_ANCHOR_SHA")
    gate = read_json(directory / "independent-scroll-gates.json")
    semantic = read_json(directory / "external-semantic-differential.json")
    require(gate.get("status") == "INDEPENDENT_SCROLL_GATES_PASS_NOT_PHP_PRODUCTION" and
            gate.get("checked_gate_positions") == 27 and
            gate.get("php_real_year_profiles") == 0, "SCROLL_GATE_REPORT")
    require(semantic.get("status") == "EXTERNAL_SEMANTIC_DIFFERENTIAL_PASS_NOT_PHP_B5" and
            semantic.get("source_commit") == SOURCE_COMMIT and
            semantic.get("calculation_jdn") == CALCULATION_JDN and
            semantic.get("reference_sha256") == expected_sha and
            all(y.get("complete_month_weave_equal") is True for y in semantic.get("years", [])),
            "EXTERNAL_SEMANTIC_REPORT")
    require([y.get("number") for y in data.get("years", [])] == [4999, 5000, 5001],
            "REFERENCE_YEAR_SEQUENCE")
    return data

def parse_max_rss(time_text: str) -> int:
    match = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", time_text)
    if not match:
        raise CampaignFailure("GNU_TIME_MAX_RSS_MISSING")
    return int(match.group(1))

def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")

def run_one(input_path: Path, input_sha: str, output_dir: Path, benchmark_sha: str,
            year: int, mode: str, repetition: int, pair_order: int) -> dict:
    key = f"year{year}_{mode}_rep{repetition}"
    stdout_path = output_dir / f"{key}.stdout.jsonl"
    stderr_path = output_dir / f"{key}.stderr.txt"
    exit_path = output_dir / f"{key}.exit.txt"
    time_path = output_dir / f"{key}.time.txt"
    meta_path = output_dir / f"{key}.meta.json"
    command = [
        "/usr/bin/time", "-v", "-o", str(time_path),
        "timeout", "--signal=TERM", "--kill-after=5", f"{PROCESS_TIMEOUT_SECONDS}s",
        "php", "-d", "memory_limit=512M", "-d", "opcache.enable_cli=0",
        str(PHP_SCRIPT), str(input_path), input_sha, str(year), mode,
        str(repetition), str(pair_order), benchmark_sha,
    ]
    started = datetime.now(timezone.utc).isoformat()
    monotonic_start = time.monotonic()
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", env={**os.environ, "LC_ALL": "C", "TZ": "UTC"})
    elapsed = time.monotonic() - monotonic_start
    finished = datetime.now(timezone.utc).isoformat()
    write_text(stdout_path, completed.stdout)
    write_text(stderr_path, completed.stderr)
    write_text(exit_path, f"{completed.returncode}\n")
    write_text(meta_path, json.dumps({
        "command": command, "started_utc": started, "finished_utc": finished,
        "wrapper_wall_seconds": elapsed, "exit_code": completed.returncode,
    }, sort_keys=True, indent=2) + "\n")
    require(time_path.exists(), f"{key}_TIME_FILE_MISSING")
    time_text = time_path.read_text(encoding="utf-8", errors="replace")
    rss_kib = parse_max_rss(time_text)
    require(completed.returncode == 0, f"{key}_EXIT_{completed.returncode}: {completed.stderr[-1000:]}")
    require(completed.stderr == "", f"{key}_STDERR_NOT_EMPTY")
    require(elapsed <= PROCESS_TIMEOUT_SECONDS + 10, f"{key}_EXTERNAL_TIMEOUT_BOUND")
    lines = completed.stdout.splitlines()
    require(len(lines) == 1, f"{key}_STDOUT_LINE_COUNT_{len(lines)}")
    record = json.loads(lines[0])
    require(record.get("status") == "PASS" and record.get("project_id") == PROJECT, f"{key}_PHP_STATUS")
    require(record.get("benchmark_source_sha") == benchmark_sha, f"{key}_SOURCE_SHA")
    require(record.get("input_sha256") == input_sha and record.get("source_commit") == SOURCE_COMMIT,
            f"{key}_INPUT_PROVENANCE")
    require(record.get("calculation_jdn") == CALCULATION_JDN, f"{key}_CALCULATION_CONTEXT")
    require(record.get("year") == year and record.get("mode") == mode and
            record.get("repetition") == repetition and record.get("pair_order") == pair_order,
            f"{key}_IDENTITY")
    require(record.get("php_version") == "8.3.37" and record.get("php_int_size") == 8,
            f"{key}_PHP_RUNTIME")
    require(record.get("gmp_extension_loaded") is True and isinstance(record.get("gmp_version"), str) and
            record.get("gmp_version") != "", f"{key}_GMP_RUNTIME")
    require(record.get("gmp_row_experiment") is (mode == "gmp") and record.get("fallback_used") is False,
            f"{key}_GMP_MODE_OR_FALLBACK")
    require(record.get("roundtrip") is True, f"{key}_ROUNDTRIP")
    require(record.get("memory_limit") == "512M" and record.get("opcache_enable_cli") == "0",
            f"{key}_PHP_LIMITS")
    require(record.get("peak_php_bytes", PHP_PEAK_LIMIT_BYTES + 1) <= PHP_PEAK_LIMIT_BYTES,
            f"{key}_PHP_PEAK_LIMIT")
    require(rss_kib <= RSS_LIMIT_KIB, f"{key}_OS_RSS_LIMIT_{rss_kib}")
    require(record.get("total_seconds", PROCESS_TIMEOUT_SECONDS + 1) <= PROCESS_TIMEOUT_SECONDS,
            f"{key}_PHP_TIME_LIMIT")
    for field in ("count_seconds", "rank_seconds", "unrank_seconds", "total_seconds"):
        require(isinstance(record.get(field), (int, float)) and record[field] >= 0,
                f"{key}_{field.upper()}")
    for field in ("count_decimal", "rank_decimal"):
        require(isinstance(record.get(field), str) and re.fullmatch(r"[1-9][0-9]*", record[field]),
                f"{key}_{field.upper()}")
    for field in ("count_sha256", "rank_sha256", "unrank_sha256"):
        require(isinstance(record.get(field), str) and re.fullmatch(r"[a-f0-9]{64}", record[field]),
                f"{key}_{field.upper()}")
    record["os_max_rss_kib"] = rss_kib
    record["wrapper_wall_seconds"] = elapsed
    write_text(output_dir / f"{key}.result.json", json.dumps(record, sort_keys=True, indent=2) + "\n")
    return record

def compare_pair(bigint: dict, gmp: dict, year: int, repetition: int) -> dict:
    for field in ("count_decimal", "rank_decimal", "count_sha256", "rank_sha256", "unrank_sha256"):
        require(bigint[field] == gmp[field], f"PAIR_MISMATCH_YEAR{year}_REP{repetition}_{field}")
    require(bigint["roundtrip"] is True and gmp["roundtrip"] is True, f"PAIR_ROUNDTRIP_YEAR{year}_REP{repetition}")
    return {
        "year": year, "repetition": repetition, "semantic_equal": True,
        "count_decimal": bigint["count_decimal"], "rank_decimal": bigint["rank_decimal"],
        "unrank_sha256": bigint["unrank_sha256"],
        "bigint_total_seconds": bigint["total_seconds"], "gmp_total_seconds": gmp["total_seconds"],
        "bigint_os_max_rss_kib": bigint["os_max_rss_kib"], "gmp_os_max_rss_kib": gmp["os_max_rss_kib"],
    }

def build_summary(records: list[dict], pairs: list[dict], input_sha: str, benchmark_sha: str) -> dict:
    require(len(records) == 18 and len(pairs) == 9, "INCOMPLETE_PROCESS_OR_PAIR_COUNT")
    by_year: dict[int, dict[str, list[dict]]] = {
        year: {"bigint": [], "gmp": []} for year in (4999, 5000, 5001)
    }
    for record in records:
        by_year[record["year"]][record["mode"]].append(record)
    years = []
    failures = []
    for year in (4999, 5000, 5001):
        baseline = by_year[year]["bigint"]
        candidate = by_year[year]["gmp"]
        require(len(baseline) == 3 and len(candidate) == 3, f"YEAR{year}_REPETITION_COUNT")
        total_base = statistics.median(x["total_seconds"] for x in baseline)
        total_gmp = statistics.median(x["total_seconds"] for x in candidate)
        speedup = 1.0 - (total_gmp / total_base)
        stage_medians = {}
        for stage in ("count_seconds", "rank_seconds", "unrank_seconds"):
            base_median = statistics.median(x[stage] for x in baseline)
            gmp_median = statistics.median(x[stage] for x in candidate)
            ratio = gmp_median / base_median if base_median else (1.0 if gmp_median == 0 else math.inf)
            stage_medians[stage] = {"bigint": base_median, "gmp": gmp_median, "ratio": ratio}
            if ratio > 1.05:
                failures.append(f"YEAR{year}_{stage}_REGRESSION_GT_5_PERCENT")
        max_base_rss = max(x["os_max_rss_kib"] for x in baseline)
        max_gmp_rss = max(x["os_max_rss_kib"] for x in candidate)
        max_php_base = max(x["peak_php_bytes"] for x in baseline)
        max_php_gmp = max(x["peak_php_bytes"] for x in candidate)
        if total_gmp > 0.90 * total_base:
            failures.append(f"YEAR{year}_TOTAL_SPEEDUP_BELOW_10_PERCENT")
        if max_gmp_rss > max_base_rss:
            failures.append(f"YEAR{year}_OS_RSS_REGRESSION")
        if max_php_gmp > max_php_base:
            failures.append(f"YEAR{year}_PHP_PEAK_REGRESSION")
        if year == 5001 and total_gmp > 810:
            failures.append("YEAR5001_GMP_MEDIAN_ABOVE_810_SECONDS")
        years.append({
            "year": year, "repetitions_per_mode": 3,
            "bigint_median_total_seconds": total_base,
            "gmp_median_total_seconds": total_gmp,
            "gmp_speedup_fraction": speedup,
            "stage_medians": stage_medians,
            "bigint_max_os_rss_kib": max_base_rss,
            "gmp_max_os_rss_kib": max_gmp_rss,
            "bigint_max_php_peak_bytes": max_php_base,
            "gmp_max_php_peak_bytes": max_php_gmp,
            "criteria_pass": not any(x.startswith(f"YEAR{year}_") for x in failures),
        })
    return {
        "project_id": PROJECT,
        "status": "PASS" if not failures else "FAIL",
        "scope": "GMP row ranker vs BigInt on pinned external canonical year structures; NOT PHP production provider benchmark",
        "benchmark_source_sha": benchmark_sha,
        "input_sha256": input_sha,
        "source_commit": SOURCE_COMMIT,
        "calculation_jdn": CALCULATION_JDN,
        "expected_processes": 18,
        "completed_processes": len(records),
        "paired_comparisons": pairs,
        "years": years,
        "failures": failures,
        "stage56_accepted": False,
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--benchmark-source-sha", required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    pairs: list[dict] = []
    summary_path = args.output_dir / "campaign-summary.json"
    try:
        require(re.fullmatch(r"[a-f0-9]{64}", args.input_sha256) is not None, "INPUT_SHA_FORMAT")
        require(re.fullmatch(r"[a-f0-9]{40}", args.benchmark_source_sha) is not None, "SOURCE_SHA_FORMAT")
        data = verify_provenance(args.input.parent, args.input, args.input_sha256)
        write_text(args.output_dir / "benchmark-input.sha256", args.input_sha256 + "\n")
        write_text(args.output_dir / "benchmark-source.sha", args.benchmark_source_sha + "\n")

        schedule = [
            (1, 4999, ("bigint", "gmp")),
            (1, 5000, ("gmp", "bigint")),
            (1, 5001, ("bigint", "gmp")),
            (2, 4999, ("gmp", "bigint")),
            (2, 5000, ("bigint", "gmp")),
            (2, 5001, ("gmp", "bigint")),
            (3, 4999, ("bigint", "gmp")),
            (3, 5000, ("gmp", "bigint")),
            (3, 5001, ("bigint", "gmp")),
        ]
        for repetition, year, modes in schedule:
            pair: dict[str, dict] = {}
            for pair_order, mode in enumerate(modes, start=1):
                record = run_one(
                    args.input, args.input_sha256, args.output_dir, args.benchmark_source_sha,
                    year, mode, repetition, pair_order,
                )
                records.append(record)
                pair[mode] = record
            pair_result = compare_pair(pair["bigint"], pair["gmp"], year, repetition)
            pairs.append(pair_result)
            write_text(args.output_dir / "completed-pairs.json",
                       json.dumps(pairs, sort_keys=True, indent=2) + "\n")

        summary = build_summary(records, pairs, args.input_sha256, args.benchmark_source_sha)
        write_text(summary_path, json.dumps(summary, sort_keys=True, indent=2) + "\n")
        if summary["status"] != "PASS":
            raise CampaignFailure("BENCHMARK_CRITERIA_FAILED:" + ",".join(summary["failures"]))
        print(json.dumps({
            "status": "PASS", "processes": 18, "pairs": 9,
            "years": summary["years"], "stage56_accepted": False,
        }, sort_keys=True))
        return 0
    except Exception as error:
        failure = {
            "project_id": PROJECT,
            "status": "INCONCLUSIVE" if len(records) < 18 else "FAIL",
            "failure": f"{type(error).__name__}: {error}",
            "benchmark_source_sha": args.benchmark_source_sha,
            "input_sha256": args.input_sha256,
            "source_commit": SOURCE_COMMIT,
            "calculation_jdn": CALCULATION_JDN,
            "expected_processes": 18,
            "completed_processes": len(records),
            "completed_pairs": pairs,
            "stage56_accepted": False,
        }
        write_text(summary_path, json.dumps(failure, sort_keys=True, indent=2) + "\n")
        print(json.dumps(failure, sort_keys=True), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
