#!/usr/bin/env python3
"""Add the two reference memo counters to the diagnostic launcher, then execute it."""
from pathlib import Path

path = Path("scripts/run_stage52_diagnostics.py")
source = path.read_text(encoding="utf-8")
old = '        <<"reference.count_weavings">>,\n        <<"reference.memo_lookup">>,'
new = '        <<"reference.count_weavings">>,\n        <<"reference.memo_hit">>,\n        <<"reference.memo_miss">>,\n        <<"reference.memo_lookup">>,'
if source.count(old) != 1:
    raise RuntimeError("Reference memo counter insertion preimage mismatch")
source = source.replace(old, new, 1)
print("DIAG_REFERENCE_MEMO_COUNTER_KEYS=PASS")
exec(compile(source, str(path), "exec"), {"__name__": "__main__"})
