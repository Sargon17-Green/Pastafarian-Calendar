#!/usr/bin/env python3
"""Незалежна арифметична перевірка нативних записів поза виробничим кодом."""
import sys
from pathlib import Path

F = -15055671

def fixtures():
    offsets = [(-1, 0), (-1, 1), (0, 2), (-2, 0), (0, 1), (0, 0)]
    for e in (257, 300, 521):
        n = 1 << e
        offsets.extend([(-n, n), (-n, -n+1), (n, n+1), (-n, -n), (n, n)])
    rows = []
    for x, y in offsets:
        for c, t in ((F+x, F+y), (F+y, F+x)):
            # Знаки напрямків задаються окремо від перевірюваної реалізації.
            def tag(d):
                return 2*(F-d) if d < F else 2*(d-F)+1
            raw = max(c,t)-min(c,t)
            rows.append((c,t,abs(tag(c)-tag(t)),raw,raw+1))
    return rows

def audit(lines):
    expected = fixtures()
    actual = [tuple(map(int, s.split("|")[1:])) for s in lines if s.startswith("CASE|")]
    if actual != expected:
        raise SystemExit("Нативні записи відрізняються від незалежного еталона")
    if lines.count("DISCOVERY03_DISTANCE_QA=PASS_RESEARCH_ONLY") != 1:
        raise SystemExit("Відсутній або повторений маркер завершення нативної перевірки")
    assert len(actual) == 42
    assert sum(r[2] != r[3] for r in actual) == 26
    assert sum(r[2] != r[4] for r in actual) == 26
    print("DIFFERENTIAL=42/42; RAW_DIVERGENCES=26; INCLUSIVE_DIVERGENCES=26")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою discovery03_distance_audit.py NATIVE_LOG")
    audit(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines())
