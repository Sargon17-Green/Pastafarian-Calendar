#!/usr/bin/env python3
"""Synthetic QA only: forged digit halt and skipped adjacent nonblank cell."""
import argparse
import gzip
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path
import qa31cy_independent_telemetry_core as core


def ip(x, d=(1, 0), sm=False, queue=False, invert=False):
    return [[x, 0], list(d), [0, 0], sm, queue, invert]


def audit(rows):
    raw = b"1@@\n"
    old_pin = core.PIN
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
        core.PIN = old_pin


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--baseline", action="store_true", help="require the known historical defects to reproduce")
    args = p.parse_args()
    positive = [[1, ip(0), 49, [], ip(1)], [2, ip(1), 64, [], None]]
    attacks = {
        "digit_halt": [[1, ip(0), 49, [], None]],
        "digit_skip_adjacent_halt": [[1, ip(0), 49, [], ip(2)], [2, ip(2), 64, [], None]],
        "digit_changes_delta": [[1, ip(0), 49, [], ip(1, (-1, 0))], [2, ip(1, (-1, 0)), 64, [], None]],
        "digit_changes_queue_mode": [[1, ip(0), 49, [], ip(1, queue=True)], [2, ip(1, queue=True), 64, [], None]],
    }
    audit(positive)
    results = {}
    for name, rows in attacks.items():
        try:
            audit(rows)
        except ValueError as exc:
            results[name] = {"accepted": False, "error": str(exc)}
        else:
            results[name] = {"accepted": True}
    print(json.dumps({"positive": 1, "baseline": args.baseline, "hostile": results,
                      "stage1_accepted": False}, sort_keys=True))
    if any(r["accepted"] != args.baseline for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
