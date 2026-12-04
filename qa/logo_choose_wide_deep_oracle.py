#!/usr/bin/env python3
"""Independent exact-integer boundary oracle for the QA-only CHOOSE.WIDE candidate.

This file imports no repository code and reads no normative Logo reference.
It constructs the digit stream by explicit cyclic stepping and Horner assembly.
A separate finite literal walker validates the closed-form suffix shortcut.
"""
import argparse
from pathlib import Path

M = (1 << 127) - 1
WIDTHS = (5, 6, 31, 32, 33, 64, 65)
TRANSITION_POWERS = (31, 32, 64)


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
    """Independent digit stream construction, assembled high-to-low."""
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
    """Second construction using the closed-form cyclic index."""
    wide = 1
    place = 1
    for index in range(width):
        digit = 1 + ((first - 1 + step * index) % base)
        wide += (digit - 1) * place
        place *= base
    return wide


def literal_choice(first: int, step: int, count: int, base: int):
    """Finite oracle: walk the rejected suffix one candidate at a time."""
    width, space = minimum_width(count, base)
    initial = enumerated_initial(first, step, width, base)
    limit = space - (space % count)
    candidate = initial
    walked = 0
    while candidate > limit:
        candidate = advance(candidate, step, space)
        walked += 1
        if walked > space:
            raise AssertionError("one complete candidate cycle had no accepted value")
    return 1 + ((candidate - 1) % count), walked


def mathematical_choice(first: int, step: int, count: int, base: int):
    """Exact-integer target with a constant-time rejection-suffix decision."""
    width, space = minimum_width(count, base)
    initial = enumerated_initial(first, step, width, base)
    limit = space - (space % count)
    if initial <= limit:
        return 1 + ((initial - 1) % count), width, initial, limit, 0
    if step == 1:
        return 1, width, initial, limit, space - initial + 1
    return count, width, initial, limit, initial - limit


def host_selftest() -> int:
    cases = 0
    for base in range(2, 7):
        for width in range(1, 4):
            low = 1 if width == 1 else base ** (width - 1) + 1
            high = base ** width
            for count in range(low, high + 1):
                observed_width, _ = minimum_width(count, base)
                assert observed_width == width
                for first in range(1, base + 1):
                    for step in (-1, 1):
                        enumerated = enumerated_initial(first, step, width, base)
                        formula = formula_initial(first, step, width, base)
                        assert enumerated == formula, (base, width, count, first, step)
                        got, _ = literal_choice(first, step, count, base)
                        want, _, _, _, _ = mathematical_choice(first, step, count, base)
                        assert got == want, (base, width, count, first, step, got, want)
                        cases += 1
    return cases


def large_cases():
    cases = []
    for width in WIDTHS:
        space = M ** width
        half = (space + 1) // 2
        plus_first = M - width + 1
        minus_first = 1
        plus_wide = enumerated_initial(plus_first, 1, width, M)
        minus_wide = enumerated_initial(minus_first, -1, width, M)
        cases.extend([
            (f"k{width}_plus_long_reject", plus_first, 1, half, width, "long"),
            (f"k{width}_minus_long_reject", minus_first, -1, half, width, "long"),
            (f"k{width}_plus_exact_limit", plus_first, 1, plus_wide, width, "limit"),
            (f"k{width}_minus_exact_limit", minus_first, -1, minus_wide, width, "limit"),
        ])

    for power in TRANSITION_POWERS:
        boundary = M ** power
        cases.extend([
            (f"transition{power}_below", M - power + 1, 1, boundary - 1, power, "transition"),
            (f"transition{power}_exact", 1, -1, boundary, power, "transition"),
            (f"transition{power}_above", M - power, 1, boundary + 1, power + 1, "transition"),
        ])
    return cases


def repr_bi(value: int) -> str:
    if value == 0:
        return "(bi.zero)"
    sign = 1 if value > 0 else -1
    value = abs(value)
    digits = []
    while value:
        value, digit = divmod(value, 10000)
        digits.append(str(digit))
    return "(bi.make " + str(sign) + " [\n " + " ".join(digits) + "\n])"


