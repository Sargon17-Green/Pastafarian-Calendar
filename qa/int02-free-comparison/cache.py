#!/usr/bin/env python3
"""按有序串的下一字典序和独立组合数，检查第 2 名解码的缓存访问。"""
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import sys

LENGTHS = {"FOUR": (96,) * 4, "SIX": (72, 81, 90, 99, 108, 90)}


def expected(lengths):
    """按第 2 个合法串的封闭形式构造收据，位置和缓存编号均从 1 开始。"""
    m = len(lengths)
    ends = tuple(accumulate(lengths))
    pivot = ends[-2]  # 有序串中最后一个可上升位置
    word = [j for j, n in enumerate(lengths, 1) for _ in range(n)]
    word[pivot - 1], word[pivot] = word[pivot], word[pivot - 1]
    if not all(word.index(j) < word.index(j + 1) and
               word[::-1].index(j) > word[::-1].index(j + 1)
               for j in range(1, m)):
        raise ValueError("第 2 串不满足首尾顺序")

    @lru_cache(None)
    def count(k, s):
        # 已开启 k 个月、还有 s 个活跃符号时，未开启月份对计数的贡献。
        # 按下一个月开启时仍剩余的活跃数 r 分类。新月首尾固定，
        # 其余 n-2 个相同符号与 r 个已有符号交织，有 C(r+n-2,r) 种。
        if k == m:
            return 1
        n = lengths[k]
        return sum(comb(r+n-2, r) * count(k+1, r+n-1) for r in range(s+1))

    rows = []
    for pos, chosen in enumerate(word, 1):
        # 开启月份仅由首个出现位置决定，活跃数由此前累积长度减去已消耗天数决定。
        k = max(word[:pos-1], default=0)
        if k:
            remaining = ends[k-1] - (pos-1)
            # 只有交换位置需要先排除已排序串的唯一后缀。
            choices = (m-1, m) if pos == pivot else (chosen,)
            for symbol in choices:
                if symbol > k:
                    args = (remaining, remaining-1) if remaining else (0,)
                else:
                    args = (remaining-1,)
                for slot, arg in enumerate(args, 1):
                    if not 0 <= arg <= ends[k-1] - k:
                        raise ValueError("越界的理论访问")
                    blocks = (len(str(count(k, arg))) + 8) // 9
                    rows.append(("CACHE_READ", "U", k, pos, symbol,
                                 remaining, arg+1, slot, blocks))
        if chosen > k:
            rows.append(("CACHE_ROW", "U", chosen, ends[chosen-1]-chosen+1))
    return rows


def check(mode, path):
    rows = expected(LENGTHS[mode])
    got = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if fields and fields[0] in ("CACHE_ROW", "CACHE_READ"):
            got.append((*fields[:2], *map(int, fields[2:])))
    if len(got) != len(rows):
        raise ValueError(f"收据数不符，实际 {len(got)}，预期 {len(rows)}")
    for i, (a, b) in enumerate(zip(got, rows), 1):
        if a != b:
            raise ValueError(f"第 {i} 条缓存收据不符，实际 {a}，预期 {b}")
    reads = [x for x in got if x[0] == "CACHE_READ"]
    data = ''.join(' '.join(map(str, row)) + '\n' for row in got)
    print(mode, "行数", len(got)-len(reads), "读取数", len(reads),
          "读取块总数", sum(x[-1] for x in reads),
          "最大块长", max(x[-1] for x in reads),
          "规范化收据摘要", sha256(data.encode()).hexdigest())


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in LENGTHS:
        raise SystemExit("用法：python3 cache.py FOUR|SIX 日志路径")
    check(*sys.argv[1:])
