#!/usr/bin/env python3
"""Independent finite permutation oracle for the isolated Ada component probe."""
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
    original_family_count = 6
    endpoint_family_count = 71
    global_rank = choose_rank(first, step, endpoint_family_count)
    print({"M": M, "lengths": lengths, "first": first, "step": step,
           "old_tickets": tickets, "original_family_count": original_family_count,
           "endpoint_family_count": endpoint_family_count,
           "endpoint_global_rank": global_rank, "old_weave": old})
    assert tickets == [1, 1, 1]
    assert old == [1, 2, 3, 1, 2, 3, 1, 2, 3]
    assert original_family_count == 6 and endpoint_family_count == 71
    assert global_rank == 10
    print("PURE_MODEL_PASS")

def is_endpoint_word(word):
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
    actual_endpoint = parse_words(lines, "ENDPOINT_WORD=")
    actual_canonical = parse_words(lines, "CANONICAL_WORD=")
    expected_endpoint = {
        word for word in set(itertools.permutations((1, 1, 1, 2, 2, 2, 3, 3, 3)))
        if is_endpoint_word(word)
    }
    expected_canonical = {
        (1, 2, 3) + middle + (1, 2, 3)
        for middle in itertools.permutations((1, 2, 3))
    }
    assert len(expected_endpoint) == 71, len(expected_endpoint)
    assert len(actual_endpoint) == 71, len(actual_endpoint)
    assert len(set(actual_endpoint)) == 71, "Ada output contains duplicate endpoint words"
    assert set(actual_endpoint) == expected_endpoint, (
        f"endpoint set mismatch: missing={len(expected_endpoint-set(actual_endpoint))}, "
        f"extra={len(set(actual_endpoint)-expected_endpoint)}"
    )
    assert len(actual_canonical) == 6, len(actual_canonical)
    assert len(set(actual_canonical)) == 6, "canonical output contains duplicates"
    assert set(actual_canonical) == expected_canonical, "canonical set differs from fixed two-rail family"
    assert expected_canonical <= expected_endpoint, "canonical family is not a subset of endpoint family"
    rank10 = parse_words(lines, "ENDPOINT_UNRANK_RANK10=")
    assert rank10 == [(1, 1, 2, 1, 3, 2, 2, 3, 3)], rank10
    assert "ENDPOINT_UNIQUE_WORDS=71" in lines
    assert "ENDPOINT_RANK_UNRANK_ALL=71" in lines
    assert "ENDPOINT_MULTIPLICITY_AND_ORDER_ALL=71" in lines
    assert "CANONICAL_WORDS_ACCEPTED_BY_ENDPOINT=6" in lines
    assert "COMPONENT_PROBE_COMPLETED=YES" in lines
    assert "ACTUAL_CALENDAR_F_CALLS=0" in lines
    print("INDEPENDENT_MULTISETPERMUTATION_ENUMERATION=71")
    print("ENDPOINT_WORD_SET_EXACT_MATCH=PASS")
    print("CANONICAL_WORD_SET_EXACT_MATCH=PASS")
    print("CANONICAL_SUBSET_OF_ENDPOINT=6/6")
    print("RANK10_WITNESS_MATCH=PASS")
    print("INDEPENDENT_ENUMERATION_PASS=YES")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify-component":
        verify_component_output(sys.argv[2])
    else:
        raise SystemExit("usage: counterexample.py [--verify-component component-output.txt]")
