#!/usr/bin/env python3
import argparse
from pathlib import Path

M = 170141183460469231731687303715884105727
VALUES = [
    -M-1, -M, -9223372036854775809, -9223372036854775808,
    -4294967296, -2, -1, 0, 0, 1, 2, 4294967295,
    4294967296, 9223372036854775807, 9223372036854775808, M, M+1
]
VALUE_TEXT = [
    '-170141183460469231731687303715884105728',
    '-170141183460469231731687303715884105727',
    '-9223372036854775809',
    '-9223372036854775808',
    '-4294967296', '-2', '-1', '-0', '0', '1', '2',
    '4294967295', '4294967296', '9223372036854775807',
    '9223372036854775808',
    '170141183460469231731687303715884105727',
    '170141183460469231731687303715884105728'
]
DIVISORS = [-M, -7, -2, -1, 1, 2, 7, M]
DIVISOR_TEXT = [
    '-170141183460469231731687303715884105727',
    '-7', '-2', '-1', '1', '2', '7',
    '170141183460469231731687303715884105727'
]
ZERO_GATE = [('-1', -1), ('0', 0), ('1', 1)]

def expected_rows():
    out = []
    for raw_a, a in zip(VALUE_TEXT, VALUES):
        for raw_b, b in zip(DIVISOR_TEXT, DIVISORS):
            r = a % abs(b)
            q = (a - r) // b
            if not (a == q * b + r and 0 <= r < abs(b)):
                raise AssertionError(f'Python oracle invariant failed: A={a}, B={b}, Q={q}, R={r}')
            out.append(f'DIVSIGNED|{raw_a}|{raw_b}|OK|{q}|{r}')
    for raw_a, a in ZERO_GATE:
        out.append(f'ZERO_GATE|{raw_a}|0|ERR|EDivByZero')
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actual', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--summary', required=True)
    ap.add_argument('--diff', required=True)
    args = ap.parse_args()

    expected = expected_rows()
    actual = Path(args.actual).read_text(encoding='utf-8').splitlines()
    diff = []
    if len(actual) != len(expected):
        diff.append(f'ROW_COUNT|expected={len(expected)}|actual={len(actual)}')
    for i, (e, a) in enumerate(zip(expected, actual), 1):
        if e != a:
            diff.append(f'ROW|{i}|EXPECTED|{e}|ACTUAL|{a}')

    Path(args.out).write_text('\n'.join(expected) + '\n', encoding='utf-8')
    Path(args.diff).write_text('\n'.join(diff) + ('\n' if diff else ''), encoding='utf-8')
    summary = [
        f'total_expected_rows={len(expected)}',
        f'actual_rows={len(actual)}',
        f'signed_division_rows={len(VALUES) * len(DIVISORS)}',
        f'zero_divisor_gate_rows={len(ZERO_GATE)}',
        f'mismatches={len(diff)}',
        'euclidean_identity_and_remainder_bounds=checked_by_python_and_native_probe',
    ]
    Path(args.summary).write_text('\n'.join(summary) + '\n', encoding='utf-8')
    print('\n'.join(summary))
    if diff:
        print('DIFF_BEGIN')
        for item in diff[:40]:
            print(item)
        print('DIFF_END')
        raise SystemExit(1)

if __name__ == '__main__':
    main()