HEADER = '''load "src/exact_integer.logo
load "src/stage02_context.logo
load "src/stage02_answer_at.logo
load "qa/logo_choose_wide_candidate.logo
make "CW.DEEP.CASES 0
make "CW.DEEP.CHECKS 0
make "CW.DEEP.FAILED "false
print [CW_DEEP_NATIVE_BOOT]
to cw.deep.require :ok :tag
  make "CW.DEEP.CHECKS (:CW.DEEP.CHECKS + 1)
  if not :ok [
    make "CW.DEEP.FAILED "true
    print sentence [CW_DEEP_FAIL] :tag
  ]
end
to cw.deep.valid :stream :N :expect :tag
  make "CW.DEEP.CASES (:CW.DEEP.CASES + 1)
  print sentence [CW_DEEP_CASE_START] :tag
  localmake "got monster.stage02.choose.wide :stream :N
  localmake "valid monster.stage02.bi.canonical :got
  cw.deep.require :valid (list :tag [canonical])
  cw.deep.require (equalp :got :expect) (list :tag [python_integer_oracle])
  if :valid [
    cw.deep.require (bi.le (bi.small 1) :got) (list :tag [lower_bound])
    cw.deep.require (bi.le :got :N) (list :tag [upper_bound])
  ]
  cw.deep.require (equalp :got (monster.stage02.choose.wide :stream :N)) (list :tag [repeatable])
end
'''


def generate(path: Path):
    selftests = host_selftest()
    vectors = large_cases()
    assert selftests == 4548, selftests
    assert len(vectors) == 37, len(vectors)
    long_rejections = 0
    transitions = 0
    max_skip_bits = 0
    lines = [HEADER]
    for number, (tag, first, step, count, expected_width, kind) in enumerate(vectors, 1):
        got, width, initial, limit, skipped = mathematical_choice(first, step, count, M)
        assert width == expected_width, (tag, width, expected_width)
        assert enumerated_initial(first, step, width, M) == formula_initial(first, step, width, M)
        assert 1 <= got <= count, (tag, got, count)
        if kind == "long":
            assert initial > limit, (tag, initial, limit)
            assert skipped.bit_length() > 100, (tag, skipped.bit_length())
            long_rejections += 1
            max_skip_bits = max(max_skip_bits, skipped.bit_length())
        if kind == "limit":
            assert initial == count and initial == limit, (tag, initial, count, limit)
            assert skipped == 0
        if kind == "transition":
            transitions += 1
        stream = "(list " + repr_bi(first) + " " + str(step) + ")"
        lines.append(
            "(cw.deep.valid\n "
            + stream
            + "\n "
            + repr_bi(count)
            + "\n "
            + repr_bi(got)
            + "\n [v"
            + str(number).zfill(3)
            + "_"
            + tag
            + "]\n)\n"
        )
    lines.append('''
if :CW.DEEP.FAILED [print [CW_DEEP_NATIVE_FAIL] stop]
if :CW.DEEP.CASES <> 37 [print [CW_DEEP_NATIVE_COUNT_FAIL] stop]
if :CW.DEEP.CHECKS <> 185 [print [CW_DEEP_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [CW_DEEP_NATIVE_CASES] :CW.DEEP.CASES
print sentence [CW_DEEP_NATIVE_CHECKS] :CW.DEEP.CHECKS
print [CW_DEEP_NATIVE_PASS]
''')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(lines), encoding="utf-8")
    print(f"CW_DEEP_HOST_SELFTEST_CASES {selftests}")
    print(f"CW_DEEP_HOST_CASES {len(vectors)}")
    print(f"CW_DEEP_LONG_REJECTION_CASES {long_rejections}")
    print(f"CW_DEEP_TRANSITION_CASES {transitions}")
    print(f"CW_DEEP_MAX_SKIP_BITS {max_skip_bits}")
    print("CW_DEEP_HOST_PASS")
    print("CW_DEEP_NATIVE_EXPECTED 37")
    print("CW_DEEP_NATIVE_NOT_RUN")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate(args.output)
