#!/usr/bin/env python3
"""Generic exact full-remaining-vector state DP and independent position-set oracle."""
import ast
import hashlib
import itertools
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
ACTUAL_FOUR_MONTH_INDICES = [24, 32, 40, 41]
ACTUAL_FOUR_MONTH_LENGTHS = [39, 50, 40, 25]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_lengths(v199: Path):
    raw = v199.read_bytes()
    assert sha256(raw) == V199_SHA256
    with zipfile.ZipFile(v199) as z:
        assert z.testzip() is None
        lock = json.loads(z.read("input-lock.json"))
    lengths = lock["lengths"]
    assert lengths == EXPECTED_LENGTHS
    assert len(lengths) == 45 and sum(lengths) == 4244
    assert lock["root_sha256"] == ROOT_SHA256
    selected = [lengths[i - 1] for i in ACTUAL_FOUR_MONTH_INDICES]
    assert selected == ACTUAL_FOUR_MONTH_LENGTHS
    return lengths


def full_state_dp(lengths):
    """Generic count/unrank over (remaining vector, opened prefix, closed prefix).

    A legal move emits an active label, except that only the first active label
    may emit its final occurrence; or it opens the next label by emitting its
    first occurrence. The memo key is a mixed-radix integer encoding of the
    complete remaining vector plus the two prefix boundaries.
    """
    lengths = tuple(lengths)
    m = len(lengths)
    if m < 1 or any(n < 1 for n in lengths):
        raise ValueError("month lengths must be positive")

    weights = [0] * m
    radix_product = 1
    for i in range(m - 1, -1, -1):
        weights[i] = radix_product
        radix_product *= lengths[i] + 1

    def encode(remaining, opened, closed):
        code = (opened * (m + 1) + closed) * radix_product
        for n, weight in zip(remaining, weights):
            code += n * weight
        return code

    memo = {}

    def solve(remaining, opened, closed):
        key = encode(remaining, opened, closed)
        cached = memo.get(key)
        if cached is not None:
            return cached
        if opened == m and closed == m:
            memo[key] = 1
            return 1

        total = 0
        for i in range(closed, opened):
            n = remaining[i]
            if n <= 0 or (n == 1 and i != closed):
                continue
            nxt = list(remaining)
            nxt[i] -= 1
            next_closed = closed + 1 if nxt[i] == 0 else closed
            total += solve(tuple(nxt), opened, next_closed)

        if opened < m:
            i = opened
            nxt = list(remaining)
            nxt[i] -= 1
            next_closed = closed
            if nxt[i] == 0:
                if i != closed:
                    raise AssertionError("opening would close out of order")
                next_closed += 1
            total += solve(tuple(nxt), opened + 1, next_closed)

        memo[key] = total
        return total

    total = solve(lengths, 0, 0)

    def unrank(rank1):
        if not 1 <= rank1 <= total:
            raise ValueError("rank out of range")
        remaining = lengths
        opened = closed = 0
        word = []
        for _ in range(sum(lengths)):
            selected = False
            for i in range(closed, opened):
                n = remaining[i]
                if n <= 0 or (n == 1 and i != closed):
                    continue
                nxt = list(remaining)
                nxt[i] -= 1
                next_closed = closed + 1 if nxt[i] == 0 else closed
                block = solve(tuple(nxt), opened, next_closed)
                if rank1 > block:
                    rank1 -= block
                else:
                    word.append(i + 1)
                    remaining = tuple(nxt)
                    closed = next_closed
                    selected = True
                    break
            if not selected and opened < m:
                i = opened
                nxt = list(remaining)
                nxt[i] -= 1
                next_opened = opened + 1
                next_closed = closed
                if nxt[i] == 0:
                    if i != closed:
                        raise AssertionError("opening would close out of order")
                    next_closed += 1
                block = solve(tuple(nxt), next_opened, next_closed)
                if rank1 > block:
                    rank1 -= block
                else:
                    word.append(i + 1)
                    remaining = tuple(nxt)
                    opened = next_opened
                    closed = next_closed
                    selected = True
            if not selected:
                raise AssertionError((remaining, opened, closed, rank1))

        assert not any(remaining) and opened == closed == m and rank1 == 1
        return tuple(word)

    return total, unrank, len(memo)


def validate_v308_all_small(v308: Path):
    raw = v308.read_bytes()
    assert sha256(raw) == V308_SHA256
    families = ranks = positions = 0
    ada_rows = []
    with zipfile.ZipFile(v308) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read("small-families.json"))
        for family in manifest["families"]:
            lengths = tuple(family["lengths"])
            count, unrank, _ = full_state_dp(lengths)
            assert count == family["count"], (lengths, count, family["count"])
            lines = z.read(family["file"]).decode("ascii").splitlines()
            assert len(lines) == count
            for expected_rank, line in enumerate(lines, 1):
                rank_text, word_text = line.split("\t")
                assert int(rank_text) == expected_rank
                assert "".join(map(str, unrank(expected_rank))) == word_text
                positions += len(word_text)
            ranks += count
            families += 1
            ada_rows.append(make_row(lengths, count, unrank))
    assert families == 37 and ranks == 4_887 and positions == 54_590
    return families, ranks, positions, ada_rows


