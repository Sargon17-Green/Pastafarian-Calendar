# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ዕፅ፡ ማኅተመ ብዜት ወመፍትሔ ነፍስ ወከፍ ቈጽል።"""
from math import gcd
from pathlib import Path
import json
import sys

from sm83_v32_common_divisor_qa import SKEW, H_HASH, values, digest, check

BUDGET = 98134


def bits(n):
    return n.bit_length()


def prim(w, indices):
    # እምኵሉ ማእሰራት ዘይኃልፉ ወሰነ ዕፅ ኅረይ ዘይዓቢ።
    first, *others = indices
    best = {v: (w[first][v], first) for v in others}
    edges = []
    while best:
        v = max(best, key=best.get)
        score,u = best.pop(v)
        edges.append((u,v,score))
        for j in best:
            best[j] = max(best[j], (w[v][j],v))
    return sum(e[2] for e in edges), edges


def certify(w, edges):
    # ለነፍስ ወከፍ ማእሰር በዕፅ ዘአልቦ፡ ሚዛኑ ኢይዓቢ እምንኡሰ ሚዛን ዘመንገድ።
    graph = [[] for _ in w]
    for u,v,c in edges:
        check(c == w[u][v] and u != v, 'E_EDGE')
        graph[u].append((v,c))
        graph[v].append((u,c))
    for i in range(len(w)):
        queue = [(i, -1, w[i][i])]
        seen = set()
        while queue:
            a,parent,weight = queue.pop()
            check(a not in seen and w[i][a] <= weight, 'E_CYCLE')
            seen.add(a)
            queue.extend((v,a,min(weight,c)) for v,c in graph[a] if v != parent)
        check(len(seen) == len(w), 'E_CONNECTED')


def path_tree(h):
    # G_j=gcd(H_0,…,H_j)። መንገድ እምሥር እስከ ቈጽል።
    g = []
    for x in h:
        g.append(gcd(g[-1],x) if g else x)
    q = [x//y for x,y in zip(h,g)]
    r = [a//b for a,b in zip(g,g[1:])]
    a = g[-1]
    for j in reversed(range(len(h))):
        check(a == g[j] and a*q[j] == h[j], 'E_PATH')
        if j:
            a *= r[j-1]
    payload = [g[-1], *r, *q[1:]]
    return dict(bits=sum(map(bits,payload)), separateBytes=sum((bits(x)+7)//8 for x in payload),
                rootBits=bits(g[-1]), edgeBits=list(map(bits,r)), leafBits=list(map(bits,q[1:])),
                pathProducts=len(h), packedSHA256=digest(payload))


def main():
    out, = map(Path,sys.argv[1:])
    start,h = values(1252,SKEW,1200)
    check(start == 0 and len(h) == 47 and digest(h) == H_HASH, 'E_SOURCE')
    w = [[bits(gcd(a,b)) for b in h] for a in h]
    n = len(h)
    raw = sum(map(bits,h))
    weight,edges = prim(w,range(n))
    certify(w,edges)
    lower = raw-weight
    tree = path_tree(h)
    check(lower <= tree['bits'], 'E_LOWER')
    expanded = []
    for i in range(n):
        rem = [j for j in range(n) if i != j]
        rest, _ = prim(w,rem)
        strongest = max(w[i][j] for j in rem)
        check(rest+strongest <= weight, 'E_SPLIT')
        expanded.append(raw-rest)
    check(lower <= BUDGET*8 < expanded[0], 'E_BUDGET')
    result = dict(schema='sm83-v32-hierarchy-v1',projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ',
                  S=1252,L=SKEW,d=1200,hSHA256=H_HASH,hBits=list(map(bits,h)),
                  edges=edges,weight=weight,rawBits=raw,lowerBits=lower,limitBytes=BUDGET,
                  fullLeafAndIndependentRemainderLowerBits=expanded,
                  overLimitLeaves=[i for i,v in enumerate(expanded) if v>BUDGET*8],
                  prefixTree=tree,targetNativeExecuted=False,fullStageAccepted=False,
                  result='PASS')
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(raw=raw,weight=weight,lower=lower,prefix=tree['bits'],
                          bytes=tree['separateBytes'],expand0=expanded[0],over=result['overLimitLeaves'])))


if __name__ == '__main__':
    main()
