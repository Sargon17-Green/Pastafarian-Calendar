# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ተራ ዘሕዋሳት ወምክፋለ ንባብ ለሕብረ 3 ወ4 መስመራት።"""
import json
import subprocess
import sys
from hashlib import sha256
from itertools import accumulate, product
from math import comb, factorial, prod
from pathlib import Path

from sm83_v32_hierarchy_tiny import event_count


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def cases():
    for m in range(5):
        for lengths in product((2, 3, 4), repeat=m):
            for s in range(4):
                yield s, lengths
    for m in range(5, 9):
        yield 0, (2,)*m
        yield 1, (3,)*m
        yield 2, (2, 3, 2, 4, 3, 2, 3, 2)[:m]
        yield 3, (3, 2, 2, 3, 2, 4, 2, 2)[:m]
    yield 0, (123, 2, 123)
    yield 4, (4, 3, 2, 4, 3)
    yield 136, (123,)


def moduli(bound):
    # አሐዱ ኃይል ለበበp። ዕቀብ M>B ለምምላሰ N።
    plan = [(2, 2), (3, 2), (5, 1), (7, 3), (251, 2), (257, 1), (65521, 1)]
    modulus = prod(p**e for p, e in plan)
    for p in (11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83):
        if modulus > bound:
            break
        e = 1
        while p**(e+1) <= 65535:
            e += 1
        plan.append((p, e))
        modulus *= p**e
    check(modulus > bound, 'E_MODULUS')
    return plan, modulus


def schedule(s, lengths, rev, block, expected):
    order = lengths[::-1] if rev else lengths
    m, h = len(order), s if rev else 0
    k = [a-2 for a in order]
    y = list(accumulate((a-1 for a in order), initial=0 if rev else s))
    # ሥራዕ ኵሎ ሕዋሳተ በክፍል ወድኅሬሁ በd ወj።
    visits = sorted(((m-1-j)//block, -d, -j) for j in range(m) for d in range(y[j]+1))
    ready = {(m, d): comb(y[m]-d+h, h) for d in range(y[m]+1)}
    ready.update({(j, y[j]+1): 0 for j in range(m)})
    table, last = {}, {}
    separated = 0
    for group, neg_d, neg_j in visits:
        d, j = -neg_d, -neg_j
        check((j, d) not in ready, 'E_REPEAT')
        check((j, d+1) in ready and (j+1, d) in ready, 'E_ORDER')
        x = y[j]-d
        key = group, k[j], x
        if key not in table:
            table[key] = comb(x+k[j], k[j])
        elif last[key] > j+1:
            separated += 1
        last[key] = j
        ready[j, d] = ready[j, d+1]+table[key]*ready[j+1, d]

    # ለአሐዱ k ውስተ ክፍል ይበቅዕ 0≤x≤max y_j።
    count = 0
    for right in range(m-1, -1, -block):
        rows = range(max(0, right-block+1), right+1)
        for label in {k[j] for j in rows}:
            count += 1+max(y[j] for j in rows if k[j] == label)
    cells = sum(y[:-1])+m
    check(len(visits) == cells and len(table) == count, 'E_SHARING')
    check(ready[0, 0] == expected, 'E_COUNT')
    return cells, count, cells-count, separated


def main():
    binary, output = map(Path, sys.argv[1:])
    lines, plans = [], []
    counts = {b: dict(schedules=0, cells=0, distinct=0, saved=0, separated=0)
              for b in (3, 4)}
    cases_seen = 0
    for s, lengths in cases():
        total = s+sum(lengths)
        n = event_count(s, lengths, total)
        bound = factorial(total)//(factorial(s)*prod(map(factorial, lengths)))
        check(0 < n <= bound, 'E_BOUND')
        cases_seen += 1
        pp, modulus = moduli(bound)
        for rev, block in product((0, 1), (3, 4)):
            cells, distinct, saved, separated = schedule(s, lengths, rev, block, n)
            stats = counts[block]
            stats['schedules'] += 1
            stats['cells'] += cells
            stats['distinct'] += distinct
            stats['saved'] += saved
            stats['separated'] += separated
            plans.append((n, pp, modulus, (cells, distinct, saved)))
            for p, e in pp:
                lines.append(' '.join(map(str, (s, len(lengths), rev, p, e, block, *lengths))))

    data = ('\n'.join(lines)+'\n').encode('ascii')
    child = subprocess.run([str(binary.resolve())], input=data, stdout=subprocess.PIPE,
                           check=True, timeout=30)
    answers = child.stdout.splitlines()
    check(len(answers) == len(lines), 'E_LENGTH')
    index = zeros = nontrivial_zeros = 0
    trace = sha256()
    for n, pp, modulus, profile in plans:
        rebuilt = 0
        for p, e in pp:
            q = p**e
            fields = answers[index].split()
            check(len(fields) >= 4 and all(t.isdigit() for t in fields[:4]), 'E_RECORD')
            r, cells, distinct, saved = map(int, fields[:4])
            check(r == n % q and (cells, distinct, saved) == profile, f'E_RESULT_{index}')
            trace.update(f'{r} {cells} {distinct} {saved}\n'.encode('ascii'))
            zeros += r == 0
            nontrivial_zeros += r == 0 and e > 1
            m = modulus//q
            rebuilt += r*m*pow(m, -1, q)
            index += 1
        check(rebuilt % modulus == n, 'E_RECONSTRUCT')
    check(index == len(lines) and 0 < nontrivial_zeros < zeros and
          all(0 < t['separated'] < t['saved'] for t in counts.values()), 'E_COVERAGE')
    report = dict(projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ', schema='sm83-v32-share-tiny-v1',
                  result='PASS', cases=cases_seen, schedules=len(plans), residues=index,
                  zeroResidues=zeros, zeroPrimePowers=nontrivial_zeros, blocks=counts,
                  requestSHA256=sha256(data).hexdigest(), resultsSHA256=trace.hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
