#!/usr/bin/env python3
"""独立精确整数模型与字典序后继，不调用被测 COBOL 程序。"""
import bisect
import hashlib
import json
import math
from pathlib import Path
lengths = [123]*46 + [120]
word = [i for i,n in enumerate(lengths,1) for _ in range(n)]
# 标准多重集合字典序直接后继；核对首现及末现顺序。
i = len(word)-2
while word[i] >= word[i+1]:
    i -= 1
j = len(word)-1
while word[j] <= word[i]:
    j -= 1
word[i],word[j] = word[j],word[i]
word[i+1:] = reversed(word[i+1:])
assert i == 5657
assert all(word.count(k)==n for k,n in enumerate(lengths,1))
assert all(word.index(k)<word.index(k+1) and
           word[::-1].index(k)>word[::-1].index(k+1) for k in range(1,47))
# 独立累加组合公式，直接调用 math.comb，不复用被测递推系数。
powers = [10**(9*i) for i in range(1075)]
v = [1]*(sum(lengths)-len(lengths)+1)
rows = {}
receipts = []
cells = chunks = 0
for k in range(47,0,-1):
    n=lengths[k-1]
    counts=[bisect.bisect_right(powers,x) for x in v]
    assert min(counts)>=1 and max(counts)<=1074
    rows[str(k)] = counts
    cells += len(v)
    chunks += sum(counts)
    receipts.append([k,len(v),cells,chunks+1])
    acc=0
    out=[]
    for s,x in enumerate(v[n-1:]):
        acc += math.comb(n+s-2,s)*x
        out.append(acc)
    v=out
assert len(v)==1 and v[0]>2
assert (cells,chunks,max(map(max,rows.values())))==(137660,49425123,1054)
result={"lengths":lengths,"word":word,"row_counts":rows,"row_receipts":receipts,
        "cells":cells,"chunks":chunks,"max_chunks":1054,
        "word_sha256":hashlib.sha256(",".join(map(str,word)).encode()).hexdigest(),
        "native_executed":False}
Path("max-legal-oracle.json").write_text(json.dumps(result,separators=(",",":"))+"\n")
print(json.dumps({k:result[k] for k in ("cells","chunks","max_chunks","word_sha256","native_executed")}))
