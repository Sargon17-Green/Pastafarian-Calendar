#!/usr/bin/env python3
"""Independent three-month full-remaining-vector DP; no binomial/suffix recurrence."""
import hashlib
import json
import time
import zipfile
from pathlib import Path

V199_SHA256 = "2b23f3f9918a33eceaeec214c14afdf11339d722c1ec7084be5f68aebec4c6aa"
V308_SHA256 = "c54c547ec437128638e25562f096ee7e19b3c91353563c024d4800902aeb1f2e"
ROOT_SHA256 = "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8"
EXPECTED_LENGTHS = [
    115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,
    61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,
    40,25,77,98,122,105
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_lengths(v199: Path):
    raw = v199.read_bytes()
    assert sha256(raw) == V199_SHA256, sha256(raw)
    with zipfile.ZipFile(v199) as z:
        assert z.testzip() is None
        lock = json.loads(z.read("input-lock.json"))
    lengths = lock["lengths"]
    assert lengths == EXPECTED_LENGTHS
    assert len(lengths) == 45 and sum(lengths) == 4244
    assert lock["root_sha256"] == ROOT_SHA256
    return lengths


def full_state_dp_three(lengths):
    """Count/unrank by direct legal transitions on all three remaining counts.

    D30(r1,r2,r3): all three labels opened, none closed.
    D31(r2,r3): all opened, label 1 closed.
    D21(r2): labels 1,2 opened, label 1 closed.
    D20(r1,r2): labels 1,2 opened, none closed.
    D10(r1): only label 1 opened.

    The recurrences below are sums over legal next labels, not binomial
    coefficients, weighted suffix sums, or a translated H-table.
    """
    a, b, c = lengths
    if min(lengths) < 2:
        raise ValueError("three-month full-state DP requires each length >= 2")

    d31 = [[0] * (c - 1) for _ in range(b - 1)]
    for r2 in range(1, b):
        for r3 in range(1, c):
            value = d31[r2 - 2][r3 - 1] if r2 > 1 else 1
            if r3 > 1:
                value += d31[r2 - 1][r3 - 2]
            d31[r2 - 1][r3 - 1] = value

    d30 = [
        [[0] * (c - 1) for _ in range(b - 1)]
        for _ in range(a - 1)
    ]
    for r1 in range(1, a):
        for r2 in range(1, b):
            for r3 in range(1, c):
                value = (
                    d30[r1 - 2][r2 - 1][r3 - 1]
                    if r1 > 1 else d31[r2 - 1][r3 - 1]
                )
                if r2 > 1:
                    value += d30[r1 - 1][r2 - 2][r3 - 1]
                if r3 > 1:
                    value += d30[r1 - 1][r2 - 1][r3 - 2]
                d30[r1 - 1][r2 - 1][r3 - 1] = value

    d21 = [0] * (b - 1)
    for r2 in range(1, b):
        value = (d21[r2 - 2] if r2 > 1 else 1) + d31[r2 - 1][c - 2]
        d21[r2 - 1] = value

    d20 = [[0] * (b - 1) for _ in range(a - 1)]
    for r1 in range(1, a):
        for r2 in range(1, b):
            value = d20[r1 - 2][r2 - 1] if r1 > 1 else d21[r2 - 1]
            if r2 > 1:
                value += d20[r1 - 1][r2 - 2]
            value += d30[r1 - 1][r2 - 1][c - 2]
            d20[r1 - 1][r2 - 1] = value

    d10 = [0] * (a - 1)
    for r1 in range(1, a):
        value = (d10[r1 - 2] if r1 > 1 else d21[b - 2])
        value += d20[r1 - 1][b - 2]
        d10[r1 - 1] = value

    def state_count(remaining, opened, closed):
        if opened == 0 and closed == 0:
            return d10[a - 2]
        if opened == 1 and closed == 0:
            return d10[remaining[0] - 1]
        if opened == 1 and closed == 1:
            return d21[b - 2]
        if opened == 2 and closed == 0:
            return d20[remaining[0] - 1][remaining[1] - 1]
        if opened == 2 and closed == 1:
            return d21[remaining[1] - 1]
        if opened == 2 and closed == 2:
            return 1
        if opened == 3 and closed == 0:
            return d30[remaining[0] - 1][remaining[1] - 1][remaining[2] - 1]
        if opened == 3 and closed == 1:
            return d31[remaining[1] - 1][remaining[2] - 1]
        if opened == 3 and closed in (2, 3):
            return 1
        raise AssertionError((remaining, opened, closed))

    total = d10[a - 2]

    def unrank(rank1):
        if not 1 <= rank1 <= total:
            raise ValueError("rank out of range")
        remaining = list(lengths)
        opened = closed = 0
        word = []
        for _ in range(sum(lengths)):
            selected = False
            for i in range(closed, opened):
                n = remaining[i]
                if n <= 0 or (n == 1 and i != closed):
                    continue
                nxt = remaining.copy()
                nxt[i] -= 1
                next_closed = closed + 1 if nxt[i] == 0 else closed
                block = state_count(tuple(nxt), opened, next_closed)
                if rank1 > block:
                    rank1 -= block
                else:
                    word.append(i + 1)
                    remaining = nxt
                    closed = next_closed
                    selected = True
                    break
            if not selected and opened < 3:
                i = opened
                nxt = remaining.copy()
                nxt[i] -= 1
                next_opened = opened + 1
                next_closed = closed
                if nxt[i] == 0:
                    if i != closed:
                        raise AssertionError("opening would close out of order")
                    next_closed += 1
                block = state_count(tuple(nxt), next_opened, next_closed)
                if rank1 > block:
                    rank1 -= block
                else:
                    word.append(i + 1)
                    remaining = nxt
                    opened = next_opened
                    closed = next_closed
                    selected = True
            if not selected:
                raise AssertionError((remaining, opened, closed, rank1))

        assert not any(remaining) and opened == closed == 3 and rank1 == 1
        return tuple(word)

    state_count_cells = (
        (a - 1) * (b - 1) * (c - 1)
        + (b - 1) * (c - 1)
        + (b - 1)
        + (a - 1) * (b - 1)
        + (a - 1)
    )
    return total, unrank, state_count_cells


def validate_against_v308_small(v308: Path):
    raw = v308.read_bytes()
    assert sha256(raw) == V308_SHA256, sha256(raw)
    total_ranks = total_positions = families = 0
    with zipfile.ZipFile(v308) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read("small-families.json"))
        for family in manifest["families"]:
            lengths = tuple(family["lengths"])
            if len(lengths) != 3:
                continue
            count, unrank, _ = full_state_dp_three(lengths)
            assert count == family["count"], (lengths, count, family["count"])
            rows = z.read(family["file"]).decode("ascii").splitlines()
            assert len(rows) == count
            for expected_rank, line in enumerate(rows, 1):
                rank_text, word_text = line.split("\t")
                assert int(rank_text) == expected_rank
                actual = "".join(map(str, unrank(expected_rank)))
                assert actual == word_text, (lengths, expected_rank)
                total_positions += len(word_text)
            total_ranks += count
            families += 1
    assert families == 9
    assert total_ranks == 1_477
    assert total_positions == 17_052
    return families, total_ranks, total_positions


