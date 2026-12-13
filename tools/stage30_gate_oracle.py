"""Darvaza sualının müstəqil tamədəd yoxlaması."""
from pathlib import Path

root = Path("evidence")
rows = [
    line.split("\t")
    for line in (root / "normal.txt").read_text().splitlines()
    if line.startswith("DISCOVERY15_ROW\t")
]
expected_steps = [s * n for n in (1, 2, 3, 922, 2**64, 2**127, 2**256) for s in (1, -1)]
assert len(rows) == len(expected_steps) == 14
f = -15_055_671
for i, (row, step) in enumerate(zip(rows, expected_steps), 1):
    assert len(row) == 6
    _, rid, signed, base, actual, expected = row
    assert tuple(map(int, (rid, signed, base, actual, expected))) == (
        i, step, f, f + abs(step), f + step
    )
assert (root / "normal.exit").read_text().strip() == "0"
assert (root / "strict.exit").read_text().strip() == "101"
strict = (root / "strict.txt").read_text()
assert "DISCOVERY15_NEGATIVE_GATE_QUESTION" in strict
assert "-15055670" in strict and "-15055672" in strict
assert "test result: FAILED" in strict and "1 failed" in strict
print("DISCOVERY15_ORACLE=PASS ROWS=14 POSITIVE=7 NEGATIVE_DIVERGENCE=7 STRICT_RED=101")
