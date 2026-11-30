"""Independent normative row oracle: derive prime windows and stone cycle."""
import re
import sys
from pathlib import Path

def prime(n):
    return n >= 2 and all(n % k for k in range(2, n) if k * k <= n)

primes = [n for n in range(3, 48) if prime(n)]
assert len(primes) == 14
def normative(g):
    return ",".join(map(str, [*primes[g-1:g+3], (g-1) % 5]))

rows = {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if "STAGE14_RAW" not in line:
        continue
    match = re.search(r"STAGE14_RAW ordinal=(\d+) physical=(\d+) actual=(MISSING|\d+,\d+,\d+,\d+,\d+)$", line)
    assert match, line
    g, index = map(int, match.groups()[:2])
    assert g not in rows and 1 <= g <= 11 and index == g, line
    rows[g] = match.group(3)
assert set(rows) == set(range(1, 12)), rows
for g, actual in rows.items():
    assert actual == (normative(g+1) if g < 11 else "MISSING"), (g, actual)
    assert actual != normative(g), (g, actual)
print("STAGE14_DISCOVERY07_ORACLE=PASS ROWS=11 SHIFTED=10 MISSING=1 DIVERGENCE=11")
