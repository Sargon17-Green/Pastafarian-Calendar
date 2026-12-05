#!/usr/bin/env python3
"""QA-only synthetic GMP adapter parity gate. No production/provider/year execution."""
from __future__ import annotations

import functools
import hashlib
import itertools
import json
import math
import os
import pathlib
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
QA_DIR = ROOT / "tools" / "stage56_gmp_qa"
BIGINT = ROOT / "src" / "BigInt.php"
ADAPTER = QA_DIR / "provider_gmp_adapter.php"
WORKER = QA_DIR / "source_shape_gmp_worker.php"

LOCKS = {
    "src/BigInt.php": "049bdf73242b24a51357da1ab832df6c92c69d83",
    "tools/stage56_gmp_qa/provider_gmp_adapter.php": "df4df92059bb448067d85fea2d620e3ae037330b",
    "tools/stage56_gmp_qa/source_shape_gmp_worker.php": "09fbb522f1d1c7c0333e1484d26090380ee1d8c1",
}
WORKER_SHA256 = "d5d60ffdfb94540f3db56a6d220f8ea65a9e6ee7264f0016ed609ab57409803a"
MAX_STATE_PRODUCT = 2_000_000
MAX_REACHED_STATES = 200_000
MAX_TOTAL = 48
MEMORY_LIMIT = 512 * 1024 * 1024
TIMEOUT_SECONDS = 240
SHAPES = [
    [4, 4, 4],
    [4, 5, 4, 5],
    [4, 5, 4, 5, 4, 5],
    [5, 5, 5, 5, 5, 5, 5, 5],
]

PHP_RUNNER = r'''<?php
declare(strict_types=1);
require $argv[1] . '/src/BigInt.php';
require $argv[2] . '/provider_gmp_adapter.php';
$input = json_decode(stream_get_contents(STDIN), true, 512, JSON_THROW_ON_ERROR);
if (!extension_loaded('gmp')) {
    fwrite(STDERR, "GMP_MISSING\n");
    exit(77);
}
$out = [
    'status' => 'SYNTHETIC_GMP_ADAPTER_PARITY_PASS',
    'cases' => [],
    'negative_controls' => [],
    'php' => PHP_VERSION,
    'php_int_size' => PHP_INT_SIZE,
    'gmp' => phpversion('gmp'),
    'gmp_library' => defined('GMP_VERSION') ? GMP_VERSION : null,
];
foreach ($input['cases'] as $case) {
    $lengths = $case['lengths'];
    $adapter = new Stage56GmpQaAdapter();
    $count = $adapter->count($lengths)->toString();
    $ranked = [];
    foreach ($case['words'] as $word) {
        $ranked[] = $adapter->rank($lengths, $word)->toString();
    }
    $unranked = [];
    foreach ($case['ranks'] as $rank) {
        $unranked[] = $adapter->unrank(
            $lengths,
            \Pastafari\Stage01\BigInt::fromString($rank)
        );
    }
    $out['cases'][] = [
        'lengths' => $lengths,
        'count' => $count,
        'rank' => $ranked,
        'unrank' => $unranked,
    ];
}
$base = [4, 4, 4];
$negativeAdapter = new Stage56GmpQaAdapter();
$negative = [];
$expect = static function (string $label, string $expected, callable $action) use (&$negative): void {
    try {
        $action();
    } catch (InvalidArgumentException $error) {
        if ($error->getMessage() !== $expected) {
            throw new RuntimeException(
                'NEGATIVE_WRONG_EXCEPTION ' . $label . ' got=' . $error->getMessage()
            );
        }
        $negative[$label] = $error->getMessage();
        return;
    }
    throw new RuntimeException('NEGATIVE_ACCEPTED ' . $label);
};
$expect('length_below_adapter_minimum', 'QA_GMP_LENGTH',
    static fn() => $negativeAdapter->count([4, 4, 3]));
$expect('unlisted_synthetic_shape', 'QA_GMP_UNQUALIFIED_SHAPE',
    static fn() => $negativeAdapter->count([4, 4, 4, 4, 4, 4, 4, 4, 4]));
$expect('zero_rank', 'QA_GMP_RANK_RANGE',
    static fn() => $negativeAdapter->unrank($base, \Pastafari\Stage01\BigInt::fromString('0')));
$count = $negativeAdapter->count($base)->toString();
$tooHigh = gmp_strval(gmp_add(gmp_init($count, 10), 1), 10);
$expect('rank_above_count', 'QA_GMP_RANK_RANGE',
    static fn() => $negativeAdapter->unrank($base, \Pastafari\Stage01\BigInt::fromString($tooHigh)));
$expect('wrong_word_depth', 'QA_GMP_WORD_DEPTH',
    static fn() => $negativeAdapter->rank($base, [1]));
$expect('wrong_multiplicity', 'QA_GMP_MULTIPLICITY',
    static fn() => $negativeAdapter->rank($base, array_fill(0, 12, 1)));
$expect('invalid_month_id', 'QA_GMP_WORD_ID',
    static fn() => $negativeAdapter->rank($base, [0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3]));
$expect('first_last_order_violation', 'QA_GMP_OCCURRENCE_ORDER',
    static fn() => $negativeAdapter->rank($base, [2, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3]));
$out['negative_controls'] = $negative;
$out['php_memory_peak_bytes'] = memory_get_peak_usage(true);
echo json_encode($out, JSON_THROW_ON_ERROR);
'''

