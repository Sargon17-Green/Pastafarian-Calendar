#!/usr/bin/env python3
"""Independent exact-integer oracle and Native fixture for CHOOSE.RANK dispatch."""
import argparse
from pathlib import Path

M = (1 << 127) - 1


def advance(value: int, step: int, modulus: int) -> int:
    if step == 1:
        return 1 if value == modulus else value + 1
    if step == -1:
        return modulus if value == 1 else value - 1
    raise ValueError(step)


def minimum_width(count: int, base: int):
    width = 1
    space = base
    while space < count:
        space *= base
        width += 1
    return width, space


def enumerated_initial(first: int, step: int, width: int, base: int) -> int:
    digits = []
    value = first
    for _ in range(width):
        digits.append(value - 1)
        value = advance(value, step, base)
    wide = 0
    for digit in reversed(digits):
        wide = wide * base + digit
    return wide + 1


def formula_initial(first: int, step: int, width: int, base: int) -> int:
    wide = 1
    place = 1
    for index in range(width):
        digit = 1 + ((first - 1 + step * index) % base)
        wide += (digit - 1) * place
        place *= base
    return wide


def literal_choice(first: int, step: int, count: int, base: int):
    width, space = minimum_width(count, base)
    candidate = enumerated_initial(first, step, width, base)
    limit = space - space % count
    walked = 0
    while candidate > limit:
        candidate = advance(candidate, step, space)
        walked += 1
        if walked > space:
            raise AssertionError("candidate cycle has no accepted point")
    return 1 + (candidate - 1) % count, walked


def mathematical_choice(first: int, step: int, count: int, base: int):
    width, space = minimum_width(count, base)
    initial = enumerated_initial(first, step, width, base)
    limit = space - space % count
    if initial <= limit:
        return 1 + (initial - 1) % count, width
    if step == 1:
        return 1, width
    return count, width


def host_selftest() -> int:
    cases = 0
    for base in range(2, 7):
        for width in range(1, 4):
            low = 1 if width == 1 else base ** (width - 1) + 1
            for count in range(low, base ** width + 1):
                for first in range(1, base + 1):
                    for step in (-1, 1):
                        assert enumerated_initial(first, step, width, base) == formula_initial(first, step, width, base)
                        got, _ = literal_choice(first, step, count, base)
                        want, observed_width = mathematical_choice(first, step, count, base)
                        assert observed_width == width
                        assert got == want, (base, width, count, first, step, got, want)
                        cases += 1
    return cases


def valid_cases():
    counts = [
        ("one", 1),
        ("M_minus_one", M - 1),
        ("M", M),
        ("M_plus_one", M + 1),
        ("M2_minus_one", M ** 2 - 1),
        ("M2", M ** 2),
        ("M2_plus_one", M ** 2 + 1),
        ("M31_plus_one", M ** 31 + 1),
        ("M32_plus_one", M ** 32 + 1),
        ("M64", M ** 64),
        ("M64_plus_one", M ** 64 + 1),
    ]
    for label, count in counts:
        width, _ = minimum_width(count, M)
        for step in (-1, 1):
            first = 1 if step == -1 else M - width + 1
            expected, expected_width = mathematical_choice(first, step, count, M)
            assert expected_width == width
            yield label + ("_minus" if step == -1 else "_plus"), first, step, count, expected

    # UCBLogo numeric equality treats 1.0 and -1.0 as the same numeric values
    # as 1 and -1. Verify this on both dispatcher paths without weakening 1.5 rejection.
    float_cases = [
        ("M_float_minus", 1, -1.0, M),
        ("M_float_plus", M, 1.0, M),
        ("M_plus_one_float_minus", 1, -1.0, M + 1),
        ("M_plus_one_float_plus", M - 1, 1.0, M + 1),
    ]
    for label, first, step, count in float_cases:
        expected, _ = mathematical_choice(first, int(step), count, M)
        yield label, first, step, count, expected


def bi(value: int) -> str:
    if value == 0:
        return '(bi.zero)'
    sign = 1 if value > 0 else -1
    value = abs(value)
    digits = []
    while value:
        value, digit = divmod(value, 10000)
        digits.append(str(digit))
    return '(bi.make ' + str(sign) + ' [' + ' '.join(digits) + '])'


