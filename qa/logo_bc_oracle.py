#!/usr/bin/env python3
"""Independent Python-DP oracle and fixture generator for bounded compositions."""
import argparse
import itertools
import math
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=None)
def count_dp(total: int, slots: int, lo: int, hi: int) -> int:
    if slots == 0:
        return int(total == 0)
    if total < slots * lo or total > slots * hi:
        return 0
    return sum(count_dp(total - x, slots - 1, lo, hi) for x in range(lo, hi + 1))


def count_inclusion_exclusion(total: int, slots: int, lo: int, hi: int) -> int:
    if slots == 0:
        return int(total == 0)
    base = total - slots * lo
    width = hi - lo
    if base < 0 or base > slots * width:
        return 0
    limit = min(slots, base // (width + 1))
    return sum(((-1) ** j) * math.comb(slots, j) * math.comb(base - j * (width + 1) + slots - 1, slots - 1) for j in range(limit + 1))


def count_bruteforce(total: int, slots: int, lo: int, hi: int) -> int:
    if slots == 0:
        return int(total == 0)
    return sum(1 for values in itertools.product(range(lo, hi + 1), repeat=slots) if sum(values) == total)


def unrank_dp(total: int, slots: int, lo: int, hi: int, rank1: int):
    total_count = count_dp(total, slots, lo, hi)
    if not 1 <= rank1 <= total_count:
        return None
    result = []
    rem = total
    rank = rank1
    left = slots
    while left:
        start = max(lo, rem - (left - 1) * hi)
        finish = min(hi, rem - (left - 1) * lo)
        for x in range(start, finish + 1):
            block = count_dp(rem - x, left - 1, lo, hi)
            if rank <= block:
                result.append(x)
                rem -= x
                left -= 1
                break
            rank -= block
        else:
            raise AssertionError((total, slots, lo, hi, rank1, rem, left))
    assert rem == 0 and len(result) == slots
    return result


def rank_composition(values, total: int, slots: int, lo: int, hi: int) -> int:
    assert len(values) == slots and sum(values) == total
    assert all(lo <= x <= hi for x in values)
    rank0 = 0
    rem = total
    left = slots
    for chosen in values:
        start = max(lo, rem - (left - 1) * hi)
        for x in range(start, chosen):
            rank0 += count_dp(rem - x, left - 1, lo, hi)
        rem -= chosen
        left -= 1
    return rank0 + 1


def domain_cases():
    domains = []
    for slots in range(0, 5):
        for lo in range(0, 3):
            for hi in range(lo, 5):
                for total in range(0, slots * hi + 1):
                    n = count_dp(total, slots, lo, hi)
                    assert n == count_inclusion_exclusion(total, slots, lo, hi)
                    assert n == count_bruteforce(total, slots, lo, hi)
                    if n == 0:
                        continue
                    ranks = sorted(set((1, (n + 1) // 2, n)))
                    domains.append((f"small_t{total}_s{slots}_l{lo}_h{hi}", total, slots, lo, hi, ranks))

    large = [
        ("calendar_365_47_4_123", 365, 47, 4, 123),
        ("calendar_366_47_4_123", 366, 47, 4, 123),
        ("calendar_365_47_7_8", 365, 47, 7, 8),
        ("calendar_366_47_7_8", 366, 47, 7, 8),
        ("calendar_365_3_4_123", 365, 3, 4, 123),
        ("calendar_365_12_4_123", 365, 12, 4, 123),
        ("calendar_365_46_4_123", 365, 46, 4, 123),
    ]
    for tag, total, slots, lo, hi in large:
        n = count_dp(total, slots, lo, hi)
        assert n == count_inclusion_exclusion(total, slots, lo, hi)
        ranks = {1, (n + 1) // 2, n}
        if tag == "calendar_365_47_4_123":
            start = max(lo, total - (slots - 1) * hi)
            finish = min(hi, total - (slots - 1) * lo)
            cumulative = 0
            selected = {start, start + 1, (start + finish) // 2, finish - 1, finish}
            for x in range(start, finish + 1):
                block = count_dp(total - x, slots - 1, lo, hi)
                if x in selected and block:
                    ranks.add(cumulative + 1)
                    ranks.add(cumulative + block)
                cumulative += block
            assert cumulative == n
        if tag == "calendar_365_47_7_8":
            cumulative = 0
            for x in (lo, hi):
                block = count_dp(total - x, slots - 1, lo, hi)
                if block:
                    ranks.add(cumulative + 1)
                    ranks.add(cumulative + block)
                cumulative += block
            assert cumulative == n
        domains.append((tag, total, slots, lo, hi, sorted(ranks)))
    return domains


def invalid_cases():
    return [
        ("negative_total", -1, 1, 0, 1, 1),
        ("total_over_cap", 5001, 1, 0, 123, 1),
        ("negative_slots", 1, -1, 0, 1, 1),
        ("slots_over_cap", 1, 48, 0, 1, 1),
        ("negative_lo", 1, 1, -1, 1, 1),
        ("hi_below_lo", 1, 1, 2, 1, 1),
        ("hi_over_cap", 1, 1, 0, 124, 1),
        ("fractional_slots", 1, 1.5, 0, 1, 1),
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


def logo_list(values):
    if not values:
        return "[]"
    return "(list " + " ".join(str(x) for x in values) + ")"


def nested_logo_list(values):
    if not values:
        return "[]"
    return "(list " + " ".join(logo_list(v) for v in values) + ")"


HEADER = '''load "src/exact_integer.logo
load "src/stage02_context.logo
load "qa/logo_bc_candidate.logo
make "BC.CASES 0
make "BC.CHECKS 0
make "BC.FAILED "false
print [BC_NATIVE_BOOT]
to bc.require :ok :tag
  make "BC.CHECKS (:BC.CHECKS + 1)
  if not :ok [
    make "BC.FAILED "true
    print sentence [BC_FAIL] :tag
  ]
end
to bc.vector.valid.work :items :total :lo :hi :sum
  if emptyp :items [output equalp :sum :total]
  localmake "x first :items
  if or (:x < :lo) (:x > :hi) [output "false]
  output bc.vector.valid.work butfirst :items :total :lo :hi (:sum + :x)
end
to bc.vector.valid :items :total :slots :lo :hi
  if not equalp (count :items) :slots [output "false]
  output bc.vector.valid.work :items :total :lo :hi 0
end
to bc.outputs.valid :outputs :total :slots :lo :hi
  if emptyp :outputs [output "true]
  if not (bc.vector.valid first :outputs :total :slots :lo :hi) [output "false]
  output bc.outputs.valid butfirst :outputs :total :slots :lo :hi
end
to bc.domain :total :slots :lo :hi :expectedCount :ranks :expectedOutputs :tag
  make "BC.CASES (:BC.CASES + 1)
  print sentence [BC_CASE_START] :tag
  localmake "actual monster.stage02.bc.session :total :slots :lo :hi :ranks
  localmake "actualCount first :actual
  localmake "actualOutputs butfirst :actual
  bc.require (monster.stage02.bi.canonical :actualCount) (list :tag [count_canonical])
  bc.require (equalp :actualCount :expectedCount) (list :tag [count_python_dp])
  bc.require (equalp :actualOutputs :expectedOutputs) (list :tag [lexicographic_unrank])
  bc.require (bc.outputs.valid :actualOutputs :total :slots :lo :hi) (list :tag [sum_bounds_length])
  bc.require (equalp (monster.stage02.bc.count :total :slots :lo :hi) :expectedCount) (list :tag [public_count])
  if not emptyp :ranks [
    bc.require (equalp (monster.stage02.bc.unrank :total :slots :lo :hi first :ranks) first :expectedOutputs) (list :tag [public_unrank])
  ]
  if emptyp :ranks [
    bc.require (equalp (monster.stage02.bc.unrank :total :slots :lo :hi (bi.small 1)) []) (list :tag [empty_domain_unrank])
  ]
  bc.require (equalp :actual (monster.stage02.bc.session :total :slots :lo :hi :ranks)) (list :tag [repeatable])
end
to bc.invalid :total :slots :lo :hi :rank1 :tag
  make "BC.CASES (:BC.CASES + 1)
  print sentence [BC_CASE_START] :tag
  bc.require (equalp (monster.stage02.bc.count :total :slots :lo :hi) bi.zero) (list :tag [invalid_count_zero])
  bc.require (equalp (monster.stage02.bc.unrank :total :slots :lo :hi :rank1) []) (list :tag [invalid_unrank_empty])
end
to bc.invalid.rank :total :slots :lo :hi :rank1 :expectedCount :tag
  make "BC.CASES (:BC.CASES + 1)
  print sentence [BC_CASE_START] :tag
  bc.require (equalp (monster.stage02.bc.count :total :slots :lo :hi) :expectedCount) (list :tag [valid_count])
  bc.require (equalp (monster.stage02.bc.unrank :total :slots :lo :hi :rank1) []) (list :tag [rank_out_of_range])
end
'''


def generate(path: Path):
    domains = domain_cases()
    bad = invalid_cases()
    total_ranks = 0
    lines = [HEADER]
    for index, (tag, total, slots, lo, hi, ranks) in enumerate(domains, 1):
        count = count_dp(total, slots, lo, hi)
        outputs = [unrank_dp(total, slots, lo, hi, rank) for rank in ranks]
        assert all(v is not None for v in outputs)
        total_ranks += len(ranks)
        lines.append('(bc.domain\n ' + str(total) + '\n ' + str(slots) + '\n ' + str(lo) + '\n ' + str(hi) + '\n ' + bi(count) + '\n ' + logo_list([bi(r) for r in ranks]) + '\n ' + nested_logo_list(outputs) + '\n [d' + str(index).zfill(3) + '_' + tag + ']\n)\n')
    for index, (tag, total, slots, lo, hi, rank) in enumerate(bad, 1):
        lines.append('(bc.invalid\n ' + str(total) + '\n ' + str(slots) + '\n ' + str(lo) + '\n ' + str(hi) + '\n ' + bi(rank) + '\n [i' + str(index).zfill(2) + '_' + tag + ']\n)\n')
    zero_domains = [(1, 2, 4, 123), (365, 47, 100, 101), (1, 0, 0, 123)]
    for index, (total, slots, lo, hi) in enumerate(zero_domains, 1):
        count = count_dp(total, slots, lo, hi)
        assert count == 0
        lines.append('(bc.domain\n ' + str(total) + '\n ' + str(slots) + '\n ' + str(lo) + '\n ' + str(hi) + '\n ' + bi(0) + '\n []\n []\n [z' + str(index) + ']\n)\n')
    rank_count = count_dp(5, 2, 1, 4)
    lines.append('(bc.invalid.rank\n 5\n 2\n 1\n 4\n ' + bi(rank_count + 1) + '\n ' + bi(rank_count) + '\n [rank_over_total]\n)\n')
    total_cases = len(domains) + len(bad) + len(zero_domains) + 1
    total_checks = 7 * len(domains) + 7 * len(zero_domains) + 2 * len(bad) + 2
    lines.append(f'''
if :BC.FAILED [print [BC_NATIVE_FAIL] stop]
if :BC.CASES <> {total_cases} [print [BC_NATIVE_COUNT_FAIL] stop]
if :BC.CHECKS <> {total_checks} [print [BC_NATIVE_CHECK_COUNT_FAIL] stop]
print sentence [BC_NATIVE_CASES] :BC.CASES
print sentence [BC_NATIVE_CHECKS] :BC.CHECKS
print [BC_NATIVE_PASS]
''')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(lines), encoding='utf-8')
    print(f'BC_HOST_SMALL_DOMAINS {250}')
    print(f'BC_HOST_LARGE_DOMAINS {7}')
    print(f'BC_HOST_DOMAINS {len(domains)}')
    print(f'BC_HOST_RANKS {total_ranks}')
    print(f'BC_HOST_INVALID {len(bad)}')
    print(f'BC_NATIVE_EXPECTED {total_cases}')
    print(f'BC_NATIVE_CHECKS_EXPECTED {total_checks}')
    print('BC_HOST_ORACLE_CROSSCHECKS inclusion_exclusion_and_bruteforce PASS')
    print('BC_HOST_PASS')
    print('BC_NATIVE_NOT_RUN')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    generate(args.output)
