# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
# ክፍለ ብዜት ወወሰነ ዋጋ ለኵሎሙ ዘይትሳነዩ አካፍል።
import hashlib
import json
import sys
from math import comb
from pathlib import Path

BUDGET_BYTES = 98134
BUDGET_T = 8426880000
K = 200000


def width(n):
    return (n.bit_length() + 7) // 8


def exact(n, d):
    q, rem = divmod(n, d)
    if rem or d <= 0 or q < 0:
        raise ArithmeticError("E_DIV")
    return q


def indices(s, lengths):
    v = [r - 1 for r in lengths]
    y = [s]
    for t in v:
        y.append(y[-1] + t)
    return v, y


def weight(v, y, a, b, d):
    z = comb(y[a+1]-d-1, v[a]-1)
    for i in range(a+1, b):
        z *= comb(y[i+1]-d, v[i])
    return z


def certificate(s, lengths):
    # ዘd=0 ድምር። እምነ ዝንቱ መጠን ኢይንእስ U_j(d)።
    v, y = indices(s, lengths)
    m = len(v)
    u = [1]
    for j, t in enumerate(v):
        u.append(u[-1] * comb(y[j+1]-1, t-1))
    table = []
    costs = [0]
    ends = [[]]
    for b in range(1, m+1):
        choices = []
        factor, payload = 1, 0
        for a in reversed(range(b)):
            # ዝክረ H_0 ኢተቈጽረ።
            if a:
                payload += width(u[a+1] * factor)
            d = y[a] // 2
            low = weight(v, y, a, b, d)
            pairs = 0
            if u[a] > 1 and low > 1:
                pairs = (d+1) * width(u[a]) * width(low)
            choices.append((costs[a]+K*payload+pairs, a))
            table.append([a, b, payload, d, width(u[a]), width(low), pairs])
            factor *= comb(y[a+1], v[a])
        value, split = min(choices)
        costs.append(value)
        ends.append(ends[split]+[b])
    lower = max(0, costs[m] - K*BUDGET_BYTES)
    return dict(columns=["a","b","bytes","d","leftBytes","weightBytes","pairs"],
                blocks=table, partitions=1 << (m-1), K=K, D=costs,
                minimizingEnds=ends[-1], bytesLimit=BUDGET_BYTES,
                pairsLowerIfFits=lower, schoolbook4TLowerIfFits=4*lower, budgetT=BUDGET_T)


def scaled(s, lengths, ends):
    # ንባብ ዘH_(j−1) ይቀድም ስሌተ H_j በነፍስ ወከፍ d።
    v, y = indices(s, lengths)
    assert ends == sorted(set(ends)) and ends[0] > 0 and ends[-1] == len(v)
    spans = list(zip([0]+ends[:-1], ends))
    H = [0]*len(v)
    W = [weight(v, y, a, b, 0) for a, b in spans]
    cells = pairs = ratios = 0
    for d in range(y[-2]+1):
        for i, (a, b) in enumerate(spans):
            if d > y[b-1]:
                continue
            xb = y[b]-d
            j = a
            while y[j] < d:
                j += 1
            # እመ አብቅዐ ቀዳሚ ሕዋስ ይትሐደስ መጠኑ ባሕቲቱ።
            if j > a:
                H[j-1] = exact(H[j-1]*(y[j]-d+1), xb+1)
                ratios += 1
            for k in range(j,b):
                x, xn = y[k]-d, y[k+1]-d
                old = exact(H[k]*(xn+1), xb+1)
                ratios += 1
                if k == a:
                    if d:
                        W[i] = exact(W[i]*(x+1)*(xn+1), (xb+1)*xn)
                        ratios += 1
                    p = H[a-1] if a else 1
                    if p > 1 and W[i] > 1:
                        pairs += width(p)*width(W[i])
                    term = p*W[i]
                else:
                    term = exact(H[k-1]*v[k], xn)
                    ratios += 1
                H[k] = old+term
                cells += 1
        if not d:
            start = sum(map(width,H))
            start_excl0 = start-width(H[0])
    return H[-1], dict(ends=ends, initialPayload=start, initialExcludingH0=start_excl0,
                       boundaryBytePairs=pairs, exactRatios=ratios, cells=cells)


def main():
    source, output = map(Path, sys.argv[1:])
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'
    base = json.loads(raw)
    tiny = 0
    for case in base['small']+base['medium']:
        m = len(case['L'])
        if not m:
            assert case['N'] == '1'
            continue
        for mask in range(1 << (m-1)):
            ends = [i for i in range(1,m) if mask & (1 << (i-1))]+[m]
            n, _ = scaled(case['S'], case['L'], ends)
            assert n == int(case['N'])
            tiny += 1
    ref = next(c for c in base['full'] if c['tag']=='L5778')
    assert ref['S']==0 and ref['L']==[123]*46+[120]
    proof = certificate(0,ref['L'])
    endpoints = proof['minimizingEnds']
    assert proof['schoolbook4TLowerIfFits'] > BUDGET_T
    replay = []
    for ends in [[47], endpoints]:
        n, row = scaled(0,ref['L'],ends)
        row['countSHA256'] = hashlib.sha256(format(n,'x').encode()).hexdigest()
        assert row['countSHA256'] == ref['countSHA256']
        chosen = set(zip([0]+ends[:-1],ends))
        used = [r for r in proof['blocks'] if tuple(r[:2]) in chosen]
        assert sum(r[2] for r in used) == row['initialExcludingH0']
        assert sum(r[-1] for r in used) <= row['boundaryBytePairs']
        replay.append(row)
    data = dict(schema='sm83-v32-scaled-blocks-v1', projectID=base['projectID'],
                result='PASS', scope='CONTIGUOUS_FIXED_PARTITION_SEPARATE_H_DIRECT_SCHOOLBOOK_BOUNDARIES',
                tag='L5778', tinyPartitions=tiny, replay=replay, certificate=proof,
                targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(result='PASS',tinyPartitions=tiny,blocks=len(proof['blocks']),
                          D=proof['D'][-1],lowerT=proof['schoolbook4TLowerIfFits'],replay=replay)))


if __name__ == '__main__':
    main()
