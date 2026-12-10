#!/usr/bin/env python3
"""Stage23 PATCH11 üçün xam sıra qeydlərinin müstəqil yoxlanması."""
import sys
from pathlib import Path

EXPECTED_ROUND_DIVERGENCE = [720, 720, 720, 720, 717, 720, 719, 720, 719, 719, 719, 718]


def parse_order(text):
    values = tuple(int(value) for value in text.split(","))
    if len(values) != 6 or sorted(values) != [1, 2, 3, 4, 5, 6]:
        raise ValueError("sıra 1..=6 permutasiyası deyil")
    return values


def main(path):
    rows = {}
    round_divergence = [0] * 12
    next_count = 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts or parts[0] != "STAGE23":
            continue
        if len(parts) != 8:
            raise ValueError("Stage23 xam sətirinin sütun sayı yanlışdır")
        rank = int(parts[1])
        if rank in rows:
            raise ValueError("təkrar rank")
        drop46 = parse_order(parts[2])
        latch = parse_order(parts[3])
        query = parse_order(parts[4])
        final_legacy = parse_order(parts[5])
        posts = [parse_order(value) for value in parts[6].split("/")]
        next_bowls = parse_order(parts[7])
        if len(posts) != 12:
            raise ValueError("12 post-stir sırası tələb olunur")
        if latch != drop46 or query != latch:
            raise ValueError("query və ya latch 46-cı damcının sırasından fərqlənir")
        if final_legacy != posts[-1]:
            raise ValueError("legacy dəyişəni son post-stir sırasını saxlamayıb")
        expected_next = tuple(latch[(latch.index(bowl_id) + 1) % 6] for bowl_id in range(1, 7))
        if next_bowls != expected_next:
            raise ValueError("növbəti kasa yalnız latch-dən hesablanmayıb")
        for index, order in enumerate(posts):
            round_divergence[index] += int(order != drop46)
        next_count += len(next_bowls)
        rows[rank] = (drop46, latch, query, final_legacy, posts, next_bowls)

    if sorted(rows) != list(range(1, 721)):
        raise ValueError("720 rank tam və unikal deyil")
    divergence = sum(rows[rank][3] != rows[rank][0] for rank in rows)
    post_count = sum(len(rows[rank][4]) for rank in rows)
    if round_divergence != EXPECTED_ROUND_DIVERGENCE:
        raise ValueError(f"post-stir fərq vektoru yanlışdır: {round_divergence}")
    if (divergence, 720 - divergence, post_count, next_count) != (718, 2, 8640, 4320):
        raise ValueError("matris sayları yanlışdır")
    print("STAGE23_ORDER_LATCH_ORACLE=PASS ROWS=720 POST_STIRS=8640 NEXT_BOWL=4320 DIVERGENCE=718 EQUAL=2")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("istifadə: oracle.py <stdout.txt>")
    main(sys.argv[1])
