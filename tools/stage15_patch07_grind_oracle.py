import re
import sys
from pathlib import Path

sieve = [True] * 48
sieve[0] = sieve[1] = False
for p in range(2, 48):
    if sieve[p]:
        for composite in range(p * p, 48, p):
            sieve[composite] = False
primes = [p for p in range(3, 48) if sieve[p]]
assert len(primes) == 14
def expected(g):
    return ",".join(map(str, primes[g-1:g+3] + [(g-1) % 5]))

rows = {}
sentinels = []
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if "STAGE15_SENTINEL" in line:
        # libtest --nocapture may prefix the first output line with the test name.
        line = line.removeprefix("test stage15_raw_matrix ... ")
        sentinels.append(line)
    if "STAGE15_RAW" not in line:
        continue
    m = re.fullmatch(r"STAGE15_RAW ordinal=(\d+) physical=(\d+) legacy=(MISSING|[\d,]+) patched=([\d,]+)", line)
    assert m, line
    g, index = map(int, m.groups()[:2])
    assert 1 <= g <= 11 and g not in rows and index == g, line
    rows[g] = m.groups()[2:]
assert sentinels == ["STAGE15_SENTINEL 0,0,0,0,255"], sentinels
assert set(rows) == set(range(1, 12)), rows
for g, (old, new) in rows.items():
    assert new == expected(g), (g, new)
    assert old == (expected(g+1) if g < 11 else "MISSING"), (g, old)
    assert old != new, (g, old, new)
print("STAGE15_PATCH07_ORACLE=PASS ROWS=11 SENTINEL=1 LEGACY_SHIFTED=10 LEGACY_MISSING=1 CORRECTED=11")
