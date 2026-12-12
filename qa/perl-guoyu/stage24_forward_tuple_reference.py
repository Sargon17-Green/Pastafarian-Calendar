#!/usr/bin/env python3
# 獨立前向整數參照：完整重數向量及雜湊表，不使用分層排名、後綴係數或候選索引。
import sys


def forward(p):
    m = len(p)
    if not 1 <= m <= 15 or any(not 1 <= v <= 60 for v in p) or sum(p) > 60:
        raise ValueError('輸入超限')
    layer = {(0,) * m: 1}
    states, edges = 1, 0
    for _ in range(sum(p)):
        following = {}
        for used, ways in layer.items():
            # 首次出現與末次出現分別必須遵守月份順序。
            first_zero = next((i for i, v in enumerate(used) if v == 0), m)
            first_unfinished = next((i for i, v in enumerate(used) if v != p[i]), m)
            for i, v in enumerate(used):
                if v == p[i] or (v == 0 and i != first_zero):
                    continue
                if v + 1 == p[i] and i != first_unfinished:
                    continue
                child = used[:i] + (v + 1,) + used[i+1:]
                following[child] = following.get(child, 0) + ways
                edges += 1
        layer = following
        states += len(layer)
    if len(layer) != 1 or p not in layer:
        raise AssertionError('終點不唯一或缺失')
    return layer[p], states, edges


if __name__ == '__main__':
    p = tuple(map(int, sys.argv[1:]))
    count, states, edges = forward(p)
    print(f'PROFILE={" ".join(map(str, p))} COUNT={count} REACHABLE_STATES={states} EDGES={edges}')
    with open('/proc/self/status', encoding='ascii') as f:
        print(''.join(line for line in f if line.startswith(('VmPeak:', 'VmHWM:'))), end='')
