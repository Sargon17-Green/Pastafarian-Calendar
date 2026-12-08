#!/usr/bin/env python3
"""仅质量保证：独立组合公式、完整前缀行和重叠读取见证。"""
import hashlib
import json
import math
from pathlib import Path

LENGTHS = [84, 84, 84]

def direct_rebuild(opened):
    old = sum(n-1 for n in LENGTHS)
    v = [1]*(old+1)
    for n in reversed(LENGTHS[opened:]):
        v = [sum(math.comb(n+s-2,s)*v[n+s-1] for s in range(j+1))
             for j in range(len(v)-n+1)]
    return v

def incremental_rows():
    v = [1]*(1+sum(n-1 for n in LENGTHS))
    rows = {}
    for k in range(len(LENGTHS),0,-1):
        rows[k] = v[:]
        n = LENGTHS[k-1]
        c, acc = 1, 0
        next_v = []
        for s in range(len(v)-n+1):
            if s:
                c = c*(n+s-2)//s
            acc += c*v[n+s-1]
            next_v.append(acc)
        v = next_v
    return v[0], rows

def chunks(x):
    a=[]
    while x:
        x,r=divmod(x,10**9)
        a.append(r)
    return a[::-1]

count, rows = incremental_rows()
assert direct_rebuild(0) == [count]
assert len(str(count)) == 117 and len(chunks(count)) == 13
expected = {}
for opened in range(1,4):
    row=direct_rebuild(opened)
    assert len(row)==sum(n-1 for n in LENGTHS[:opened])+1
    assert rows[opened]==row
    for cell,value in enumerate(row,1):
        for idx,chunk in enumerate(chunks(value),1):
            expected[f"{opened}:{cell}:{idx}"]=chunk
assert sum(map(len,rows.values()))==501
assert len(expected)==2048
# 合法前缀 [1,2]：两个活动月份各余83天。
active=166
assert active>84 and active+1<=len(rows[2])
assert rows[2][active-1]>0
assert rows[2][active]-rows[2][active-1]>0
Path("synthetic-count.txt").write_text(str(count)+"\n",encoding="ascii")
Path("expected-cache-chunks.json").write_text(json.dumps(expected,sort_keys=True)+"\n")
result=dict(status="PASS",months=3,month_length=84,total_days=252,
            count_digits=117,count_chunks_base1e9=13,
            count_sha256=hashlib.sha256(str(count).encode()).hexdigest(),
            snapshot_rows_equal=3,snapshot_values=501,
            expected_cache_chunks=len(expected),
            overlap_read_indices=[166,167])
Path("native-smoke-oracle.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
