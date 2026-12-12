# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘድምር ምስለ JOIN ወምምላሰ N በጽምደ አኃዝ ዘCRT።"""
from hashlib import sha256
from math import prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_join_plan import selection
from sm83_v32_dot_collect import JOIN
from sm83_v32_dot_plan import reads
from sm83_v32_dot_floor import INVERSE


QA = 'c92559af4439f03e32a7ed2275262f15b54852eab9461e15eec34e74c66b05da'
KEYS = 'p cut reverse x y residue innerReads factorialReads inP inQ inA outP outQ outA'.split()


def decode(row, p, u, rev, a, b, expected):
    data = dict(zip(KEYS, map(int, row.split()), strict=True))
    x, y = (b, a) if rev else (a, b)
    check(list(data.values())[:6] == [p, u, rev, x, y, expected], ('E_DOT', p, u, rev))
    check(reads(x, y, 4) == (y, data['innerReads'], data['factorialReads']), 'E_READS')
    for key, count in (('in', x*y), ('out', y)):
        n, pairs, adds = [data[key+k] for k in 'PQA']
        check(0 <= n <= count and n <= pairs <= 4*n and 0 <= adds <= count-1, 'E_OPS')
    return data


def inverse(lines, pp):
    result = {}
    for (p, e, q), line in zip(pp, lines, strict=True):
        x, y, _ = line.split(maxsplit=2)
        check(0 <= int(x) == int(y) < q, 'E_INV')
        result[q] = int(x)
    return result


def full(tag, case, prior, pp, old, joined, dots):
    check(tag == prior['tag'], 'E_TAG')
    B, M, small, large = selection(case, pp)
    residue = inverse(old, pp)
    targets = {(u, p) for p in prior['sampledPrimes'] for u in range(1, len(case['L']))}
    targets.update((prior['best'], p) for p in large)
    check(len(targets) == prior['checks'], 'E_CUT')
    totals = {k: 0 for k in KEYS[6:]}
    stamp, chosen = sha256(), {}
    outer = terms = 0
    for u, p in sorted(targets):
        label, prime, cut, a, b, _, _, _, _, r, r2, _ = next(joined).split()
        check((label.decode(), int(prime), int(cut)) == (tag, p, u)
              and int(r) == int(r2) == residue[p], 'E_PRIOR')
        line = next(dots)
        stamp.update(line)
        data = decode(line, p, u, int(int(a) < int(b)), int(a), int(b), int(r))
        if u == prior['best']:
            chosen[p] = data['residue']
        outer += data['y']
        terms += data['x']*data['y']
        for key in totals:
            totals[key] += data[key]
    # ለነፍስ ወከፍ q መጠነ ማኅበር ይመዓረይ 1 በq ወ0 በካልኦት መክፈሊታት።
    values = [(q, residue[q]) for p, e, q in small]+[(p, chosen[p]) for p in large]
    check(prod(q for q, x in values) == M and M > B and len(small) == 757, 'E_BOUND')
    N = sum(x*(M//q)*pow(M//q, -1, q) for q, x in values) % M
    count = sha256(format(N, 'x').encode('ascii')).hexdigest()
    check(0 < N <= B and N.bit_length() == case['Nbits']
          and count == case['countSHA256'] == prior['crt']['countSHA256']
          and all(N % q == x for q, x in residue.items()), 'E_CRT')
    print(tag, len(targets), terms, len(values), count)
    return dict(tag=tag, matchedCuts=len(targets), terms=terms, outerReads=outer,
                totals=totals, rowsSHA256=stamp.hexdigest(), smallPowers=len(small),
                fromDot=len(large), allPowers=len(residue), Bbits=B.bit_length(),
                Mbits=M.bit_length(), Nbits=N.bit_length(), countSHA256=count)


def main():
    base, skew, qa, old, joined, dots, out = map(Path, sys.argv[1:])
    prior = source(qa, QA)
    raw, j, d = [p.read_bytes() for p in (old, joined, dots)]
    check(prior['result'] == 'PASS' and sha256(raw).hexdigest() == prior['inverseSHA256'] == INVERSE
          and sha256(j).hexdigest() == JOIN == prior['transcriptSHA256'], 'E_INPUT')
    pp = powers()
    old = raw.splitlines()
    n = len(pp)
    js, ds = iter(j.splitlines()), iter(d.splitlines(keepends=True))
    results = [full(tag, c, prior['inputs'][i], pp, old[i*4*n:(i*4+1)*n], js, ds)
               for i, (tag, c) in enumerate(cases(base, skew))]
    check(len(old) == 8*n and next(js, None) is None and next(ds, None) is None, 'E_END')
    report = dict(projectID=PROJECT, schema='sm83-v32-dot-qa-v1', result='PASS', fields=KEYS,
                  inverseSHA256=INVERSE, joinSHA256=JOIN, dotSHA256=sha256(d).hexdigest(),
                  inputs=results, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
