"""PATCH09: Rust çıxışının müstəqil Python yoxlayıcısı."""
import itertools
import re
import sys
from pathlib import Path

M = (1 << 127) - 1
STONES = (2, 3, 5)
BOWLS = (11, 23, 37, 53, 71, 97)


def pours(rank, order):
    return tuple(
        1 + (rank * rank + STONES[p] * BOWLS[order[p] - 1]
             + (2 * p + 3) * 46 - 1) % M
        for p in range(3)
    ) + (0, 0, 0)


def verify(path):
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "STAGE19_RAW " not in line:
            continue
        raw = line.split("STAGE19_RAW ", 1)[1]
        match = re.fullmatch(
            r"rank=(\d+) alias=([0-9,]+) legacy=([0-9,]+) corrected=([0-9,]+)", raw
        )
        if match is None:
            raise ValueError("Yanlış sətir: " + raw)
        rank = int(match[1])
        if rank in rows:
            raise ValueError("Təkrar sıra")
        rows[rank] = tuple(tuple(map(int, match[i].split(","))) for i in (2, 3, 4))
    if set(rows) != set(range(1, 721)):
        raise ValueError("Sıralar tam deyil")
    divergent = 0
    for rank, order in enumerate(itertools.permutations(range(1, 7)), 1):
        alias, legacy, corrected = rows[rank]
        if alias != order or legacy != pours(rank, (1, 2, 3, 4, 5, 6)):
            raise ValueError(f"Sələf və ya alias uyğunsuzdur: {rank}")
        if corrected != pours(rank, order):
            raise ValueError(f"PATCH09 uyğunsuzdur: {rank}")
        divergent += legacy != corrected
    if divergent != 714:
        raise ValueError("Fərqlərin sayı yanlışdır")
    print("STAGE19_PYTHON=PASS ROWS=720 ALIASES=4320 ACTIVE=2160 ZERO=2160 DIVERGENCE=714 EQUAL=6")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("İstifadə: python3 stage19_patch09_oracle.py stdout.txt")
    verify(sys.argv[1])
