#!/usr/bin/env python3
"""核查两个排名、全部缓存块、行标记及重叠读取证据。"""
import collections
import json
import re
from pathlib import Path

def require(ok, reason):
    if not ok:
        raise AssertionError(reason)

def expected_word(largest):
    remaining = [84, 84, 84]
    opened = closed = 0
    word = []
    while len(word) < 252:
        choices = [c for c in range(closed + 1, min(3, opened + 1) + 1)
                   if c > opened or remaining[c-1] > 1 or c == closed + 1]
        c = max(choices) if largest else min(choices)
        opened = max(opened, c)
        remaining[c-1] -= 1
        if remaining[c-1] == 0:
            require(c == closed + 1, "关闭顺序错误")
            closed += 1
        word.append(c)
    return word

def verify(log, expected):
    parts = re.split(r"^RANK_CASE\s+([12])\s*$", log, flags=re.M)
    require(len(parts) == 5 and parts[1::2] == ["1", "2"], "排名用例缺失或重复")
    word2 = [1]*84 + [2]*83 + [3, 2] + [3]*83
    require(expected_word(False) == [1]*84+[2]*84+[3]*84, "首排名模型错误")
    for case, body in zip(parts[1::2], parts[2::2]):
        actual = collections.defaultdict(list)
        for row, cell, idx, val in re.findall(
            r"^CACHE_VALUE\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s*$", body, re.M
        ):
            actual[f"{int(row)}:{int(cell)}:{int(idx)}"].append(int(val))
        require(len(expected) == 2048 and set(actual) == set(expected), "缓存键不匹配")
        require(all(v == [expected[k]]*2 for k, v in actual.items()), "缓存块值或次数错误")
        rows = collections.Counter((op, int(row), int(size)) for op, row, size in re.findall(
            r"^CACHE_ROW\s+([UR])\s+\+?(\d+)\s+\+?(\d+)\s*$", body, re.M))
        require(rows == {(op, k, size): 1 for op in "UR" for k, size in enumerate((84,167,250),1)}, "行标记错误")
        symbols = [(int(pos), int(sym)) for c, pos, sym in re.findall(
            r"^WORD_SYMBOL\s+([12])\s+\+?(\d+)\s+\+?(\d+)\s*$", body, re.M) if c == case]
        require(symbols == list(enumerate(expected_word(True) if case == "1" else word2, 1)), "独立词序不匹配")
        read_count = 0
        overlap = set()
        for op, k, pos, candidate, active, index, slot, chunks in re.findall(
            r"^CACHE_READ\s+([UR])\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s+\+?(\d+)\s*$", body, re.M):
            k,pos,candidate,active,index,slot,chunks = map(int,(k,pos,candidate,active,index,slot,chunks))
            require(1 <= k <= 3 and 1 <= index <= (84,167,250)[k-1], "读取越界")
            require(slot in (1,2) and 1 <= candidate <= min(3,k+1), "槽或候选错误")
            require(index == active + (1 if candidate > k and slot == 1 else 0), "读取索引错误")
            require(slot != 2 or candidate > k and active > 0, "第二槽错误")
            require(f"{k}:{index}:{chunks}" in expected and f"{k}:{index}:{chunks+1}" not in expected, "导入长度错误")
            read_count += 1
            if k == 2 and active == 166 and pos == 3:
                overlap.add((op,candidate,index,slot))
        require(read_count > 0, "无读取证据")
        if case == "1":
            require({(op,3,index,slot) for op in "UR" for index,slot in ((167,1),(166,2))} <= overlap, "重叠双槽证据缺失")
        require(f"RANK_UNRANK_ROUNDTRIP_PASS CASE={case}" in body, "双向校验缺失")
    sizes=sorted(int(x) for x in re.findall(r"BOUNDARY_EXPORT_IMPORT_PASS CHUNKS=\s*(\d+)",log))
    require(sizes == [1,13,1074], "边界收据错误")
    require("DIRECT_EXPORT_IMPORT_PASS" in log and "NATIVE_SMOKE_PASS" in log and "NATIVE_SMOKE_FAIL=" not in log, "原生标记错误")
    require(re.search(r"^NATIVE_EXIT=0\s*$",log,re.M), "退出码错误")
    require(re.search(r"BIGINT_HEAP_LIVE=0+\s*$",log,re.M), "存活分配非零")
    peak=re.search(r"BIGINT_HEAP_PEAK=(\d+)",log)
    require(peak and int(peak[1])<=2000000, "分配峰值超限")
    print("FULL_PREFIX_VERIFICATION=PASS CASES=2 ROWS=12 VALUES_PER_BUILD=501 CHUNKS_PER_BUILD=2048")

if __name__ == "__main__":
    verify(Path("native-smoke.log").read_text(), json.loads(Path("expected-cache-chunks.json").read_text()))