def emit(record: dict) -> None:
    print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def source_lock() -> dict:
    result = {}
    for relative, expected in LOCKS.items():
        data = (ROOT / relative).read_bytes()
        actual = git_blob_sha(data)
        if actual != expected:
            raise RuntimeError(
                f"SOURCE_BLOB_MISMATCH {relative} expected={expected} actual={actual}"
            )
        result[relative] = {
            "git_blob_sha1": actual,
            "sha256": sha256(data),
            "bytes": len(data),
        }
    worker_data = WORKER.read_bytes()
    if sha256(worker_data) != WORKER_SHA256:
        raise RuntimeError("WORKER_SHA256_MISMATCH")
    return result

class Oracle:
    """Memoized legal-transition oracle; no candidate row recurrence or GMP."""
    def __init__(self, lengths: list[int]):
        if not 3 <= len(lengths) <= 8:
            raise ValueError("oracle shape count")
        if any(type(x) is not int or not 4 <= x <= 12 for x in lengths):
            raise ValueError("oracle shape length")
        if sum(lengths) > MAX_TOTAL:
            raise ValueError("oracle total bound")
        product = math.prod(x + 1 for x in lengths)
        if product > MAX_STATE_PRODUCT:
            raise ValueError("oracle state-product budget")
        self.lengths = tuple(lengths)
        self.count = functools.lru_cache(maxsize=None)(self._count)
        self.state_product = product

    def step(self, state: tuple[int, ...], symbol: int):
        if type(symbol) is not int or not 0 <= symbol < len(state) or state[symbol] == 0:
            return None
        # A symbol cannot start before all lower IDs have started.
        if state[symbol] == self.lengths[symbol] and any(
            state[j] == self.lengths[j] for j in range(symbol)
        ):
            return None
        # A symbol cannot end while a lower ID still has occurrences remaining.
        if state[symbol] == 1 and any(state[:symbol]):
            return None
        updated = list(state)
        updated[symbol] -= 1
        return tuple(updated)

    def _count(self, state: tuple[int, ...]) -> int:
        if not any(state):
            return 1
        total = 0
        for symbol in range(len(state)):
            next_state = self.step(state, symbol)
            if next_state is not None:
                total += self.count(next_state)
        return total

    def rank(self, word: list[int]) -> int:
        if len(word) != sum(self.lengths):
            raise ValueError("oracle word depth")
        state = self.lengths
        rank = 1
        for chosen in word:
            for smaller in range(chosen):
                branch = self.step(state, smaller)
                if branch is not None:
                    rank += self.count(branch)
            state = self.step(state, chosen)
            if state is None:
                raise ValueError("oracle invalid word")
        if any(state):
            raise ValueError("oracle incomplete word")
        return rank

    def unrank(self, rank: int) -> list[int]:
        total = self.count(self.lengths)
        if not 1 <= rank <= total:
            raise ValueError("oracle rank range")
        state = self.lengths
        word = []
        while any(state):
            for symbol in range(len(state)):
                branch = self.step(state, symbol)
                if branch is None:
                    continue
                block = self.count(branch)
                if rank <= block:
                    word.append(symbol)
                    state = branch
                    break
                rank -= block
            else:
                raise RuntimeError("oracle unrank exhausted")
        if rank != 1:
            raise RuntimeError("oracle residual rank")
        return word

