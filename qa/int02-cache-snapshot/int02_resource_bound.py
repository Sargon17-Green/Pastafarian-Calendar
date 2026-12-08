#!/usr/bin/env python3
"""完整前缀缓存的保守数块容量模型；不执行 COBOL。"""
from bisect import bisect_right
import json

BASE = 10**9
POWERS = [BASE**i for i in range(1100)]

def chunks(value):
    assert 0 < value < POWERS[-1]
    return bisect_right(POWERS, value)

def model(lengths):
    v = [1] * (1 + sum(n-1 for n in lengths))
    sizes = [1] * len(v)
    live = peak = len(v)
    total = cells = max_value = 0
    for n in reversed(lengths):
        total += live
        cells += len(v)
        c, acc = 1, 0
        for s in range(len(v)-n+1):
            if s:
                c, rem = divmod(c*(n+s-2), s)
                assert rem == 0
            product = c*v[n+s-1]
            acc += product
            q = chunks(acc)
            peak = max(peak, live+q+chunks(product)+chunks(c))
            max_value = max(max_value, q)
            live += q-sizes[s]
            v[s], sizes[s] = acc, q
        cut = len(v)-n+1
        live -= sum(sizes[cut:])
        v, sizes = v[:cut], sizes[:cut]
    assert len(v) == 1
    return dict(days=sum(lengths), cells=cells, packed_chunks=total,
                packed_bytes=4*total, model_peak=peak, max_value_chunks=max_value)

def main():
    # 47个月全部123天是扩大域；不将其传给原生程序。
    upper = model([123]*47)
    old = model([123]*44+[122]*3)
    legal = model([123]*46+[120])
    assert upper['packed_chunks'] == 49489333 < 50000000
    assert old['cells'] == 137657 < legal['cells'] == 137660
    assert legal['packed_chunks'] == 49425123
    # 47个月时至少削减三天，每天至少减少一个加权单元格。
    assert 47+122*47*48//2-3 == 137660
    assert 46+122*46*47//2 == 131928 < 137660
    assert chunks(47**5778) == 1074
    print(json.dumps(dict(upper=upper, old=old, legal=legal,
                          rank_chunk_limit=1074, native_executed=False), indent=2))

if __name__ == '__main__':
    main()