def position_set_oracle(lengths):
    """Independent labelled set-partition enumeration by choosing positions.

    Each label receives a subset of positions of its prescribed size. The
    minimum and maximum positions of successive labels must both increase.
    This does not traverse the opened/closed automaton or its DP states.
    """
    lengths = tuple(lengths)
    m = len(lengths)
    n = sum(lengths)
    assigned = [0] * n
    words = []

    def visit(label, available, previous_min, previous_max):
        if label == m - 1:
            subset = available
            if len(subset) != lengths[label] or not subset:
                return
            if subset[0] <= previous_min or subset[-1] <= previous_max:
                return
            for p in subset:
                assigned[p] = label + 1
            words.append(tuple(assigned))
            for p in subset:
                assigned[p] = 0
            return

        for subset in itertools.combinations(available, lengths[label]):
            lo, hi = subset[0], subset[-1]
            if lo <= previous_min or hi <= previous_max:
                continue
            chosen = set(subset)
            remaining = tuple(p for p in available if p not in chosen)
            for p in subset:
                assigned[p] = label + 1
            visit(label + 1, remaining, lo, hi)
            for p in subset:
                assigned[p] = 0

    visit(0, tuple(range(n)), -1, -1)
    words.sort()
    assert len(words) == len(set(words))
    return words


def make_row(lengths, count, unrank):
    ranks = [1, (count + 1) // 2, count]
    fields = [",".join(map(str, lengths)), str(count)]
    for rank in ranks:
        fields.extend((str(rank), "".join(map(str, unrank(rank)))))
    assert len(fields) == 8
    return "\t".join(fields)


def main(v199: Path, v308: Path, out: Path):
    started = time.monotonic()
    small_families, small_ranks, small_positions, ada_rows = validate_v308_all_small(v308)

    five_month_families = [
        (2, 2, 2, 2, 2),
        (2, 2, 2, 2, 3),
        (3, 2, 2, 2, 2),
    ]
    five_month_ranks = five_month_positions = five_month_partition_words = 0
    for lengths in five_month_families:
        count, unrank, _ = full_state_dp(lengths)
        direct_words = position_set_oracle(lengths)
        assert count == len(direct_words), (lengths, count, len(direct_words))
        for rank, expected in enumerate(direct_words, 1):
            assert unrank(rank) == expected, (lengths, rank)
        five_month_ranks += count
        five_month_positions += sum(len(word) for word in direct_words)
        five_month_partition_words += len(direct_words)
        ada_rows.append(make_row(lengths, count, unrank))

    lengths45 = read_lengths(v199)
    actual_lengths = tuple(lengths45[i - 1] for i in ACTUAL_FOUR_MONTH_INDICES)
    t4 = time.monotonic()
    actual_count, actual_unrank, actual_cells = full_state_dp(actual_lengths)
    actual_seconds = round(time.monotonic() - t4, 3)
    ada_rows.append(make_row(actual_lengths, actual_count, actual_unrank))
    del actual_unrank

    assert len(ada_rows) == 41
    ada_positions = sum(
        3 * sum(int(x) for x in row.split("\t", 1)[0].split(","))
        for row in ada_rows
    )
    assert ada_positions == 1_464
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(ada_rows) + "\n", encoding="ascii")

    result = {
        "schema": "ISSUE29_GENERIC_FULL_STATE_ORACLE_V312/1",
        "model": "DIRECT_REMAINING_VECTOR_LEGAL_TRANSITION_DP",
        "uses_binomial_coefficients": False,
        "uses_weighted_suffix_recurrence": False,
        "small_exhaustive_crosscheck": {
            "source": "v308 independent exhaustive multiset-permutation artifact",
            "families": small_families,
            "ranks": small_ranks,
            "positions": small_positions,
            "all_ranks_unranked": True,
        },
        "five_month_position_set_crosscheck": {
            "source": "independent labelled position-set partition enumeration",
            "families": len(five_month_families),
            "ranks": five_month_ranks,
            "positions": five_month_positions,
            "valid_partition_words": five_month_partition_words,
            "all_ranks_unranked": True,
            "length_vectors": [list(x) for x in five_month_families],
        },
        "actual_four_month_subfamily": {
            "source": "v199 archived 45-month input lock",
            "month_indices_1_based": ACTUAL_FOUR_MONTH_INDICES,
            "lengths": list(actual_lengths),
            "days": sum(actual_lengths),
            "count": str(actual_count),
            "count_digits": len(str(actual_count)),
            "full_state_cells": actual_cells,
            "oracle_seconds": actual_seconds,
            "rank_queries": 3,
            "word_positions": 3 * sum(actual_lengths),
        },
        "ada_fixture": {
            "families": len(ada_rows),
            "rank_queries": 3 * len(ada_rows),
            "word_positions": ada_positions,
            "fixture_sha256": sha256(out.read_bytes()),
        },
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "native_date_calls": 0,
        "calendar_F_calls": 0,
        "whole_year_credit": 0,
        "admitted_engines": 0,
        "independent_engine_credit": 0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
        "scope": "UP_TO_FIVE_MONTHS_AND_ONE_NONCONTIGUOUS_REAL_FOUR_MONTH_SUBFAMILY_NOT_FULL_45_MONTH_ORACLE",
    }
    out.with_name("oracle-result.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4:
        raise SystemExit("usage: v312_generic_full_state_oracle.py V199_ZIP V308_ZIP OUTPUT_TSV")
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
