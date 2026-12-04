#!/usr/bin/env python3
"""Independent Python oracle for the QA-only normalized BI remainder routine."""
import argparse
import random
from pathlib import Path

BASE = 10000

def digits(value):
    if value == 0:
        return [0]
    out = []
    while value:
        value, rem = divmod(value, BASE)
        out.append(rem)
    return out

def from_digits(items):
    value = 0
    for item in reversed(items):
        value = value * BASE + item
    return value

def trim(items):
    items = list(items)
    while len(items) > 1 and items[-1] == 0:
        items.pop()
    return items

def mag_mul_small(items, multiplier):
    carry = 0
    out = []
    for item in items:
        raw = item * multiplier + carry
        carry, rem = divmod(raw, BASE)
        out.append(rem)
    while carry:
        carry, rem = divmod(carry, BASE)
        out.append(rem)
    return trim(out)

def mag_compare(a, b):
    a, b = trim(a), trim(b)
    if len(a) != len(b):
        return (len(a) > len(b)) - (len(a) < len(b))
    for x, y in zip(reversed(a), reversed(b)):
        if x != y:
            return (x > y) - (x < y)
    return 0

def mag_sub(a, b):
    out = []
    borrow = 0
    for i, x in enumerate(a):
        y = b[i] if i < len(b) else 0
        value = x - y - borrow
        if value < 0:
            value += BASE
            borrow = 1
        else:
            borrow = 0
        out.append(value)
    assert borrow == 0
    return trim(out)

