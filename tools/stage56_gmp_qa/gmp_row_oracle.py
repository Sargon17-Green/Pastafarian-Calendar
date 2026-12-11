#!/usr/bin/env python3
"""Independent Python-int/math.comb oracle for the opt-in GMP row candidate."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import resource
import subprocess
import sys
from pathlib import Path

sys.set_int_max_str_digits(0)

ROOT = Path(__file__).resolve().parents[2]
PHP_TEST = ROOT / "tests" / "stage56_gmp_row_candidate.php"
RSS_LIMIT_KIB = 512 * 1024
TIME_LIMIT_SECONDS = 900


def canonical_row_sha(row: list[int]) -> str:
    digest = hashlib.sha256()
    for value in row:
        text = str(value)
        digest.update(str(len(text)).encode("ascii"))
        digest.update(b":")
        digest.update(text.encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def independent_rows(lengths: list[int]) -> tuple[list[dict[str, object]], int]:
    """Recompute every cell using Python integers and math.comb, one row at a time."""
    month_count = len(lengths)
    q_maxima = [lengths[0]]
    for length in lengths[1:]:
        q_maxima.append(q_maxima[-1] + length - 1)

    rows: list[dict[str, object] | None] = [None] * month_count
    following = [1] * (q_maxima[-1] + 1)
    rows[-1] = {
        "index": month_count - 1,
        "qmax": q_maxima[-1],
        "cells": len(following),
        "sha256": canonical_row_sha(following),
    }

    for index in range(month_count - 2, -1, -1):
        next_length = lengths[index + 1]
        q_max = q_maxima[index]
        current = [0] * (q_max + 1)
        cumulative = 0
        weight = 1
        for q in range(1, q_max + 1):
            r = q - 1
            if r == 0:
                coefficient = 1
            elif next_length > 1:
                coefficient = math.comb(next_length + r - 2, r)
            else:
                coefficient = 0
            if weight != coefficient:
                raise AssertionError(f"independent binomial recurrence mismatch at row={index}, q={q}")
            target = next_length + r
            if target >= len(following):
                raise AssertionError(f"suffix target outside following row at row={index}, q={q}")
            cumulative += coefficient * following[target]
            current[q] = cumulative
            numerator = next_length + r - 1
            denominator = r + 1
            product = weight * numerator
            if product % denominator:
                raise AssertionError(f"nonexact independent weight update at row={index}, q={q}")
            weight = product // denominator
        rows[index] = {
            "index": index,
            "qmax": q_max,
            "cells": len(current),
            "sha256": canonical_row_sha(current),
        }
        following = current

    complete = [row for row in rows if row is not None]
    return complete, following[-1]


def expected_vectors() -> dict[str, list[int]]:
    vectors: dict[str, list[int]] = {}
    for m in range(1, 5):
        for counts in itertools.product((1, 2, 3), repeat=m):
            key = f"small_{m}_" + "_".join(map(str, counts))
            vectors[key] = list(counts)
    vectors["months34"] = [4] * 34
    vectors["months45"] = [4] * 45
    vectors["months46"] = [4] * 46
    vectors["synthetic_days4126_months34"] = [123] * 33 + [67]
    vectors["synthetic_days4244_months45"] = [94] * 44 + [108]
    vectors["synthetic_days5567_months46"] = [121] * 45 + [122]
    vectors["maximum_5778_days"] = [123] * 44 + [122] * 3
    return vectors


def main() -> int:
    command = ["php", "-d", "memory_limit=512M", str(PHP_TEST)]
    process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        stdout, stderr = process.communicate(timeout=TIME_LIMIT_SECONDS)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
        raise SystemExit("GMP_ROW_CANDIDATE_TIMEOUT_900S")

    if process.returncode != 0:
        raise SystemExit(f"GMP_ROW_CANDIDATE_EXIT_{process.returncode}\n{stderr}\n{stdout}")
    if stderr:
        raise SystemExit(f"GMP_ROW_CANDIDATE_STDERR_NOT_EMPTY\n{stderr}")

    max_rss_kib = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    if max_rss_kib > RSS_LIMIT_KIB:
        raise SystemExit(f"GMP_ROW_CANDIDATE_RSS_LIMIT_{max_rss_kib}>{RSS_LIMIT_KIB}")

    actual: dict[str, dict[str, object]] = {}
    summary: dict[str, object] | None = None
    for line in stdout.splitlines():
        record = json.loads(line)
        if record.get("type") == "row_set":
            key = record["id"]
            if key in actual:
                raise SystemExit(f"DUPLICATE_ROW_SET_{key}")
            actual[key] = record
        elif record.get("type") == "summary":
            if summary is not None:
                raise SystemExit("DUPLICATE_SUMMARY")
            summary = record
        else:
            raise SystemExit("UNKNOWN_PHP_OUTPUT_RECORD")

    expected = expected_vectors()
    if set(actual) != set(expected):
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        raise SystemExit(f"ROW_SET_KEYS_MISMATCH missing={missing} extra={extra}")

    total_cells = 0
    for key, lengths in expected.items():
        record = actual[key]
        if record["lengths"] != lengths:
            raise SystemExit(f"LENGTHS_MISMATCH_{key}")
        expected_rows, expected_total = independent_rows(lengths)
        if record["total"] != str(expected_total):
            raise SystemExit(f"TOTAL_MISMATCH_{key}")
        if record["rows"] != expected_rows:
            raise SystemExit(f"DP_CELL_ROW_DIGEST_MISMATCH_{key}")
        total_cells += sum(int(row["cells"]) for row in expected_rows)

    if summary is None:
        raise SystemExit("SUMMARY_MISSING")
    expected_summary = {
        "small_vectors": 120,
        "small_words": 3940,
        "month_shape_samples": 9,
        "max_days": 5778,
        "ranker_wrapper_words": 1301,
        "status": "PASS",
    }
    for key, value in expected_summary.items():
        if summary.get(key) != value:
            raise SystemExit(f"SUMMARY_MISMATCH_{key}")
    if int(summary.get("small_dp_cells_compared", 0)) <= 0:
        raise SystemExit("SMALL_DP_CELL_COMPARISON_MISSING")

    print(
        "STAGE56_GMP_ROW_ORACLE "
        f"row_sets={len(expected)} "
        f"cells={total_cells} "
        f"small_vectors={summary['small_vectors']} "
        f"small_words={summary['small_words']} "
        f"month_shape_samples={summary['month_shape_samples']} "
        f"max_days=5778 "
        f"php_peak_rss_kib={max_rss_kib} "
        "status=PASS"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
