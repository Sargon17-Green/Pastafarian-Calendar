# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘክልኤቱ ወገን ለኵሉ መፍለጢያ ዘንኡሳን።"""
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import sys

from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_rising_basis_qa import oracle

BASE = '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'
PAIRS = '8b57f66a72a3a1e3513fb1f6c8658cb2e4c3131fbd4c73b5650f5f3596093947'


def check(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


def messages(y, v, p):
    m = len(v)
    # ለየማን ይቅደም j+1 እስከ ይትረከብ F_j(y_j) ለኵሉ j≥p።
    right = [0]*m+[1]
    for d in range(y[m-1], -1, -1):
        for j in reversed(range(p, m)):
            if y[j] >= d:
                right[j] += comb(y[j+1]-d-1, v[j]-1)*right[j+1]
    left = [0]*p
    for d in range(y[p-1]+1):
        # ለጸጋም እመ ኃለፈ d እምy_j ይነብር ድምሩ።
        before = left[p-1]
        for j in range(p):
            if y[j] >= d:
                left[j] += (left[j-1] if j else 1)*comb(y[j+1]-d-1, v[j]-1)
        yield left[p-1]-before, right[p]
        if d < y[p-1]:
            # በምምላስ ይቅደም j እስመ F_(j+1) ዘቀደመ ይትነበብ።
            for j in range(p, m):
                right[j] -= comb(y[j]-d+v[j]-1, v[j]-1)*right[j+1]
                check(right[j] > 0, ('E_INVERSE', p, d, j))


def main():
    source, out = map(Path, sys.argv[1:])
    raw = source.read_bytes()
    check(sha256(raw).hexdigest() == BASE, 'E_BASE')
    ref = json.loads(raw)
    witness = []
    direct = [0, 0]
    cases = terms = 0
    for case in ref['small']+ref['medium']:
        s, lengths, n = case['S'], case['L'], int(case['N'])
        v = [t-1 for t in lengths]
        m = len(v)
        y = list(accumulate(v, initial=s))
        if m < 2:
            check(n == (comb(y[1], v[0]) if m else 1), 'E_DIRECT')
            direct[m] += 1
            continue
        cases += 1
        a = oracle(s, v)
        for p in range(1, m):
            seen = total = 0
            row = []
            for d, (left, right) in enumerate(messages(y, v, p)):
                current = event_count(s, lengths[:p], d)
                value = sum(b*comb(y[p]-d+k, k) for k,b in enumerate(a[p]))
                check(left == current-seen and left > 0, ('E_LEFT', cases, p, d))
                check(right == value and right > 0, ('E_RIGHT', cases, p, d))
                seen = current
                total += left*right
                row.append([left, right])
            check(len(row) == y[p-1]+1 and total == n, ('E_N', cases, p))
            terms += len(row)
            witness.append([s, lengths, p, row])
    digest = sha256(json.dumps(witness, separators=(',', ':')).encode()).hexdigest()
    check((direct, cases, len(witness), terms) == ([4, 12], 93, 153, 426), 'E_SCOPE')
    check(digest == PAIRS, 'E_WITNESS')
    result = dict(schema='sm83-v32-cut-tiny-v1', projectID=ref['projectID'],
                  referenceSHA256=BASE, result='PASS', empty=direct[0], single=direct[1],
                  cutInputs=cases, cuts=len(witness), pairs=terms, pairsSHA256=digest,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