def qdigit_fast(rem, den):
    if len(rem) < len(den):
        return 0, rem
    u_n = 0
    u_n1 = rem[-1]
    if len(rem) > len(den):
        u_n, u_n1 = rem[-1], rem[-2]
    qhat = min(BASE - 1, (u_n * BASE + u_n1) // den[-1])
    q = qhat
    while mag_compare(mag_mul_small(den, q), rem) > 0:
        q -= 1
    product = mag_mul_small(den, q)
    while q < BASE - 1:
        next_product = mag_mul_small(den, q + 1)
        if mag_compare(next_product, rem) <= 0:
            q += 1
            product = next_product
        else:
            break
    return q, mag_sub(rem, product)

def divmod_fast(num, den):
    q_msd = []
    rem = [0]
    for digit in reversed(num):
        new_rem = trim([digit] + rem)
        q_digit, rem = qdigit_fast(new_rem, den)
        q_msd.append(q_digit)
    return trim(list(reversed(q_msd))), trim(rem)

def divide_small(items, divisor):
    carry = 0
    q_msd = []
    for digit in reversed(items):
        raw = carry * BASE + digit
        q, carry = divmod(raw, divisor)
        q_msd.append(q)
    assert carry == 0
    return trim(list(reversed(q_msd)))

def fastmod(value, divisor):
    if divisor <= 0:
        raise ValueError("positive divisor required")
    if value < 0:
        return value % divisor
    if value == 0:
        return 0
    den = digits(divisor)
    factor = max(1, BASE // (den[-1] + 1))
    scaled_den = mag_mul_small(den, factor)
    scaled_num = mag_mul_small(digits(value), factor)
    _, scaled_rem = divmod_fast(scaled_num, scaled_den)
    return from_digits(divide_small(scaled_rem, factor))

def bi(value):
    if value == 0:
        return "(bi.zero)"
    sign = 1 if value > 0 else -1
    value = abs(value)
    ds = []
    while value:
        value, rem = divmod(value, BASE)
        ds.append(rem)
    return "(bi.make " + str(sign) + " [" + " ".join(map(str, ds)) + "])"

def host_selftest(seed=20261204, count=5000):
    rng = random.Random(seed)
    for _ in range(count):
        bits = rng.choice([1, 2, 10, 64, 127, 255, 500, 1000, 2000, 4000])
        divisor = rng.getrandbits(bits) or 1
        numerator = rng.getrandbits(rng.randint(1, max(1, bits * 2)))
        assert fastmod(numerator, divisor) == numerator % divisor
    return count

def build_cases():
    fixed_divisors = [
        1, 9999, 10000, 10001, (1 << 127) - 1, (1 << 127) + 1,
        (1 << 500) + 12345, (1 << 4000) + 0x12345,
    ]
    cases = []
    for index, divisor in enumerate(fixed_divisors, 1):
        numerators = [
            0, max(0, divisor - 1), divisor, divisor + 1,
            divisor * 9999 - 1, divisor * 9999,
            divisor * 10000 - 1, divisor * 10000 + 1,
        ]
        for j, numerator in enumerate(numerators, 1):
            compare = divisor.bit_length() <= 127 and numerator.bit_length() <= 254
            cases.append((f"fixed_d{index}_a{j}", numerator, divisor, numerator % divisor, compare))
    rng = random.Random(20261204)
    for index in range(1, 137):
        bits = rng.choice([1, 2, 10, 64, 127, 255, 500, 1000, 2000, 4000])
        divisor = rng.getrandbits(bits) or 1
        numerator = rng.getrandbits(rng.randint(1, max(1, bits * 2)))
        cases.append((f"random_{index:03d}", numerator, divisor, numerator % divisor, bits <= 127))
    assert len(cases) == 200
    return cases

HEADER = '''load "src/exact_integer.logo
load "src/stage02_context.logo
load "qa/logo_choose_wide_candidate.logo
make "CWFM.CASES 0
make "CWFM.CHECKS 0
make "CWFM.FAILED "false
print [CW_FASTMOD_NATIVE_BOOT]
to cwfm.require :ok :tag
  make "CWFM.CHECKS (:CWFM.CHECKS + 1)
  if not :ok [
    make "CWFM.FAILED "true
    print sentence [CW_FASTMOD_FAIL] :tag
  ]
end
to cwfm.valid :a :d :expect :compareBuiltin :tag
  make "CWFM.CASES (:CWFM.CASES + 1)
  localmake "got qa.cw.regmod.fast :a :d
  cwfm.require (monster.stage02.bi.canonical :got) (list :tag [canonical])
  cwfm.require (equalp :got :expect) (list :tag [python_modulo])
  if :compareBuiltin [
    cwfm.require (equalp :got (bi.regmod :a :d)) (list :tag [existing_divmod_crosscheck])
  ]
end
'''

def generate(path):
    selftests = host_selftest()
    cases = build_cases()
    builtin = sum(1 for _, _, _, _, compare in cases if compare)
    checks = 2 * len(cases) + builtin
    lines = [HEADER]
    for i, (tag, numerator, divisor, expected, compare) in enumerate(cases, 1):
        flag = '"true' if compare else '"false'
        lines.append('(cwfm.valid\n ' + bi(numerator) + '\n ' + bi(divisor) + '\n ' + bi(expected) + '\n ' + flag + '\n [fm' + str(i).zfill(3) + '_' + tag + ']\n)\n')
    lines.append(f'''
if :CWFM.FAILED [print [CW_FASTMOD_NATIVE_FAIL] stop]
if :CWFM.CASES <> 200 [print [CW_FASTMOD_NATIVE_COUNT_FAIL] stop]
if :CWFM.CHECKS <> {checks} [print [CW_FASTMOD_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [CW_FASTMOD_NATIVE_CASES] :CWFM.CASES
print sentence [CW_FASTMOD_NATIVE_CHECKS] :CWFM.CHECKS
print [CW_FASTMOD_NATIVE_PASS]
''')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(lines), encoding='utf-8')
    print(f'CW_FASTMOD_HOST_SELFTEST {selftests}')
    print('CW_FASTMOD_HOST_CASES 200')
    print(f'CW_FASTMOD_BUILTIN_COMPARE_CASES {builtin}')
    print('CW_FASTMOD_NATIVE_EXPECTED 200')
    print(f'CW_FASTMOD_NATIVE_CHECKS_EXPECTED {checks}')
    print('CW_FASTMOD_HOST_PASS')
    print('CW_FASTMOD_NATIVE_NOT_RUN')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    generate(args.output)
