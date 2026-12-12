# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ዕቀተ c ወስሌተ c በበመስመር ምስለ ቍጽረ ግብራት ወወሰነ 5778።"""
import json
import subprocess
import sys
from hashlib import sha256
from itertools import accumulate, product
from math import comb, factorial, isqrt, prod
from pathlib import Path

from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_share_tiny import cases, check, moduli


def prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p)+1))


def inputs():
    for s, lengths in cases():
        yield s, lengths, event_count(s, lengths, s+sum(lengths))
    # ለአሐዱ መስመር ድኅራዊ ግብር ተወስነ። ኅረይ L−1 መካናት እም5777።
    yield 5778, (), 1
    for length in (2, 3, 123):
        yield 5778-length, (length,), comb(5777, length-1)


def plan(bound, edge):
    # ቀዳምያን በክልኤቱ ወገን ዘ5778። ወስክ እስከ M>B።
    pp, total = moduli(1 if edge else bound)
    pp.extend([(5749, 1), (5779, 1)])
    total *= 5749*5779
    for p in range(65519, 5779, -2):
        if total > bound:
            break
        if prime(p):
            pp.append((p, 1))
            total *= p
    check(len({p for p, _ in pp}) == len(pp) and (65521, 1) in pp, 'E_DISTINCT')
    check(total == prod(p**e for p, e in pp) > bound and
          all(prime(p) and 1 < p**e <= 65535 for p, e in pp), 'E_MODULI')
    return pp, total


def exact(s, lengths, rev, block, expected):
    m = len(lengths)
    k = [t-2 for t in (lengths[::-1] if rev else lengths)] + [s if rev else 0]
    y = list(accumulate((v+1 for v in k[:-1]), initial=0 if rev else s))
    high = max((a for a, v in zip(y, k, strict=True) if v > 0), default=0)
    ready = {(m, d): comb(y[m]-d+k[m], k[m]) for d in range(y[m]+1)}
    ready.update({(j, y[j]+1): 0 for j in range(m)})
    # እምምሉእ ቍጽር ዘእንበለ ክፍለት አውፅእ ምእትዋተ ነፍስ ወከፍ ብዜት።
    cells = []
    visits = sorted(((m-1-j)//block, -d, -j) for j in range(m) for d in range(y[j]+1))
    for group, neg_d, neg_j in visits:
        j, d = -neg_j, -neg_d
        r = m-1-block*group
        check((j, d) not in ready and (j, d+1) in ready and (j+1, d) in ready, 'E_ORDER')
        c = comb(y[j]-d+k[j], k[j])
        old = ready[j+1, d]
        ready[j, d] = ready[j, d+1]+c*old
        cells.append((c, old, ready[j, d+1], j == r, j == max(0, r+1-block)))
    check(len(cells) == sum(y[:-1])+m and ready[0, 0] == expected, 'E_EXACT')
    return cells, high


def profile(cells, q):
    zero = empty = unit = products = pairs = adds = reads = writes = 0
    reductions = wraps = 0
    for a, b, carry, top, bottom in cells:
        c, old = a % q, b % q
        writes += bottom
        reads += top and c != 0
        if c == 0:
            zero += 1
        elif old == 0:
            empty += 1
        elif c == 1 or old == 1:
            unit += 1
        else:
            products += 1
            pairs += ((c.bit_length()+7)//8)*((old.bit_length()+7)//8)
        adds += c*old % q != 0
        reductions += c*old >= q
        wraps += carry % q + (c*old % q) >= q
    return (len(cells), zero, empty, unit, products, pairs, adds, reads, writes), reductions, wraps


def main():
    binary, output = map(Path, sys.argv[1:])
    check([p for p in range(5749, 5780) if prime(p)] == [5749, 5779], 'E_BOUNDARY')
    lines, plans = [], []
    count = edges = 0
    for s, lengths, n in inputs():
        total = s+sum(lengths)
        bound = factorial(total)//(factorial(s)*prod(map(factorial, lengths)))
        check(0 < n <= bound and total <= 5778, 'E_BOUND')
        count += 1
        edges += total == 5778
        pp, modulus = plan(bound, total == 5778)
        for rev, block in product((0, 1), (3, 4)):
            cells, high = exact(s, lengths, rev, block, n)
            refs = []
            for p, e in pp:
                lines.append(' '.join(map(str, (s, len(lengths), rev, p, e, block, *lengths))))
                q = p**e
                counts, reductions, wraps = profile(cells, q)
                last = high if p > 5778 else 0
                refs.append((p, e, (n % q, n % q, *counts, last, reductions, wraps, max(0, last-1))))
            plans.append((n, modulus, refs))
    data = ('\n'.join(lines)+'\n').encode('ascii')
    child = subprocess.run([str(binary.resolve())], input=data, stdout=subprocess.PIPE,
                           check=True, timeout=30)
    answers = child.stdout.splitlines()
    check(len(answers) == len(lines), 'E_LENGTH')
    index = zeros = powers = large = active = maximum = 0
    trace = sha256()
    for n, modulus, refs in plans:
        table = stream = 0
        for p, e, ref in refs:
            fields = answers[index].split()
            check(len(fields) == 26 and all(v.isdigit() for v in fields), 'E_RECORD')
            got = tuple(map(int, fields[:15]))
            check(got == ref, ('E_RESULT', index, lines[index], got, ref))
            trace.update(b' '.join(fields)+b'\n')
            q = p**e
            u = modulus//q
            weight = u*pow(u, -1, q)
            table += got[0]*weight
            stream += got[1]*weight
            zeros += got[0] == 0
            powers += e > 1 and got[0] == 0
            large += p > 5778
            active += got[11] > 0
            maximum = max(maximum, got[11])
            index += 1
        check(table % modulus == n == stream % modulus, 'E_CRT')
    check(0 < powers < zeros and 0 < active < large < index and maximum == 5775, 'E_COVERAGE')
    report = dict(projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ', schema='sm83-v32-inverse-tiny-v1',
                  result='PASS', eventCases=count-edges, boundaryCases=edges, schedules=len(plans),
                  residuesPerMethod=index, zeroResidues=zeros, zeroPrimePowers=powers,
                  largePrimeRequests=large, nonemptyInverse=active, invMax=maximum,
                  fieldsCompared=15, requestSHA256=sha256(data).hexdigest(),
                  resultsSHA256=trace.hexdigest(), targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
