#!/usr/bin/env python3
"""Synthetic end-to-end receipt controls for finite nondecimal successor rules."""
import argparse
import gzip
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path
import qa31cy_independent_telemetry_core as core


def ip(x, y=0, d=(1, 0), q=False):
    return [[x, y], list(d), [0, 0], False, q, False]


def audit(raw, rows):
    old = core.PIN
    core.PIN = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    try:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.gz"
            path.write_bytes(gzip.compress(b"".join(json.dumps(r).encode() + b"\n" for r in rows), mtime=0))
            receipt = dict(schema="qa31cy-production-telemetry-v2", source=core.PIN,
                           runtime=core.RUNTIME, head="synthetic-only", stage1_accepted=False,
                           trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           ticks=len(rows), event_counts=dict(Counter(e[0] for r in rows for e in r[3])))
            return core.audit(raw, path, receipt, "synthetic-only")
    finally:
        core.PIN = old


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    cases = []
    for op in "abcdefnz:$\\+-*/%!`>":
        cases.append((op, (op + "@@\n").encode(), ip(1), ip(2)))
    # Direction-changing controls use actual halt cells in both legitimate and
    # forged directions. The independent source fetch alone cannot reject them.
    cases += [
        ("<", b"<@@\n", ip(2, d=(-1, 0)), ip(1)),
        ("r", b"r@@\n", ip(2, d=(-1, 0)), ip(1)),
        ("^", b"^@\n@@\n@@\n", ip(0, 2, (0, -1)), ip(1)),
        ("[", b"[@\n@@\n@@\n", ip(0, 2, (0, -1)), ip(1)),
        ("v", b"v@\n@@\n@@\n", ip(0, 1, (0, 1)), ip(1)),
        ("]", b"]@\n@@\n@@\n", ip(0, 1, (0, 1)), ip(1)),
    ]
    positive = hostile = 0
    surviving = []
    for op, raw, target, wrong in cases:
        first = [1, ip(0), ord(op), [], target]
        # For wrap cases the exact runtime supplies normalization/scan events;
        # this test intentionally isolates successor endpoints, not event completeness.
        audit(raw, [first, [2, target, 64, [], None]])
        positive += 1
        for name, post in (("halt", None), ("wrong_ip", wrong),
                           ("queue", [*target[:4], True, target[5]])):
            rows = [[1, ip(0), ord(op), [], post]]
            if post is not None:
                rows.append([2, post, 64, [], None])
            try:
                audit(raw, rows)
            except ValueError:
                if args.baseline:
                    raise
                hostile += 1
            else:
                surviving.append([op, name])
    print(json.dumps(dict(positive=positive, hostile_rejected=hostile,
                          hostile_survived=len(surviving), baseline=args.baseline,
                          stage1_accepted=False), sort_keys=True))
    if (args.baseline and len(surviving) != 3 * positive) or (not args.baseline and surviving):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