def main(v199: Path, v308: Path, out: Path):
    started = time.monotonic()
    small_families, small_ranks, small_positions = validate_against_v308_small(v308)
    lengths = read_lengths(v199)
    rows = []
    canonical_positions = 0
    state_cells = 0
    for offset in range(len(lengths) - 2):
        triple = tuple(lengths[offset:offset + 3])
        count, unrank, cells = full_state_dp_three(triple)
        ranks = sorted({1, (count + 1) // 2, count})
        words = [unrank(rank) for rank in ranks]
        fields = [",".join(map(str, triple)), str(count)]
        for rank, word in zip(ranks, words):
            fields.extend((str(rank), "".join(map(str, word))))
            canonical_positions += len(word)
        assert len(fields) == 8
        rows.append("\t".join(fields))
        state_cells += cells

    assert len(rows) == 43
    assert canonical_positions == 36_186
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(rows) + "\n", encoding="ascii")
    result = {
        "schema": "ISSUE29_THREE_MONTH_FULL_STATE_ORACLE_V310/1",
        "model": "DIRECT_REMAINING_VECTOR_LEGAL_TRANSITION_DP",
        "uses_binomial_coefficients": False,
        "uses_weighted_suffix_recurrence": False,
        "small_crosscheck": {
            "source": "v308 independent exhaustive multiset-permutation artifact",
            "families": small_families,
            "ranks": small_ranks,
            "positions": small_positions,
            "all_ranks_unranked": True,
        },
        "canonical_geometry": {
            "source": "v199 archived 45-month/4244-day input lock",
            "months": len(lengths),
            "days": sum(lengths),
            "contiguous_three_month_windows": len(rows),
            "rank_queries": 129,
            "word_positions": canonical_positions,
            "full_state_dp_cells": state_cells,
        },
        "fixture_sha256": sha256(out.read_bytes()),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "native_date_calls": 0,
        "calendar_F_calls": 0,
        "whole_year_credit": 0,
        "admitted_engines": 0,
        "independent_engine_credit": 0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
        "scope": "THREE_MONTH_COMPONENT_ORACLE_ONLY_NOT_FULL_45_MONTH_ORACLE",
    }
    result_path = out.with_name("oracle-result.json")
    result_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4:
        raise SystemExit("usage: v310_three_month_full_state_oracle.py V199_ZIP V308_ZIP OUTPUT_TSV")
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
