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
DIVISORS = [1, 2, 7, M]
DIVISOR_TEXT = ['1', '2', '7', str(M)]
MULTIPLIERS = [-2, -1, 1, 2]
INVALID = ['', '-', '--1', '+1']

def sign(x):
    return (x > 0) - (x < 0)

def expected_rows():
    out = []
    for raw, x in zip(VALUE_TEXT, VALUES):
        out.append(f'SIGN|{raw}|{sign(x)}|{x}')
        out.append(f'CMPZERO|{raw}|{sign(x)}')
    for ra, a in zip(VALUE_TEXT, VALUES):
        for rb, b in zip(VALUE_TEXT, VALUES):
            out.append(f'CMP|{ra}|{rb}|{sign(a-b)}')
    for raw, a in zip(VALUE_TEXT, VALUES):
        for rd, d in zip(DIVISOR_TEXT, DIVISORS):
            out.append(f'MOD|{raw}|{rd}|{a % d}')
    for raw, a in zip(VALUE_TEXT, VALUES):
        for rd, d in zip(DIVISOR_TEXT, DIVISORS):
            if a < 0:
                out.append(f'DIV|{raw}|{rd}|ERR|ERangeError')
            else:
                q, r = divmod(a, d)
                out.append(f'DIV|{raw}|{rd}|OK|{q}|{r}')
    for rd in ['0', '-1']:
        out.append(f'DIVISOR_GATE|1|{rd}|ERR|EDivByZero')
    for raw, a in zip(VALUE_TEXT, VALUES):
        if a < 0 or a > 2**32-1:
            out.append(f'U32|{raw}|ERR|ERangeError')
        else:
            out.append(f'U32|{raw}|OK|{a}')
    for raw, a in zip(VALUE_TEXT, VALUES):
        if a < -(2**63) or a > 2**63-1:
            out.append(f'I64|{raw}|ERR|ERangeError')
        else:
            out.append(f'I64|{raw}|OK|{a}')
    for raw, a in zip(VALUE_TEXT, VALUES):
        for b in MULTIPLIERS:
            out.append(f'MUL|{raw}|{b}|{a*b}')
    out.append('FROMI64|LOW64|-9223372036854775808|0')
    for raw in INVALID:
        out.append(f'PARSE|{raw}|ERR|EConvertError')
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actual', required=True)
    ap.add_argument('--red-exit', required=True)
    ap.add_argument('--red-log', required=True)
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
    rc_text = Path(args.red_exit).read_text(encoding='utf-8').strip()
    red_log = Path(args.red_log).read_text(encoding='utf-8', errors='replace')
    red_ok = rc_text.isdigit() and int(rc_text) != 0 and 'ERangeError' in red_log
    if not red_ok:
        diff.append(f'EXPECTED_RED|exit={rc_text}|ERangeError_present={"ERangeError" in red_log}')
        Path(args.diff).write_text('\n'.join(diff) + '\n', encoding='utf-8')
    summary = [
        f'total_expected_rows={len(expected)}',
        f'actual_rows={len(actual)}',
        f'mismatches={len(diff)}',
        'sign=17',
        'compare=289',
        'mod=68',
        'div=68',
        'divisor_gate=2',
        'uint32=17',
        'int64=17',
        'multiply=68',
        'from_int64_low=1',
        'invalid_parse=4',
        f'negative_gate_red_exit={rc_text}',
        f'negative_gate_red_erangeerror={str("ERangeError" in red_log).lower()}',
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
