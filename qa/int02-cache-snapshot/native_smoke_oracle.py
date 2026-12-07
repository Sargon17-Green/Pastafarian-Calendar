#!/usr/bin/env python3
"""Independent Python oracle input for the bounded INT02 Native smoke."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from cache_snapshot_model import rebuild, snapshot_all

LENGTHS = [16] * 47
EXPECTED_DIGEST = "08d889bfd1d125ce1bad231305d9685bdeceb0ba1be25a61995ac077ab082d50"

count, snapshots, trace = snapshot_all(LENGTHS)
count_text = str(count)
digest = hashlib.sha256(count_text.encode("ascii")).hexdigest()

if len(count_text) != 1095:
    raise SystemExit(f"count digit mismatch: {len(count_text)}")
if (len(count_text) + 8) // 9 != 122:
    raise SystemExit("count chunk mismatch")
if digest != EXPECTED_DIGEST:
    raise SystemExit(f"count oracle mismatch: {digest}")
if len(snapshots) != 47 or len(trace) != 47:
    raise SystemExit("snapshot row count mismatch")

for opened in range(47):
    expected, _ = rebuild(LENGTHS, opened)
    if opened == 0:
        if expected != [count]:
            raise SystemExit("initial full count mismatch")
    elif snapshots[opened] != expected:
        raise SystemExit(f"snapshot/rebuild mismatch at opened={opened}")

Path("synthetic-count.txt").write_text(count_text + "\n", encoding="ascii")
result = {
    "status": "PASS",
    "months": 47,
    "month_length": 16,
    "total_days": sum(LENGTHS),
    "count_digits": len(count_text),
    "count_chunks_base1e9": (len(count_text) + 8) // 9,
    "count_sha256": digest,
    "snapshot_rows_equal": 47,
    "snapshot_values": sum(len(row) for row in snapshots.values()),
    "transform_rows": len(trace),
}
Path("native-smoke-oracle.json").write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(result, indent=2, sort_keys=True))
