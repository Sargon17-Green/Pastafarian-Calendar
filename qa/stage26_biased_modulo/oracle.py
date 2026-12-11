#!/usr/bin/env python3
"""DISCOVERY13 üçün Rust-dan asılı olmayan tamədədi oracle."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

M = 2**127 - 1
CASES = (1, 2, 3, 5, M - 1, M)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def one(pattern: str, text: str, label: str) -> re.Match[str]:
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    require(len(matches) == 1, f"{label}: bir unikal qeyd gözlənirdi, alındı {len(matches)}")
    return matches[0]


def verify(path: Path) -> None:
    raw_text = path.read_text(encoding="utf-8")
    # Cargo test harness may prefix the first println! of each test with its test name.
    # Keep each Stage26 evidence marker anchored at the beginning of its normalized line.
    normalized_lines = []
    for line in raw_text.splitlines():
        marker_at = line.find("STAGE26_")
        normalized_lines.append(line[marker_at:] if marker_at >= 0 else line)
    text = "\n".join(normalized_lines)
    case_re = re.compile(
        r"^STAGE26_CASE N=(\d+) Q=(\d+) R=(\d+) LIMIT=(\d+) FIRST=(\d+) LAST=(\d+) TOTAL=(\d+)$",
        re.MULTILINE,
    )
    rows = {}
    for match in case_re.finditer(text):
        n, q, r, limit, first, last, total = map(int, match.groups())
        require(n not in rows, f"təkrar N qeydi: {n}")
        rows[n] = (q, r, limit, first, last, total)

    require(set(rows) == set(CASES), "N nəzarət dəsti natamam və ya artıqdır")
    for n in CASES:
        q, r = divmod(M, n)
        limit = q * n
        first = q + 1 if r > 0 else q
        last = q + 1 if n <= r else q
        total = r * (q + 1) + (n - r) * q
        require(rows[n] == (q, r, limit, first, last, total), f"dəqiq paylanma uyğunsuzluğu: N={n}")
        require(total == M, f"ilkin qiymətlərin cəmi M deyil: N={n}")

    q5, r5 = divmod(M, 5)
    counts_match = one(r"^STAGE26_N5_COUNTS=(\d+),(\d+),(\d+),(\d+),(\d+)$", text, "N=5 şahidi")
    counts = tuple(map(int, counts_match.groups()))
    require(r5 == 2 and counts == (q5 + 1, q5 + 1, q5, q5, q5), "N=5 dəqiq qərəz şahidi yanlışdır")

    boundary = one(
        r"^STAGE26_BOUNDARY_N5=PASS LIMIT=(\d+) ACCEPTED_AT_LIMIT=1 REJECTED_AT_LIMIT_PLUS_ONE=1$",
        text,
        "N=5 imtina sərhədi",
    )
    require(int(boundary.group(1)) == M - 2, "N=5 limit M-2 olmalıdır")

    plus = one(r"^STAGE26_RING_N5_PLUS=PASS STEP=1 VALUES=(\d+),(\d+) ACCEPT=0,1$", text, "N=5 müsbət halqa")
    require(tuple(map(int, plus.groups())) == (M, 1), "N=5 müsbət halqa sarılması yanlışdır")

    minus = one(
        r"^STAGE26_RING_N5_MINUS=PASS STEP=-1 VALUES=(\d+),(\d+),(\d+) ACCEPT=0,0,1$",
        text,
        "N=5 mənfi halqa",
    )
    require(tuple(map(int, minus.groups())) == (M, M - 1, M - 2), "N=5 mənfi halqa sarılması yanlışdır")

    minus2 = one(r"^STAGE26_RING_N2_MINUS=PASS STEP=-1 VALUES=(\d+),(\d+) ACCEPT=0,1$", text, "N=2 mənfi halqa")
    require(tuple(map(int, minus2.groups())) == (M, M - 1), "N=2 mənfi halqa sarılması yanlışdır")

    no_rejection = one(r"^STAGE26_NO_REJECTION_N1_M=PASS N1_LIMIT=(\d+) NM_LIMIT=(\d+)$", text, "N=1 və N=M sərhədi")
    require(tuple(map(int, no_rejection.groups())) == (M, M), "N=1 və N=M üçün limit M olmalıdır")

    require("STAGE26_NORMAL=PASS CASES=6" in text, "normal Rust test marker-i yoxdur")
    require("STAGE26_BOUNDARIES=PASS" in text, "halqa/sərhəd Rust marker-i yoxdur")
    require("STAGE26_DOMAIN_AND_MAPPING=PASS" in text, "giriş sahəsi və köhnə xəritə marker-i yoxdur")
    print("STAGE26_ORACLE=PASS CASES=6 N5=2,2,1,1,1 BOUNDARIES=PASS RINGS=3")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stdout", type=Path)
    args = parser.parse_args()
    try:
        verify(args.stdout)
    except (OSError, UnicodeError, AssertionError, ValueError) as exc:
        print(f"STAGE26_ORACLE=FAIL {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
