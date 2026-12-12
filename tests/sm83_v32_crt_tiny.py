# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምምላሰ N እምትራፋት በክልኤቱ ተራ ወምርመራ በሥርዓተ ግብራት።"""
import json
import subprocess
import sys
from hashlib import sha256
from itertools import product
from math import comb, factorial, gcd, prod
from pathlib import Path

from sm83_v32_hierarchy_tiny import event_count


def check(ok, code):
    if not ok:
        raise ArithmeticError(code)


def inputs():
    for m in range(5):
        for lengths in product((2, 3, 4), repeat=m):
            for s in range(5):
                yield s, lengths
    yield 0, (2,)*7
    yield 2, (4, 7, 11, 5)
    yield 0, (123, 2)
    yield 1, (2, 123)
    yield 15, (123, 4)
    yield 136, (123,)


def plan(bound, high):
    # አሐዱ e ለነፍስ ወከፍ p፡ ወM ይዕበ እምB።
    powers = [(2, 15 if high else 2), (3, 10 if high else 2),
              (5, 1), (251, 2), (257, 1), (65521, 1)]
    total = prod(p**e for p, e in powers)
    for p in (7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83):
        if total > bound:
            break
        q, e = p, 1
        while q*p <= 65535:
            q *= p
            e += 1
        check(gcd(total, q) == 1, 'E_PRIME')
        total *= q
        powers.append((p, e))
    check(total > bound and len({p for p, _ in powers}) == len(powers), 'E_PRODUCT')
    return powers, total


def main():
    binary, output = map(Path, sys.argv[1:])
    rows, lines = [], []
    for s, lengths in inputs():
        t = s+sum(lengths)
        bound, r = divmod(factorial(t), factorial(s)*prod(map(factorial, lengths)))
        # ወሰን d=t ይፈቅድ ኵሎ መካናተ ቀዳሚ ግብር ዘድኅራዊ ምልክት።
        n = event_count(s, lengths, t)
        check(r == 0 and 0 < n <= bound, 'E_BOUND')
        if not lengths:
            check(n == 1, 'E_EMPTY')
        if len(lengths) == 1:
            check(n == comb(t-1, s), 'E_SINGLE')
        powers, total = plan(bound, t >= 123)
        rows.append((t, n, bound, powers, total))
        for rev in (0, 1):
            for p, e in powers:
                lines.append(' '.join(map(str, (s, len(lengths), rev, p, e, *lengths))))

    request = ('\n'.join(lines)+'\n').encode('ascii')
    run = subprocess.run([str(binary.resolve())], input=request, stdout=subprocess.PIPE,
                         check=True, timeout=30)
    answers = run.stdout.splitlines()
    check(len(answers) == len(lines), 'E_LINES')
    pos = zeros = zero_powers = small = wrap = reconstructions = 0
    digest = sha256()
    for t, n, bound, powers, total in rows:
        for _ in (0, 1):
            # ነፍስ ወከፍ ሚዛን 1 በq ወ0 በካልኣን መክፈልት።
            z = 0
            for p, e in powers:
                q = p**e
                fields = answers[pos].split()
                check(fields and fields[0].isdigit(), 'E_FORMAT')
                residue = int(fields[0])
                check(0 <= residue < q <= 65535 and residue == n % q, f'E_RESIDUE_{pos}')
                digest.update(f'{residue}\n'.encode('ascii'))
                pos += 1
                zeros += residue == 0
                zero_powers += residue == 0 and e >= 2
                small += p <= t and e >= 2
                other = total//q
                z += residue*other*pow(other, -1, q)
            check(z % total == n <= bound < total, 'E_CRT')
            wrap += n > 65535
            reconstructions += 1
    check(pos == len(answers) and 0 < zero_powers < zeros and small and wrap, 'E_COVER')
    report = dict(projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ', schema='sm83-v32-crt-tiny-v1',
                  result='PASS', cases=len(rows), reconstructions=reconstructions,
                  largeCounts=wrap, residues=pos, zeroResidues=zeros,
                  zeroPrimePowers=zero_powers, smallPrimePowers=small,
                  largestBoundBits=max(row[2].bit_length() for row in rows),
                  maxModuli=max(len(row[3]) for row in rows),
                  requestSHA256=sha256(request).hexdigest(), residuesSHA256=digest.hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