def brute_words(lengths: list[int]) -> list[list[int]]:
    """Enumerate all multiset words, then filter first/last occurrence order."""
    remaining = list(lengths)
    word: list[int] = []
    accepted: list[list[int]] = []
    n = len(lengths)

    def visit():
        if not any(remaining):
            first = [-1] * n
            last = [-1] * n
            for position, symbol in enumerate(word):
                if first[symbol] < 0:
                    first[symbol] = position
                last[symbol] = position
            if all(first[i] < first[i + 1] and last[i] < last[i + 1]
                   for i in range(n - 1)):
                accepted.append(word.copy())
            return
        for symbol in range(n):
            if remaining[symbol]:
                remaining[symbol] -= 1
                word.append(symbol)
                visit()
                word.pop()
                remaining[symbol] += 1

    visit()
    return accepted

def sample_ranks(oracle: Oracle, total: int) -> list[int]:
    ranks = {1, min(2, total), max(1, total - 1), total, (total + 1) // 2}
    for numerator in range(1, 8):
        ranks.add(1 + (total - 1) * numerator // 8)

    # Add neighbors of sibling-block boundaries on the median oracle path.
    state = oracle.lengths
    median = oracle.unrank((total + 1) // 2)
    offset = 0
    for chosen in median:
        for smaller in range(chosen):
            branch = oracle.step(state, smaller)
            if branch is not None:
                offset += oracle.count(branch)
                for candidate in (offset, offset + 1):
                    if 1 <= candidate <= total:
                        ranks.add(candidate)
        state = oracle.step(state, chosen)
        if state is None:
            raise RuntimeError("oracle median path invalid")
    return sorted(ranks)

def build_cases() -> tuple[list[dict], dict]:
    cases = []
    oracle_meta = []
    found_large = False
    for index, lengths in enumerate(SHAPES):
        oracle = Oracle(lengths)
        total = oracle.count(oracle.lengths)
        states = oracle.count.cache_info().currsize
        if states > MAX_REACHED_STATES:
            raise RuntimeError(f"ORACLE_REACHED_STATE_BUDGET {lengths} {states}")
        if total > 2**64 - 1:
            found_large = True

        if index == 0:
            words = brute_words(lengths)
            if len(words) != total:
                raise RuntimeError("BRUTE_ORACLE_COUNT_MISMATCH")
            for rank, word in enumerate(words, 1):
                if oracle.unrank(rank) != word or oracle.rank(word) != rank:
                    raise RuntimeError("BRUTE_ORACLE_ORDER_MISMATCH")
            ranks = list(range(1, total + 1))
            selected_words = words
            mode = "exhaustive_all_ranks"
        else:
            ranks = sample_ranks(oracle, total)
            selected_words = [oracle.unrank(rank) for rank in ranks]
            if any(oracle.rank(word) != rank
                   for rank, word in zip(ranks, selected_words)):
                raise RuntimeError("ORACLE_SAMPLE_ROUNDTRIP_MISMATCH")
            mode = "deterministic_quantiles_and_branch_boundaries"

        adapter_words = [[symbol + 1 for symbol in word] for word in selected_words]
        key = sha256(",".join(map(str, lengths)).encode("ascii"))
        count_digest = sha256(json.dumps(str(total), separators=(",", ":")).encode("ascii"))
        cases.append({
            "lengths": lengths,
            "ranks": [str(rank) for rank in ranks],
            "words": adapter_words,
        })
        oracle_meta.append({
            "lengths": lengths,
            "count": str(total),
            "count_digits": len(str(total)),
            "count_above_uint64": total > 2**64 - 1,
            "state_product_upper_bound": oracle.state_product,
            "reachable_oracle_states": states,
            "rank_unrank_pairs": len(ranks),
            "mode": mode,
            "synthetic_allowlist_key_sha256": key,
            "independent_count_sha256": count_digest,
        })
        oracle.count.cache_clear()

    if not found_large:
        raise RuntimeError("NO_SYNTHETIC_COUNT_ABOVE_UINT64")
    return cases, {
        "algorithm": "memoized legal single-symbol transitions over remaining multiplicities",
        "independent_bruteforce_shape": SHAPES[0],
        "independent_bruteforce_count": 1301,
        "state_product_limit": MAX_STATE_PRODUCT,
        "reached_state_limit": MAX_REACHED_STATES,
        "shapes": oracle_meta,
    }

def build_runtime_adapter(cases: list[dict], outdir: pathlib.Path) -> tuple[pathlib.Path, dict]:
    original = ADAPTER.read_text(encoding="utf-8")
    if git_blob_sha(original.encode("utf-8")) != LOCKS["tools/stage56_gmp_qa/provider_gmp_adapter.php"]:
        raise RuntimeError("ADAPTER_SOURCE_CHANGED")
    marker = "    private const COUNTS = ["
    start = original.find(marker)
    end0 = original.find("    ];", start)
    if start < 0 or end0 < 0:
        raise RuntimeError("ADAPTER_ALLOWLIST_BLOCK_NOT_FOUND")
    end = end0 + len("    ];")
    old_block = original[start:end]

    entries = []
    for case in cases:
        lengths = case["lengths"]
        total = Oracle(lengths).count(tuple(lengths))
        key = sha256(",".join(map(str, lengths)).encode("ascii"))
        digest = sha256(json.dumps(str(total), separators=(",", ":")).encode("ascii"))
        entries.append(f"        '{key}' => '{digest}',")
    new_block = "    private const COUNTS = [\n" + "\n".join(entries) + "\n    ];"
    modified = original[:start] + new_block + original[end:]
    if modified.replace(new_block, old_block, 1) != original:
        raise RuntimeError("ADAPTER_RUNTIME_DIFF_NOT_ISOLATED")

    runtime = outdir / "synthetic-adapter-runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    adapter_path = runtime / "provider_gmp_adapter.php"
    adapter_path.write_text(modified, encoding="utf-8", newline="\n")
    shutil.copyfile(WORKER, runtime / "source_shape_gmp_worker.php")
    runner_path = outdir / "synthetic_adapter_runner.php"
    runner_path.write_text(PHP_RUNNER, encoding="utf-8", newline="\n")
    return runtime, {
        "adapter_original_git_blob_sha1": LOCKS["tools/stage56_gmp_qa/provider_gmp_adapter.php"],
        "adapter_runtime_sha256": sha256(modified.encode("utf-8")),
        "adapter_runtime_change": "only private COUNTS allowlist replaced by independent synthetic oracle pins",
        "worker_git_blob_sha1": LOCKS["tools/stage56_gmp_qa/source_shape_gmp_worker.php"],
        "worker_sha256": sha256(WORKER.read_bytes()),
        "runtime_adapter_path": str(adapter_path),
        "php_runner_path": str(runner_path),
    }

def cap_php_process():
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (TIMEOUT_SECONDS, TIMEOUT_SECONDS + 5))

def run_php(cases: list[dict], runtime: pathlib.Path, outdir: pathlib.Path) -> tuple[dict, dict]:
    runner = outdir / "synthetic_adapter_runner.php"
    payload = json.dumps({"cases": cases}, separators=(",", ":"))
    input_path = outdir / "php-input.json"
    input_path.write_text(payload, encoding="utf-8")
    rss_path = outdir / "php-peak-rss-kib.txt"
    started = time.monotonic_ns()
    process = subprocess.Popen(
        ["/usr/bin/time", "-f", "%M", "-o", str(rss_path),
         "php", "-d", "memory_limit=512M", str(runner), str(ROOT), str(runtime)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, preexec_fn=cap_php_process, start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(payload, timeout=TIMEOUT_SECONDS)
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        raise
    elapsed = time.monotonic_ns() - started
    (outdir / "php.stdout.json").write_text(stdout, encoding="utf-8")
    (outdir / "php.stderr.txt").write_text(stderr, encoding="utf-8")
    (outdir / "php.exit-code.txt").write_text(str(process.returncode) + "\n", encoding="ascii")
    if process.returncode != 0 or stderr:
        raise RuntimeError(
            f"PHP_ADAPTER_WORKER_FAILED exit={process.returncode} "
            f"stderr={stderr[:1000]!r} stdout={stdout[:1000]!r}"
        )
    if not rss_path.exists():
        raise RuntimeError("PHP_RSS_CAPTURE_MISSING")
    rss_bytes = int(rss_path.read_text().strip()) * 1024
    if not 0 < rss_bytes <= MEMORY_LIMIT:
        raise RuntimeError(f"PHP_RSS_LIMIT rss={rss_bytes}")
    result = json.loads(stdout)
    if result.get("status") != "SYNTHETIC_GMP_ADAPTER_PARITY_PASS":
        raise RuntimeError("PHP_RESULT_STATUS_MISMATCH")
    metrics = {
        "wall_seconds": round(elapsed / 1_000_000_000, 6),
        "peak_rss_bytes": rss_bytes,
        "php_memory_peak_bytes": result.get("php_memory_peak_bytes"),
        "php": result.get("php"),
        "php_int_size": result.get("php_int_size"),
        "gmp": result.get("gmp"),
        "gmp_library": result.get("gmp_library"),
        "stderr_bytes": len(stderr.encode("utf-8")),
        "exit_code": process.returncode,
    }
    return result, metrics

def main() -> int:
    if not sys.platform.startswith("linux"):
        raise RuntimeError("LINUX_REQUIRED_FOR_BOUNDED_RSS")
    if len(sys.argv) != 2:
        raise RuntimeError("USAGE: synthetic_gmp_adapter_parity_gate.py OUTPUT_DIR")
    outdir = pathlib.Path(sys.argv[1]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    locks = source_lock()
    cases, oracle_report = build_cases()
    runtime, runtime_meta = build_runtime_adapter(cases, outdir)
    php_result, metrics = run_php(cases, runtime, outdir)

    expected_cases = []
    for case in cases:
        oracle = Oracle(case["lengths"])
        count = oracle.count(oracle.lengths)
        expected_cases.append({
            "lengths": case["lengths"],
            "count": str(count),
            "rank": case["ranks"],
            "unrank": case["words"],
        })
        oracle.count.cache_clear()
    if php_result.get("cases") != expected_cases:
        raise RuntimeError("SYNTHETIC_GMP_ADAPTER_PARITY_MISMATCH")
    expected_negative = {
        "length_below_adapter_minimum": "QA_GMP_LENGTH",
        "unlisted_synthetic_shape": "QA_GMP_UNQUALIFIED_SHAPE",
        "zero_rank": "QA_GMP_RANK_RANGE",
        "rank_above_count": "QA_GMP_RANK_RANGE",
        "wrong_word_depth": "QA_GMP_WORD_DEPTH",
        "wrong_multiplicity": "QA_GMP_MULTIPLICITY",
        "invalid_month_id": "QA_GMP_WORD_ID",
        "first_last_order_violation": "QA_GMP_OCCURRENCE_ORDER",
    }
    if php_result.get("negative_controls") != expected_negative:
        raise RuntimeError("SYNTHETIC_NEGATIVE_CONTROL_MISMATCH")
    if metrics["php_int_size"] != 8 or not metrics["gmp"]:
        raise RuntimeError("PHP_64BIT_GMP_REQUIRED")
    if metrics["php_memory_peak_bytes"] is None:
        raise RuntimeError("PHP_MEMORY_PEAK_MISSING")

    summary = {
        "status": "SYNTHETIC_GMP_ADAPTER_PARITY_PASS",
        "qualification": "SYNTHETIC_QA_ONLY_NO_PROVIDER_NO_REAL_YEAR_NO_STAGE56_ACCEPTANCE",
        "source_locks": locks,
        "runtime_adapter": runtime_meta,
        "oracle": oracle_report,
        "php_metrics": metrics,
        "rank_unrank_pairs": sum(len(case["ranks"]) for case in cases),
        "count_checks": len(cases),
        "negative_controls": expected_negative,
        "production_source_modified": False,
        "provider_executed": False,
        "real_year_vectors_executed": [],
        "stage56_accepted": False,
    }
    (outdir / "result.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    emit({
        "status": summary["status"],
        "shapes": len(cases),
        "count_checks": len(cases),
        "rank_unrank_pairs": summary["rank_unrank_pairs"],
        "negative_controls": len(expected_negative),
        "largest_count_above_uint64": True,
        "php": metrics["php"],
        "gmp": metrics["gmp"],
        "peak_rss_bytes": metrics["peak_rss_bytes"],
        "wall_seconds": metrics["wall_seconds"],
        "qualification": summary["qualification"],
    })
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, OSError, KeyError, TypeError,
            subprocess.SubprocessError) as error:
        print("SYNTHETIC_GMP_ADAPTER_PARITY_FAIL:", error, file=sys.stderr, flush=True)
        sys.exit(1)
