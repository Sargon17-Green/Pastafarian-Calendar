#!/usr/bin/env python3
"""Independent factorial-number-system oracle for Stage2 UNRANK.NAMES."""
import argparse
import itertools
import math
from pathlib import Path


def unrank_names(master_count: int, k: int, rank1: int):
    total = math.perm(master_count, k) if 0 <= k <= master_count else 0
    if not (0 <= master_count <= 47 and 0 <= k <= master_count and 1 <= rank1 <= total):
        return None
    remaining = list(range(1, master_count + 1))
    rank0 = rank1 - 1
    result = []
    for left in range(k, 0, -1):
        block = math.perm(len(remaining) - 1, left - 1)
        quotient, rank0 = divmod(rank0, block)
        result.append(remaining.pop(quotient))
    return result


def rank_names(permutation, master_count: int):
    remaining = list(range(1, master_count + 1))
    rank0 = 0
    length = len(permutation)
    for index, chosen in enumerate(permutation):
        offset = remaining.index(chosen)
        block = math.perm(len(remaining) - 1, length - index - 1)
        rank0 += offset * block
        remaining.pop(offset)
    return rank0 + 1


def small_exhaustive_cases():
    cases = []
    for n in range(1, 6):
        for k in range(0, n + 1):
            for rank1, permutation in enumerate(itertools.permutations(range(1, n + 1), k), 1):
                observed = unrank_names(n, k, rank1)
                assert observed == list(permutation), (n, k, rank1, observed, permutation)
                assert rank_names(observed, n) == rank1
                cases.append((f"small_n{n}_k{k}_r{rank1}", n, k, rank1, observed))
    return cases


