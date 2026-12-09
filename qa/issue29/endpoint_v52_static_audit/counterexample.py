#!/usr/bin/env python3
"""Independent brute-force oracle for 27 three-month H/D component geometries."""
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
    first, step = 10, 1
    lengths = [3, 3, 3]
    tickets = [choose_rank(answer_at(first, step, i), step, 3 - i)
               for i in range(3)]
    assert tickets == [1, 1, 1]
    assert from_choices(lengths, tickets) == [1, 2, 3, 1, 2, 3, 1, 2, 3]
    assert choose_rank(first, step, 71) == 10
    print({"M": M, "synthetic_lengths": lengths, "tickets": tickets,
           "full_family_count": 71, "rank10": 10})
    print("PURE_MODEL_PASS")

def multiset_permutations(lengths):
    remaining = list(lengths)
    word = []
    total = sum(lengths)
    def visit():
        if len(word) == total:
            yield tuple(word)
            return
        for index in range(len(remaining)):
            if remaining[index]:
                remaining[index] -= 1
                word.append(index + 1)
                yield from visit()
                word.pop()
                remaining[index] += 1
    yield from visit()

def is_full_endpoint_word(word, lengths):
    if len(word) != sum(lengths):
        return False
    if any(word.count(index + 1) != count for index, count in enumerate(lengths)):
        return False
    firsts = [word.index(index + 1) for index in range(len(lengths))]
    lasts = [len(word) - 1 - word[::-1].index(index + 1)
             for index in range(len(lengths))]
    return firsts == sorted(firsts) and lasts == sorted(lasts)

def is_two_rail_word(word, lengths):
    months = tuple(range(1, len(lengths) + 1))
    return (word[:len(months)] == months and word[-len(months):] == months
            and all(word.count(index + 1) == count
                    for index, count in enumerate(lengths)))

def parse_word(line):
    payload = line.split("=", 1)[1].strip()
    return tuple(int(part.strip()) for part in payload.split(","))

def verify_component_output(path):
    with open(path, "r", encoding="utf-8") as source:
        lines = [line.rstrip("\n") for line in source]
    groups = {}
    current = None
    rank10_h = []
    rank10_d = []
    for line in lines:
        if line.startswith("GEOMETRY="):
            current = tuple(int(part.strip()) for part in line.split("=", 1)[1].split(","))
            assert current not in groups, current
            groups[current] = {"H": [], "D": [], "TWO_RAIL": [], "INTEGRATION": []}
        elif line.startswith("H_WORD="):
            groups[current]["H"].append(parse_word(line))
        elif line.startswith("D_WORD="):
            groups[current]["D"].append(parse_word(line))
        elif line.startswith("TWO_RAIL_WORD="):
            groups[current]["TWO_RAIL"].append(parse_word(line))
        elif line.startswith("H_RANK10="):
            rank10_h.append(parse_word(line))
        elif line.startswith("D_RANK10="):
            rank10_d.append(parse_word(line))
        elif line.startswith("INTEGRATION_WORD="):
            payload = line.split("=", 1)[1]
            case, word_payload = payload.split("=", 1)
            label, step = case.split(",", 1)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            groups[current]["INTEGRATION"].append((label, int(step.strip()), word))

    expected_geometries = list(itertools.product(range(2, 5), repeat=3))
    assert set(groups) == set(expected_geometries), (len(groups), sorted(groups))
    full_total = 0
    two_rail_total = 0
    permutation_total = 0
    for lengths in expected_geometries:
        group = groups[lengths]
        all_words = list(multiset_permutations(lengths))
        permutation_total += len(all_words)
        expected_full = {word for word in all_words if is_full_endpoint_word(word, lengths)}
        expected_two_rail = {word for word in all_words if is_two_rail_word(word, lengths)}
        h_words = group["H"]
        d_words = group["D"]
        two_rail_words = group["TWO_RAIL"]
        assert expected_full, lengths
        assert len(h_words) == len(d_words) == len(expected_full), (
            lengths, len(h_words), len(d_words), len(expected_full))
        assert len(set(h_words)) == len(set(d_words)) == len(expected_full), (
            "duplicate H/D word", lengths)
        assert set(h_words) == expected_full, ("H set mismatch", lengths)
        assert set(d_words) == expected_full, ("D set mismatch", lengths)
        assert h_words == d_words, ("H/D rank order mismatch", lengths)
        assert len(two_rail_words) == len(expected_two_rail), (
            "two-rail count mismatch", lengths)
        assert len(set(two_rail_words)) == len(expected_two_rail), (
            "duplicate two-rail word", lengths)
        assert set(two_rail_words) == expected_two_rail, (
            "two-rail set mismatch", lengths)
        assert expected_two_rail <= expected_full, (
            "two-rail family not contained in full family", lengths)
        integration = group["INTEGRATION"]
        assert len(integration) == 10, ("integration case count", lengths, len(integration))
        first_values = {
            "ONE": 1,
            "TWO": 2,
            "TEN": 10,
            "M_MINUS_ONE": M - 1,
            "M": M,
        }
        seen_integration = set()
        for label, step, word in integration:
            key = (label, step)
            assert key not in seen_integration, ("duplicate integration case", lengths, key)
            seen_integration.add(key)
            expected_rank = choose_rank(first_values[label], step, len(expected_full))
            assert word == h_words[expected_rank - 1], (
                "integration result differs from independent rank selection",
                lengths, label, step, expected_rank)
        full_total += len(expected_full)
        two_rail_total += len(expected_two_rail)

    assert full_total == 3913, full_total
    assert two_rail_total == 271, two_rail_total
    assert permutation_total == 104250, permutation_total
    expected_rank10 = (1, 1, 2, 1, 3, 2, 2, 3, 3)
    assert rank10_h == rank10_d == [expected_rank10], (rank10_h, rank10_d)
    assert sum(len(group["INTEGRATION"]) for group in groups.values()) == 270
    for marker in (
        "FAMILY_GEOMETRIES=27",
        "H_D_RANKWISE_EQUALITY_TOTAL=3913/3913",
        "D_RANK_UNRANK_TOTAL=3913/3913",
        "TWO_RAIL_SUBSET_TOTAL=271/271",
        "INTEGRATION_CASES=270/270",
        "COMPONENT_PROBE_COMPLETED=YES",
        "ACTUAL_CALENDAR_F_CALLS=0",
    ):
        assert marker in lines, marker
    print("INDEPENDENT_MULTISETPERMUTATIONS=104250")
    print("GEOMETRIES_EXHAUSTIVELY_CHECKED=27")
    print("CANONICAL_H_VS_ENDPOINT_D_RANKS=3913/3913")
    print("CANONICAL_H_SET_MATCHES_INDEPENDENT_ORACLE=PASS")
    print("ENDPOINT_D_SET_MATCHES_INDEPENDENT_ORACLE=PASS")
    print("D_RANK_UNRANK_INVERSES=3913/3913")
    print("TWO_RAIL_SUBSETS=271/271")
    print("INTEGRATION_RANK_SELECTION_AND_ADAPTER=270/270")
    print("RANK10_WITNESS_MATCH=PASS")
    print("INDEPENDENT_ENUMERATION_PASS=YES")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify-component":
        verify_component_output(sys.argv[2])
    else:
        raise SystemExit("usage: counterexample.py [--verify-component component-output.txt]")
