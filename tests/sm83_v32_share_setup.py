# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ለኵሉ ምርጫ ዘኃይለ ቀዳምያን ምስለ ዋጋ ዘምሥራዕ።"""
import json
import subprocess
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb, factorial, prod
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, check, powers, source
from sm83_v32_crt_dual import LIMIT
from sm83_v32_share_partition import SKEW


def schedule(case, rev):
    k = [a-2 for a in case['L']]
    if rev:
        k.reverse()
    y = list(accumulate([a+1 for a in k], initial=0 if rev else case['S']))
    groups = [(case['S'], y[-1])] if rev else []
    for j in range(len(k)-1, -1, -1):
        if k[j] and (j == len(k)-1 or k[j+1] != k[j]):
            groups.append((k[j], y[j]))
    return groups


def small(p, top, groups):
    def w(a):
        return 0 if a <= 1 else (a.bit_length()+7)//8
    f = [factorial(i) % p for i in range(top+1)]
    g = [pow(x, -1, p) for x in f]
    init = sum(w(i)*(w(f[i-1])+w(g[i])) for i in range(1, top+1))
    first = second = count = 0
    for k, y in groups:
        for x in range(1, y+1):
            a, b, c = f[x+k], g[k], g[x]
            first += w(a)*w(b)
            second += w(a*b % p)*w(c)
            check((a*b*c) % p == comb(x+k, k) % p, 'E_SMALL')
            count += 1
    return [p, init, first, second, count]


def minimum(B, small_max, large):
    m = small_max
    for i, p in enumerate(reversed(large), 1):
        m *= p
        if m > B:
            check(m//p <= B, 'E_MIN')
            return i
    raise ValueError('E_RANGE')


def main():
    binary, skew, partition, trace, out = map(Path, sys.argv[1:])
    case = source(skew, SKEW)
    prior = json.loads(partition.read_bytes())
    check(prior['projectID'] == PROJECT and prior['schema'] == 'sm83-v32-share-partition-v1'
          and prior['tag'] == 'S1252' and prior['result'] == 'PASS', 'E_PRIOR')
    s, L = case['S'], case['L']
    total = s+sum(L)
    top = total-len(L)
    B = factorial(total)//(factorial(s)*prod(map(factorial, L)))
    powers_max = {p: q for p, e, q in powers()}
    large = [p for p in powers_max if p > total]
    free = prod(q for p, q in powers_max.items() if p <= total)
    n = minimum(B, free, large)
    groups = [schedule(case, rev) for rev in (False, True)]
    samples = [(p, m, [(1, m-1), (2, m-2), (m//2, m//2), (m, 0)])
               for p in (large[0], large[-1]) for m in (3, 16, 255, 257)]
    requests = samples+[(p, top, group) for p in large for group in groups]
    raw = ''.join(' '.join(map(str, [p, t, len(g), *(v for pair in g for v in pair)]))+'\n'
                  for p, t, g in requests).encode('ascii')
    proc = subprocess.run([str(binary.resolve())], input=raw, check=True,
                          stdout=subprocess.PIPE, timeout=70)
    lines = [list(map(int, line.split())) for line in proc.stdout.splitlines()]
    check(len(lines) == len(requests), 'E_LENGTH')
    for i, sample in enumerate(samples):
        check(lines[i] == small(*sample), 'E_DIFF')
    data, cells = [], 0
    for i, p in enumerate(large):
        j = len(samples)+2*i
        a, b = lines[j:j+2]
        check(a[0] == b[0] == p and a[1] == b[1], 'E_FIELD')
        for label, group, row in zip(('direct', 'mirror'), groups, (a, b), strict=True):
            check(sum(y for k, y in group) == row[4] == prior[label]['indexedReads']//2,
                  'E_GEOMETRY')
            cells += row[4]
        data.append((4*min(sum(a[2:4]), sum(b[2:4])), 4*a[1]))
    # ኅረይ ዘይንእስ ዋጋ ለነፍስ ወከፍ p፡ ድኅረዚ n ንኡሳነ ዋጋተ ወእመኒ M ኢይበቅዕ።
    coeff = sum(sorted(c for c, f in data)[:n])
    setup = sum(sorted(c+f for c, f in data)[:n])
    floors = []
    for row in prior['results']:
        if 'sharedWords' in row:
            before = row['indexedFG']['withCRT']
            floors.append(dict(words=row['sharedWords'], withoutProducts=before,
                               withCoeff=before+coeff, withCoeffAndTables=before+setup,
                               excessT=before+setup-LIMIT))
    result = dict(projectID=PROJECT, schema='sm83-v32-share-setup-v1', result='PASS',
                  budgetT=LIMIT, largePrimes=len(large), required=n, freeBits=free.bit_length(),
                  small=len(samples), coefficients=cells, coeffT=coeff, tablesAndCoeffT=setup,
                  rows=floors, traceSHA256=sha256(proc.stdout).hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    trace.write_bytes(proc.stdout)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
