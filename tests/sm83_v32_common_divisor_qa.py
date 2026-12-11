# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘአሐዱ መክፈልት ለነፍስ ወከፍ ክፍል።"""
import hashlib
import json
import sys
from itertools import accumulate
from math import comb, gcd
from pathlib import Path

LIMIT = 98134
SKEW = [123]*34 + [113,82,56,35,20,10,4] + [4]*6
CASES = [
    (0, [123]*46+[120], 258, "df6536f5fbcc588aaceece0f2cff4e0276e6c1c419d29debf112e33a4e77786d"),
    (1252, SKEW, 174, "34e17cba3034922be473257369a76cc8f45ca7100f02c26e2755539595501478"),
]
H_HASH = "03f38475d65539491e6e17101eab30721a825c7f0e6c2407afc6806fe2e3bbda"


def check(ok, name):
    if not ok:
        raise ArithmeticError(name)


def digest(values):
    return hashlib.sha256(','.join(format(x,'x') for x in values).encode()).hexdigest()


def values(s, lengths, d):
    # ስሌተ U በመስመር። ብዜተ M በፍጻሜ d ባሕቲቱ።
    v = [r-1 for r in lengths]
    y = list(accumulate(v, initial=s))
    check(0 <= d < y[-2] and s >= 0 and len(lengths) <= 47 and
          all(2 <= r <= 123 for r in lengths) and s+sum(lengths) <= 5778, 'E_DOMAIN')
    prev = [1]*(d+1)
    live = []
    for j,t in enumerate(v):
        total = 0
        for i in range(d+1):
            if i <= y[j]:
                total += prev[i] * comb(y[j]-i+t-1, t-1)
            prev[i] = total
        if y[j+1] > d:
            live.append(total)
    factor = 1
    start = len(v)-len(live)
    for j in range(len(v)-1, start-1, -1):
        live[j-start] *= factor
        if j > start:
            factor *= comb(y[j+1]-d, v[j])
    return start, live


def single(s, lengths, d, expected):
    start,h = values(s,lengths,d)
    g = gcd(*h)
    q = [z//g for z in h]
    check([x*g for x in q] == h and gcd(*q) == 1, 'E_EXACT')
    check(digest([g]+q) == expected, 'E_WITNESS')
    size = sum((x.bit_length()+7)//8 for x in q)
    check(size > LIMIT, 'E_SIZE')
    return dict(S=s,L=lengths,d=d,start=start,live=len(h),gBits=g.bit_length(),
                separateQBytes=size,packedQBits=sum(x.bit_length() for x in q),
                gAndQSHA256=expected)


def partition_bound(h):
    # ለክፍል ዘk አባላት ዘይከፍሎሙ G፡ ለነፍስ ወከፍ i
    # ውሑድ k ክፍላት gcd(H_i,H_j) ይዐብዩ እምG ወይከውኑ እኩላነ G።
    lengths = [z.bit_length() for z in h]
    discounts = []
    for z in h:
        row = sorted((gcd(z,w).bit_length() for w in h), reverse=True)
        discounts.append(max(((k-1)*b+k-1)//k for k,b in enumerate(row,1)))
    bound = sum(lengths)-sum(discounts)
    # እመ ተታለዉ አባላት በሥርዓቶሙ።
    dp = [0]
    for b in range(1,len(h)+1):
        costs = []
        g = 0
        for a in reversed(range(b)):
            g = gcd(g,h[a])
            costs.append(dp[a]+sum(lengths[a:b])-(b-a-1)*g.bit_length())
        dp.append(min(costs))
    check(bound <= dp[-1], 'E_ORDER')
    return dict(hBits=lengths,discountUpperBits=discounts,anyPartitionLowerBits=bound,
                anyPartitionLowerBytes=(bound+7)//8,contiguousLowerBits=dp[-1])


def partitions(h):
    if not h:
        yield []
        return
    for groups in partitions(h[:-1]):
        yield groups+[[h[-1]]]
        for i, group in enumerate(groups):
            yield groups[:i]+[group+[h[-1]]]+groups[i+1:]


def main():
    output, = map(Path,sys.argv[1:])
    tiny = 0
    for s,l,d in [(1,[3,4,2,5],0),(4,[4,4,5,6,4],3),(2,[2,3,4,5,6,4],3)]:
        _,h = values(s,l,d)
        limit = partition_bound(h)['anyPartitionLowerBits']
        for groups in partitions(h):
            cost = 0
            for group in groups:
                g = gcd(*group)
                cost += g.bit_length()+sum((x//g).bit_length() for x in group)
            check(cost >= limit, 'E_TINY')
            tiny += 1
    single_group = [single(*row) for row in CASES]
    start,h = values(1252,SKEW,1200)
    check(start == 0 and len(h) == 47 and digest(h) == H_HASH, 'E_H')
    proof = partition_bound(h)
    check(proof['anyPartitionLowerBits'] == 799051 > LIMIT*8 and
          proof['contiguousLowerBits'] == 869074, 'E_BOUND')
    report = dict(schema='sm83-v32-common-divisor-v1',projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ',
                  scope='ONE_EXPLICIT_DIVISOR_PER_DISJOINT_GROUP_OF_LIVE_H',
                  result='PASS',limitBytes=LIMIT,tinyPartitions=tiny,single=single_group,
                  witness=dict(S=1252,L=SKEW,d=1200,hSHA256=H_HASH,**proof),
                  targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(tinyPartitions=tiny,lowerBits=proof['anyPartitionLowerBits'],
                          lowerBytes=proof['anyPartitionLowerBytes'])))


if __name__ == '__main__':
    main()