def large_boundary_cases():
    cases = []
    pairs = [(17, 6), (17, 17), (47, 8), (47, 17), (47, 47)]
    for n, k in pairs:
        total = math.perm(n, k)
        ranks = {1, total // 2 + 1, total}
        if (n, k) == (47, 8):
            block = math.perm(n - 1, k - 1)
            for q in range(n):
                ranks.add(q * block + 1)
                ranks.add((q + 1) * block)
        for rank1 in sorted(ranks):
            result = unrank_names(n, k, rank1)
            assert result is not None
            assert len(result) == k and len(set(result)) == k
            assert all(1 <= x <= n for x in result)
            assert rank_names(result, n) == rank1
            cases.append((f"large_n{n}_k{k}_r{rank1}", n, k, rank1, result))
    return cases


def invalid_cases():
    return [
        ("negative_n", -1, 0, 1),
        ("n_over_47", 48, 1, 1),
        ("negative_k", 3, -1, 1),
        ("k_over_n", 3, 4, 1),
        ("rank_zero", 3, 2, 0),
        ("rank_over_total", 3, 2, math.perm(3, 2) + 1),
        ("fractional_n", 3.5, 1, 1),
        ("fractional_k", 3, 1.5, 1),
        ("noncanonical_rank", 3, 2, "[1 [1 0]]"),
        ("non_bi_rank", 3, 2, '"bad'),
    ]


def bi(value: int) -> str:
    if value == 0:
        return "(bi.zero)"
    sign = 1 if value > 0 else -1
    value = abs(value)
    digits = []
    while value:
        value, digit = divmod(value, 10000)
        digits.append(str(digit))
    return "(bi.make " + str(sign) + " [" + " ".join(digits) + "])"


def logo_list(items):
    if not items:
        return "[]"
    return "(list " + " ".join(str(x) for x in items) + ")"


HEADER = '''load "src/exact_integer.logo
load "src/stage02_context.logo
load "qa/logo_unrank_names_candidate.logo
make "UNRANK.CASES 0
make "UNRANK.CHECKS 0
make "UNRANK.FAILED "false
print [UNRANK_NATIVE_BOOT]
to unrank.require :ok :tag
  make "UNRANK.CHECKS (:UNRANK.CHECKS + 1)
  if not :ok [
    make "UNRANK.FAILED "true
    print sentence [UNRANK_FAIL] :tag
  ]
end
to unrank.validp :items :masterCount
  if not listp :items [output "false]
  if emptyp :items [output "true]
  localmake "x first :items
  if not numberp :x [output "false]
  if not equalp :x (int :x) [output "false]
  if or (:x < 1) (:x > :masterCount) [output "false]
  if memberp :x butfirst :items [output "false]
  output unrank.validp butfirst :items :masterCount
end
to unrank.valid :masterCount :k :rank1 :expect :total :tag
  make "UNRANK.CASES (:UNRANK.CASES + 1)
  print sentence [UNRANK_CASE_START] :tag
  localmake "got monster.stage02.unrank.names :masterCount :k :rank1
  unrank.require ((count :got) = :k) (list :tag [length])
  unrank.require (unrank.validp :got :masterCount) (list :tag [distinct_in_range])
  unrank.require (equalp :got :expect) (list :tag [python_factorial_oracle])
  unrank.require (equalp (monster.stage02.falling :masterCount :k) :total) (list :tag [falling_factorial])
  unrank.require (equalp :got (monster.stage02.unrank.names :masterCount :k :rank1)) (list :tag [repeatable])
end
to unrank.invalid :masterCount :k :rank1 :tag
  make "UNRANK.CASES (:UNRANK.CASES + 1)
  print sentence [UNRANK_CASE_START] :tag
  localmake "got monster.stage02.unrank.names :masterCount :k :rank1
  unrank.require (equalp :got []) (list :tag [invalid_rejected])
  unrank.require (equalp :got (monster.stage02.unrank.names :masterCount :k :rank1)) (list :tag [invalid_repeatable])
end
'''


def generate(path: Path):
    small = small_exhaustive_cases()
    large = large_boundary_cases()
    bad = invalid_cases()
    good = small + large
    assert len(small) == 414, len(small)
    assert len(large) == 107, len(large)
    assert len(good) == 521, len(good)
    assert len(bad) == 10, len(bad)
    lines = [HEADER]
    for index, (tag, n, k, rank1, expected) in enumerate(good, 1):
        total = math.perm(n, k)
        lines.append('(unrank.valid\n ' + str(n) + '\n ' + str(k) + '\n ' + bi(rank1) + '\n ' + logo_list(expected) + '\n ' + bi(total) + '\n [v' + str(index).zfill(4) + '_' + tag + ']\n)\n')
    for index, (tag, n, k, rank1) in enumerate(bad, 1):
        rank_expr = rank1 if isinstance(rank1, str) else bi(rank1)
        lines.append('(unrank.invalid\n ' + str(n) + '\n ' + str(k) + '\n ' + rank_expr + '\n [i' + str(index).zfill(3) + '_' + tag + ']\n)\n')
    lines.append('''
if :UNRANK.FAILED [print [UNRANK_NATIVE_FAIL] stop]
if :UNRANK.CASES <> 531 [print [UNRANK_NATIVE_COUNT_FAIL] stop]
if :UNRANK.CHECKS <> 2625 [print [UNRANK_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [UNRANK_NATIVE_CASES] :UNRANK.CASES
print sentence [UNRANK_NATIVE_CHECKS] :UNRANK.CHECKS
print [UNRANK_NATIVE_PASS]
''')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(lines), encoding='utf-8')
    print(f'UNRANK_HOST_SMALL_CASES {len(small)}')
    print(f'UNRANK_HOST_LARGE_CASES {len(large)}')
    print(f'UNRANK_HOST_VALID_CASES {len(good)}')
    print(f'UNRANK_HOST_INVALID_CASES {len(bad)}')
    print('UNRANK_NATIVE_EXPECTED 531')
    print('UNRANK_NATIVE_CHECKS_EXPECTED 2625')
    print('UNRANK_HOST_PASS')
    print('UNRANK_NATIVE_NOT_RUN')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    generate(args.output)
