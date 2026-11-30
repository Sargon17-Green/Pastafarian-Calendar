#!/usr/bin/env python3
"""Independent exhaustive oracle + direct tests of the pinned Ada GMP weave component; no F(c,t)."""
import hashlib
import itertools
import json
import resource
import subprocess
import sys
import time
import zipfile
from pathlib import Path

EXPECTED_V304_SHA256 = "7f50930c0952228a311678f7c1d254f32859653eb3ddbd1416a1adf669ab04f7"
EXPECTED_WORD_SHA256 = "3065c15930db1827ddaa95e5f986994de8a11015ab29f34ebef263f64414340a"
EXPECTED_ROOT_SHA256 = "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8"
EXPECTED_RANK_SHA256 = "160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3"
ADA_HEAD = "c518d02eceff5f6adbf7047351db5d8f90957e51"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def enumerate_words(lengths):
    """Enumerate all unique multiset permutations; filter first/last order at leaves."""
    month_count = len(lengths)
    remaining = list(lengths)
    prefix = []
    words = []
    total = sum(lengths)

    def visit():
        if len(prefix) == total:
            first = [None] * month_count
            last = [None] * month_count
            for position, month in enumerate(prefix):
                i = month - 1
                if first[i] is None:
                    first[i] = position
                last[i] = position
            if all(first[i] < first[i + 1] and last[i] < last[i + 1]
                   for i in range(month_count - 1)):
                words.append("".join(map(str, prefix)))
            return
        for i in range(month_count):
            if remaining[i] > 0:
                remaining[i] -= 1
                prefix.append(i + 1)
                visit()
                prefix.pop()
                remaining[i] += 1

    visit()
    words.sort()
    assert len(words) == len(set(words))
    return words


