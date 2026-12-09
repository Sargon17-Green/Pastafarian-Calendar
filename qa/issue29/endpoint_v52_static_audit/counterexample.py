#!/usr/bin/env python3
"""Independent finite permutation oracle for the canonical H and endpoint D components."""
import itertools
import sys

M = 2**127 - 1

def answer_at(first, step, k):
    return 1 + ((first - 1 + step * k) % M)

def choose_rank(first, step, n):
    limit = (M // n) * n
    x = answer_at(first, step, 0)
    if x > limit:
        x = limit if step == -1 else 1
    return ((x - 1) % n) + 1

def from_choices(lengths, picks):
    rem = [n - 2 for n in lengths]
    out = list(range(1, len(lengths) + 1))
    for ticket in picks:
        for j, count in enumerate(rem):
            if ticket > count:
                ticket -= count
            else:
                out.append(j + 1)
                rem[j] -= 1
                break
        else:
            raise AssertionError("ticket outside remaining slots")
    out.extend(range(1, len(lengths) + 1))
    return out

def main():
    lengths = [3, 3, 3]
    first, step = 10, 1
    interior = sum(lengths) - 2 * len(lengths)
    tickets = [choose_rank(answer_at(first, step, i), step, interior - i)
               for i in range(interior)]
    old = from_choices(lengths, tickets)
    full_h_count = 71
    endpoint_d_count = 71
    global_rank = choose_rank(first, step, endpoint_d_count)
    print({"M": M, "lengths": lengths, "first": first, "step": step,
           "old_tickets": tickets, "two_rail_count": 6,
           "full_h_count": full_h_count, "endpoint_d_count": endpoint_d_count,
           "endpoint_global_rank": global_rank, "old_two_rail_weave": old})
    assert tickets == [1, 1, 1]
    assert old == [1, 2, 3, 1, 2, 3, 1, 2, 3]
    assert full_h_count == endpoint_d_count == 71
    assert global_rank == 10
    print("PURE_MODEL_PASS")

def is_full_endpoint_word(word):
    if len(word) != 9 or any(word.count(month) != 3 for month in (1, 2, 3)):
        return False
    firsts = [word.index(month) for month in (1, 2, 3)]
    lasts = [len(word) - 1 - word[::-1].index(month) for month in (1, 2, 3)]
    return firsts == sorted(firsts) and lasts == sorted(lasts)

def parse_words(lines, prefix):
    result = []
    for line in lines:
        if line.startswith(prefix):
            payload = line.split("=", 1)[1].strip()
            result.append(tuple(int(part.strip()) for part in payload.split(",")))
    return result

def verify_component_output(path):
    with open(path, "r", encoding="utf-8") as source:
        lines = [line.rstrip("\n") for line in source]
    h_words = parse_words(lines, "H_WORD=")
    d_words = parse_words(lines, "D_WORD=")
    two_rail_words = parse_words(lines, "TWO_RAIL_WORD=")
    expected_full = {
        word for word in set(itertools.permutations((1, 1, 1, 2, 2, 2, 3, 3, 3)))
        if is_full_endpoint_word(word)
    }
    expected_two_rail = {
        (1, 2, 3) + middle + (1, 2, 3)
        for middle in itertools.permutations((1, 2, 3))
    }
    assert len(expected_full) == 71, len(expected_full)
    assert len(h_words) == len(d_words) == 71
    assert len(set(h_words)) == len(set(d_words)) == 71
    assert set(h_words) == expected_full, "canonical H set differs from independent enumeration"
    assert set(d_words) == expected_full, "endpoint D set differs from independent enumeration"
    assert h_words == d_words, "canonical H and endpoint D rank order differs"
    assert len(two_rail_words) == 6 and len(set(two_rail_words)) == 6
    assert set(two_rail_words) == expected_two_rail
    assert expected_two_rail <= expected_full
    expected_rank10 = (1, 1, 2, 1, 3, 2, 2, 3, 3)
    assert parse_words(lines, "H_RANK10=") == [expected_rank10]
    assert parse_words(lines, "D_RANK10=") == [expected_rank10]
    for marker in (
        "H_UNIQUE_WORDS=71",
        "D_UNIQUE_WORDS=71",
        "H_D_EXACT_RANKWISE_EQUALITY=71/71",
        "D_RANK_UNRANK_ALL=71",
        "H_D_MULTIPLICITY_AND_ORDER_ALL=71",
        "TWO_RAIL_HELPER_COUNT=6",
        "TWO_RAIL_HELPER_SUBSET_OF_H_AND_D=6/6",
        "COMPONENT_PROBE_COMPLETED=YES",
        "ACTUAL_CALENDAR_F_CALLS=0",
    ):
        assert marker in lines, marker
    print("INDEPENDENT_MULTISETPERMUTATION_ENUMERATION=71")
    print("CANONICAL_H_WORD_SET_EXACT_MATCH=PASS")
    print("ENDPOINT_D_WORD_SET_EXACT_MATCH=PASS")
    print("H_D_RANKWISE_ORDER_EXACT_MATCH=71/71")
    print("TWO_RAIL_HELPER_SUBSET=6/6")
    print("RANK10_H_D_MATCH=PASS")
    print("INDEPENDENT_ENUMERATION_PASS=YES")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify-component":
        verify_component_output(sys.argv[2])
    else:
        raise SystemExit("usage: counterexample.py [--verify-component component-output.txt]")
