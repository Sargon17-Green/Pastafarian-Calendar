#!/usr/bin/env python3
"""Finite synthetic receipt controls; not a Native or operand lineage proof."""
import copy
import json
from qa31cy_fixed_successor_regression import audit, ip


def state(x, y=0, d=(1, 0), sm=False):
    s = ip(x, y, d)
    s[3] = sm
    return s


def rows_for(raw, path):
    lines = raw.splitlines()
    rows = []
    for i, s in enumerate(path):
        x, y = s[0]
        op = lines[y][x] if 0 <= y < len(lines) and 0 <= x < len(lines[y]) else 32
        rows.append([i+1, s, op, [], path[i+1] if i+1 < len(path) else None])
    return rows


def main():
    cases = [
        (b'"@;  A"@\n', [state(0), state(1, sm=True), state(2, sm=True),
                           state(3, sm=True), state(5, sm=True),
                           state(6, sm=True), state(7)], list(range(6))),
        (b'_@@\n', [state(0), state(1)], [0]),
        (b'|@\n@@\n', [state(0), state(0, 1, (0, 1))], [0]),
        (b'w@@\n@@@\n', [state(0), state(1)], [0]),
    ]
    positive = rejected = 0
    survived = []
    for raw, path, indices in cases:
        rows = rows_for(raw, path)
        audit(raw, rows)
        positive += 1
        for i in indices:
            fake = copy.deepcopy(rows[:i+1])
            fake[-1][4] = None
            try:
                audit(raw, fake)
            except ValueError:
                rejected += 1
            else:
                survived.append([raw.decode(), i, "early_halt"])
            fake = copy.deepcopy(rows)
            fake[i][4][4] = True
            fake[i+1][1][4] = True
            try:
                audit(raw, fake)
            except ValueError:
                rejected += 1
            else:
                survived.append([raw.decode(), i, "queue_drift"])
    print(json.dumps(dict(positive=positive, hostile_rejected=rejected,
                          hostile_survived=survived, stage1_accepted=False)))
    if survived:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
