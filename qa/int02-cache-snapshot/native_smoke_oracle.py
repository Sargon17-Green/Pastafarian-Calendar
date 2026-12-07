#!/usr/bin/env python3
"""QA-only 3x84 exact independent direct-combination oracle."""
import hashlib
import json
import math
from pathlib import Path
from cache_snapshot_model import snapshot_all

LENGTHS = [84, 84, 84]

def direct_rebuild(opened):
    active = LENGTHS[opened-1]-1 if opened else 0
    old = active + sum(n-1 for n in LENGTHS[opened:])
    v = [1]*(old+1)
    for n in reversed(LENGTHS[opened:]):
        v = [sum(math.comb(n+s-2,s)*v[n+s-1] for s in range(j+1))
             for j in range(len(v)-n+1)]
    return v

def chunks(x):
    a=[]
    while x:
        x,r=divmod(x,10**9)
        a.append(r)
    return a[::-1]

count, rows, trace = snapshot_all(LENGTHS)
assert direct_rebuild(0) == [count]
assert len(str(count)) == 117 and len(chunks(count)) == 13
expected = {}
for opened in range(1,4):
    row=direct_rebuild(opened)
    assert len(row)==84 and rows[opened]==row
    for cell,value in enumerate(row,1):
        for idx,chunk in enumerate(chunks(value),1):
            expected[f"{opened}:{cell}:{idx}"]=chunk
Path("synthetic-count.txt").write_text(str(count)+"\n",encoding="ascii")
Path("expected-cache-chunks.json").write_text(json.dumps(expected,sort_keys=True)+"\n")
result=dict(status="PASS",months=3,month_length=84,total_days=252,
            count_digits=117,count_chunks_base1e9=13,
            count_sha256=hashlib.sha256(str(count).encode()).hexdigest(),
            snapshot_rows_equal=3,snapshot_values=252,
            expected_cache_chunks=len(expected))
Path("native-smoke-oracle.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