def load_full_geometry(v304_zip: Path, out: Path):
    raw = v304_zip.read_bytes()
    assert sha(raw) == EXPECTED_V304_SHA256, sha(raw)
    with zipfile.ZipFile(v304_zip) as z:
        assert z.testzip() is None
        inputs = json.loads(z.read("inputs.json"))
        result = json.loads(z.read("result.json"))
        expected_word = z.read("expected-word.txt")
        actual_word = z.read("actual-word.txt")
        source_rank_zip = z.read("source-rank.zip")
        assert result["exit"] == 0 and result["real_word_pass"]
        assert expected_word == actual_word
        assert sha(actual_word) == EXPECTED_WORD_SHA256
    with zipfile.ZipFile(__import__("io").BytesIO(source_rank_zip)) as z:
        assert z.testzip() is None
        src = json.loads(z.read("source-weave-rank.json"))
        oracle = json.loads(z.read("source-weave-rank-oracle.json"))
    lengths = inputs["lengths"]
    word = inputs["word"]
    root = inputs["root"]
    rank = inputs["rank"]
    assert len(lengths) == 45 and sum(lengths) == 4244
    assert len(word) == 4244 and all(word.count(i) == lengths[i - 1] for i in range(1, 46))
    assert actual_word == "".join(f"{x}\n" for x in word).encode("ascii")
    assert str(src["root_count"]) == root
    assert src["rank"] == oracle["rank"] == rank
    assert src["full_converter_calls"] == oracle["full_converter_calls"] == 0
    assert src["native_selector_executed"] and oracle["native_selector_executed"]
    assert src["direction"] in (-1, 1)
    assert sha(root.encode("ascii")) == EXPECTED_ROOT_SHA256
    assert sha(rank.encode("ascii")) == EXPECTED_RANK_SHA256
    out.mkdir(parents=True, exist_ok=True)
    (out / "full-word.txt").write_text("".join(f"{x}\n" for x in word), encoding="ascii")
    (out / "full-input.json").write_text(json.dumps({
        "lengths": lengths,
        "root": root,
        "rank": rank,
        "first": src["ring_first"],
        "step": src["direction"],
        "word_sha256": EXPECTED_WORD_SHA256,
        "root_sha256": EXPECTED_ROOT_SHA256,
        "rank_sha256": EXPECTED_RANK_SHA256,
    }, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return inputs, src


def generate_small(out: Path):
    families = [tuple(x) for m in range(1, 5) for x in itertools.product((2, 3), repeat=m)]
    families += [(4,), (5,), (4, 4), (4, 5), (5, 4), (5, 5), (4, 4, 4)]
    total_ranks = 0
    total_positions = 0
    meta = []
    for i, lengths in enumerate(families, 1):
        words = enumerate_words(lengths)
        path = out / f"small-{i:02d}.tsv"
        path.write_text("".join(f"{rank}\t{word}\n" for rank, word in enumerate(words, 1)), encoding="ascii")
        total_ranks += len(words)
        total_positions += len(words) * sum(lengths)
        meta.append({"lengths": list(lengths), "count": len(words),
                     "positions": len(words) * sum(lengths), "file": path.name})
    assert len(families) == 37
    assert total_ranks == 4887, total_ranks
    assert total_positions == 54590, total_positions
    (out / "small-families.json").write_text(json.dumps({
        "schema": "V307_INDEPENDENT_EXHAUSTIVE_ENUMERATION/1",
        "rule": "Enumerate every unique multiset permutation; accept only if first and last positions both strictly increase by month id",
        "families": meta,
        "family_count": len(families),
        "total_ranks": total_ranks,
        "total_positions": total_positions,
    }, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return meta, total_ranks, total_positions


def limit_child():
    resource.setrlimit(resource.RLIMIT_AS, (1024 * 1024 * 1024, 1024 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (240, 245))


def run(binary: Path, v304_zip: Path, out: Path):
    inputs, src = load_full_geometry(v304_zip, out)
    meta, total_ranks, total_positions = generate_small(out)
    small_start = time.monotonic()
    for row in meta:
        lengths_text = ",".join(map(str, row["lengths"]))
        cmd = [str(binary), "SMALL", lengths_text, str(row["count"]), str(out / row["file"])]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        (out / (row["file"] + ".stdout")).write_text(p.stdout, encoding="utf-8")
        (out / (row["file"] + ".stderr")).write_text(p.stderr, encoding="utf-8")
        expected_line = (
            f"ADA_GMP_SMALL_PASS lengths={lengths_text} "
            f"ranks={row['count']} positions={row['positions']}"
        )
        if p.returncode != 0 or p.stdout.strip() != expected_line:
            raise RuntimeError(f"Ada small-family failure {row['lengths']} exit={p.returncode}: expected={expected_line!r} stdout={p.stdout!r} stderr={p.stderr!r}")
    small_seconds = time.monotonic() - small_start

    full = json.loads((out / "full-input.json").read_text(encoding="utf-8"))
    cmd = [str(binary), "FULL", ",".join(map(str, full["lengths"])),
           full["root"], full["first"], str(full["step"]), full["rank"],
           str(out / "full-word.txt")]
    full_start = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300, preexec_fn=limit_child)
    full_seconds = time.monotonic() - full_start
    (out / "full.stdout.log").write_text(p.stdout, encoding="utf-8")
    (out / "full.stderr.log").write_text(p.stderr, encoding="utf-8")
    expected_full_line = f"ADA_GMP_FULL_PASS months=45 days=4244 rank_digits={len(full['rank'])}"
    if p.returncode != 0 or p.stdout.strip() != expected_full_line:
        raise RuntimeError(f"Ada full geometry component failure exit={p.returncode}: expected={expected_full_line!r} stdout={p.stdout!r} stderr={p.stderr!r}")

    result = {
        "schema": "ISSUE29_ADA_GMP_FULL_WEAVE_COMPONENT_V307/1",
        "ada_branch": "Ada+తెలుగు",
        "ada_head": ADA_HEAD,
        "source_blobs": {
            "normative_oracle.adb": "0be8f8ab4ddef26d34963d5567707a511ebda50b",
            "canonical_full_weave_gmp_v164.ads": "0b68edf7eddbc33869358bcfcc21e32465fc591e",
            "canonical_full_weave_gmp_v164.adb": "845bd8905943a54e63d6aba0334404a5051fe666",
            "canonical_wide_rank_gmp_v164.ads": "14b94e81534e98cfdb07be3824076bd7082385ea",
            "canonical_wide_rank_gmp_v164.adb": "52b8814c2ab1924cdebafe893a65d97cd3ccfa61",
            "legacy_month_weaving.adb": "9b02c62dfbc7d8b3b532aba8cd9f1ad0f8b28fef",
        },
        "independent_small_oracle": "EXHAUSTIVE_UNIQUE_MULTISET_PERMUTATIONS_WITH_FIRST_LAST_ORDER_FILTER",
        "small_families": len(meta),
        "small_ranks": total_ranks,
        "small_positions": total_positions,
        "small_family_tests_pass": True,
        "small_family_seconds": round(small_seconds, 3),
        "full_geometry_months": len(full["lengths"]),
        "full_geometry_days": sum(full["lengths"]),
        "full_root_digits": len(full["root"]),
        "full_rank_digits": len(full["rank"]),
        "full_gmp_count_pass": True,
        "full_source_wide_rank_pass": True,
        "full_original_unrank_word_pass": True,
        "full_word_sha256": full["word_sha256"],
        "full_component_seconds": round(full_seconds, 3),
        "native_date_calls": 0,
        "calendar_F_calls": 0,
        "whole_year_credit": 0,
        "admitted_engines": 0,
        "independent_engine_credit": 0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
        "scope": "PURE_GMP_MONTH_WEAVE_COMPONENT_ONLY_NOT_F_C_T",
    }
    (out / "result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: v307_independent_enumerator.py V304_ZIP ADA_BINARY EVIDENCE_DIR")
    run(Path(sys.argv[2]), Path(sys.argv[1]), Path(sys.argv[3]))