def invalid_cases():
    one = bi(1)
    three = bi(3)
    two = bi(2)
    return [
        ('"bad', three, two),
        ('[]', three, two),
        ('[' + one + ']', three, two),
        ('[' + one + ' 0]', three, two),
        ('[' + one + ' 2]', three, two),
        ('[' + one + ' 1.5]', three, two),
        ('[' + bi(0) + ' 1]', three, two),
        ('[' + bi(M + 1) + ' 1]', three, two),
        ('[' + one + ' 1]', bi(0), two),
        ('[' + one + ' 1]', bi(-1), two),
        ('[' + one + ' 1]', '[1 [1 0]]', two),
        ('[' + one + ' 1]', '"bad', two),
        ('[' + one + ' 1.5]', bi(M + 1), two),
    ]


HEADER = '''load "src/exact_integer.logo
load "src/stage02_context.logo
load "src/stage02_choose_short.logo
load "qa/logo_choose_wide_limb_candidate_v3.logo
load "qa/logo_choose_rank_candidate.logo
make "QR.CASES 0
make "QR.CHECKS 0
make "QR.FAILED "false
print [QR_NATIVE_BOOT]
to qr.require :ok :tag
  make "QR.CHECKS (:QR.CHECKS + 1)
  if not :ok [
    make "QR.FAILED "true
    print sentence [QR_FAIL] :tag
  ]
end
to qr.valid :stream :N :expect :tag
  make "QR.CASES (:QR.CASES + 1)
  print sentence [QR_CASE_START] :tag
  localmake "got monster.stage02.choose.rank :stream :N
  localmake "valid monster.stage02.bi.canonical :got
  qr.require :valid (list :tag [canonical])
  qr.require (equalp :got :expect) (list :tag [python_integer_oracle])
  if :valid [
    qr.require (bi.le (bi.small 1) :got) (list :tag [lower_bound])
    qr.require (bi.le :got :N) (list :tag [upper_bound])
  ]
  qr.require (equalp :got (monster.stage02.choose.rank :stream :N)) (list :tag [repeatable])
end
to qr.invalid :stream :N :tag
  make "QR.CASES (:QR.CASES + 1)
  print sentence [QR_CASE_START] :tag
  localmake "got monster.stage02.choose.rank :stream :N
  qr.require (equalp :got []) (list :tag [invalid_rejected])
  qr.require (equalp :got (monster.stage02.choose.rank :stream :N)) (list :tag [invalid_repeatable])
end
'''


def generate(path: Path):
    selftests = host_selftest()
    good = list(valid_cases())
    bad = invalid_cases()
    assert selftests == 4548, selftests
    assert len(good) == 26, len(good)
    assert len(bad) == 13, len(bad)
    lines = [HEADER]
    for index, (tag, first, step, count, expected) in enumerate(good, 1):
        stream = '(list ' + bi(first) + ' ' + str(step) + ')'
        lines.append('(qr.valid\n ' + stream + '\n ' + bi(count) + '\n ' + bi(expected) + '\n [v' + str(index).zfill(3) + '_' + tag + ']\n)\n')
    for index, (stream, count, base) in enumerate(bad, 1):
        lines.append('(qr.invalid\n ' + stream + '\n ' + count + '\n [i' + str(index).zfill(3) + ']\n)\n')
    lines.append('''
if :QR.FAILED [print [QR_NATIVE_FAIL] stop]
if :QR.CASES <> 39 [print [QR_NATIVE_COUNT_FAIL] stop]
if :QR.CHECKS <> 156 [print [QR_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [QR_NATIVE_CASES] :QR.CASES
print sentence [QR_NATIVE_CHECKS] :QR.CHECKS
print [QR_NATIVE_PASS]
''')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(lines), encoding='utf-8')
    print(f'QR_HOST_SELFTEST_CASES {selftests}')
    print(f'QR_HOST_VALID_CASES {len(good)}')
    print(f'QR_HOST_INVALID_CASES {len(bad)}')
    print(f'QR_NATIVE_EXPECTED 39')
    print(f'QR_NATIVE_CHECKS_EXPECTED 156')
    print('QR_HOST_PASS')
    print('QR_NATIVE_NOT_RUN')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    generate(args.output)
