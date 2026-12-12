# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ውሑድ ዋጋ ዘፍስሐት በመስመረ ጊዜ ለንኡሳን።"""
from collections import deque

from sm83_v32_crt_sweep import check


def savings(n, intervals, capacity):
    check(n >= 0 and capacity >= 0, 'E_SIZE')
    graph = [[] for _ in range(n)]

    def arc(a, b, cap, cost):
        check(0 <= a < b < n, 'E_SPAN')
        graph[a].append([b, cap, cost, len(graph[b])])
        graph[b].append([a, 0, -cost, len(graph[a])-1])

    for i in range(n-1):
        arc(i, i+1, capacity, 0)
    for a, b, w in intervals:
        check(w in (16, 32), 'E_COST')
        arc(a, b, 1, -w)
    if n < 2:
        return 0
    total = 0
    for _ in range(capacity):
        # አንብር አሐደ ፍኖተ ዘይነእስ ዋጋሁ። ፍቀድ ምምላሰ ቀዳሚ ምርጫ።
        todo = deque([0])
        queued = {0}
        dist = [32*n]*n
        dist[0] = 0
        back = [None]*n
        while todo:
            a = todo.popleft()
            queued.remove(a)
            for i, (b, cap, cost, _) in enumerate(graph[a]):
                if cap and dist[a]+cost < dist[b]:
                    dist[b] = dist[a]+cost
                    check(dist[b] >= -32*n, 'E_CYCLE')
                    back[b] = a, i
                    if b not in queued:
                        todo.append(b)
                        queued.add(b)
        check(dist[-1] <= 0, 'E_PATH')
        if dist[-1] == 0:
            break
        total -= dist[-1]
        b = n-1
        while b:
            a, i = back[b]
            edge = graph[a][i]
            edge[1] -= 1
            graph[b][edge[3]][1] += 1
            b = a
    return total
