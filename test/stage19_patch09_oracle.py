#!/usr/bin/env python3
"""Independent integer oracle, reads actual Native stdout; no Fortran imports."""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path

M = (1 << 127) - 1
ORDERS = list(permutations(range(1, 7)))
VECTORS = [(1, 13, (11, 23, 37, 53, 71, 97), (2, 3, 5)),
           (46, M - 1, tuple(M - t for t in (2, 3, 5, 7, 11, 13)), (17, 19, 23))]
REPEATS = (1, 720, 6)
NEG = [('I_LOW', 1), ('I_HIGH', 1), ('ORDER_DUP', 2), ('ORDER_RANGE', 2),
       ('DROP_ZERO', 3), ('DROP_HIGH', 3), ('BOWL_ZERO', 4), ('BOWL_HIGH', 4), ('STONE_ZERO', 5)]
def save(x):
    return (x - 1) % M + 1

def values(vec, order):
    i, d, b, s = vec
    return tuple(save(d*d + s[k]*b[order[k]-1] + (3,5,7)[k]*i) for k in range(3)) + (0,0,0)

def check(lines=None):
    expected = []
    hist = Counter()
    match = diverge = zeros = 0
    for f, vec in enumerate(VECTORS, 1):
        legacy = values(vec, (1,2,3,4,5,6))
        for j, order in enumerate(ORDERS, 1):
            correct = values(vec, order)
            diffs = tuple(legacy[k] != correct[k] for k in range(3))
            if diffs != tuple(order[k] != k+1 for k in range(3)):
                raise ValueError('fixture modular collision')
            hist[sum(diffs)] += 1
            match += 3 - sum(diffs)
            diverge += sum(diffs)
            zeros += 3
            if not all(1 <= x <= M for x in correct[:3]) or correct[3:] != (0,0,0):
                raise ValueError('oracle range failure')
            expected.append('|'.join(map(str, ('ROW', f, j, *order, *correct))))
        for j in REPEATS:
            expected.append('|'.join(map(str, ('REPEAT', f, j, *ORDERS[j-1], *values(vec, ORDERS[j-1])))))
    expected += [f'REJECT|{tag}|{status}' for tag, status in NEG]
    expected += [f'SAVE|{tag}|{save(x)}' for tag,x in
                 [('ZERO',0),('M',M),('M_PLUS_ONE',M+1),('SQUARE',(M-1)**2)]]
    expected.append('STAGE19_PROBE_COMPLETE')
    if len(ORDERS)!=720 or ORDERS[5]!=(1,2,3,6,5,4):
        raise ValueError('permutation setup')
    if (match, diverge, zeros, hist) != (720,3600,4320,Counter({0:12,1:108,2:468,3:852})):
        raise ValueError('divergence histogram')
    if lines is not None:
        if len(lines)!=len(expected):
            raise ValueError(f'record count {len(lines)} != {len(expected)}')
        for n,(actual,want) in enumerate(zip(lines,expected),1):
            if actual!=want:
                raise ValueError(f'line {n}: actual={actual!r}, expected={want!r}')
    return expected

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stdout', nargs='?', type=Path)
    parser.add_argument('--self-test', action='store_true')
    args=parser.parse_args()
    if args.self_test:
        rows=check()
        if len(rows)!=1460: raise ValueError('self-test count')
        check(rows)
        bad=rows.copy()
        bad[0]=bad[0][:-1]+'1'
        try: check(bad)
        except ValueError: pass
        else: raise ValueError('corruption not detected')
        print('STAGE19_ORACLE_SELFTEST_PASS')
    else:
        if args.stdout is None: parser.error('stdout required')
        check(args.stdout.read_text(encoding='ascii').splitlines())
        print('STAGE19_ROWS=1440; POURS=8640; ORDER_IDS=8640; PRESERVED_ACTIVE=720; CORRECTED_ACTIVE=3600; ZEROS=4320; CORRECTED_ROWS=1428')
        print('STAGE19_REPEATS=6/6; NEGATIVE=9/9; SAVE=4/4')
        print('STAGE19_NATIVE_GATE_PASS')
if __name__=='__main__':
    main()
