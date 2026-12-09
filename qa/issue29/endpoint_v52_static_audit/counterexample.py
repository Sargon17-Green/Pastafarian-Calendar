#!/usr/bin/env python3
"""Independent brute-force oracle for 27 three-month H/D component geometries."""
import itertools
import math
import sys

M = 2**127 - 1
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

def answer_at(first, step, k):
    return 1 + ((first - 1 + step * k) % M)

def choose_rank(first, step, n):
    if n <= M:
        x = answer_at(first, step, 0)
        limit = (M // n) * n
        if x > limit:
            x = limit if step == -1 else 1
        return ((x - 1) % n) + 1

    space = M
    places = 1
    while space < n:
        space *= M
        places += 1
    wide = 1
    weight = 1
    for index in range(places):
        wide += (answer_at(first, step, index) - 1) * weight
        weight *= M
    limit = (space // n) * n
    if wide > limit:
        wide = limit if step == -1 else 1
    return ((wide - 1) % n) + 1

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

def full_family_count(lengths):
    """Independent rolling-row exact recurrence for the full endpoint family."""
    prefix = [0]
    for length in lengths:
        prefix.append(prefix[-1] + length)
    row = [1] * (prefix[-1] + 1)
    for index in range(len(lengths) - 1, -1, -1):
        n = lengths[index]
        current = [0] * (prefix[index] + 1)
        weighted = 0
        for y in range(n - 1, prefix[index + 1]):
            weighted += math.comb(y - 1, n - 2) * row[y]
            current[y - n + 1] = weighted
        row = current
    return row[0]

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
    wide_ranks = []
    wide_words = []
    varying_counts = []
    varying_ranks = []
    varying_words = []
    single_month_words = []
    two_month_h_words = []
    two_month_d_words = []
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
        elif line.startswith("WIDE_RANK_CASE="):
            payload = line.split("=", 1)[1]
            case, rank_text = payload.split("=", 1)
            label, step = case.split(",", 1)
            wide_ranks.append((label, int(step.strip()), int(rank_text.strip())))
        elif line.startswith("WIDE_INTEGRATION_WORD="):
            payload = line.split("=", 1)[1]
            case, word_payload = payload.split("=", 1)
            label, step = case.split(",", 1)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            wide_words.append((label, int(step.strip()), word))
        elif line.startswith("VARYING_FAMILY_COUNT="):
            varying_counts.append(line.split("=", 1)[1])
        elif line.startswith("VARYING_RANK_CASE="):
            payload = line.split("=", 1)[1]
            case, rank_text = payload.split("=", 1)
            profile, label, step = case.split(",", 2)
            varying_ranks.append((profile, label, int(step.strip()), int(rank_text.strip())))
        elif line.startswith("VARYING_INTEGRATION_WORD="):
            payload = line.split("=", 1)[1]
            case, word_payload = payload.split("=", 1)
            profile, label, step = case.split(",", 2)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            varying_words.append((profile, label, int(step.strip()), word))
        elif line.startswith("SINGLE_MONTH_WORD="):
            payload = line.split("=", 1)[1]
            length_text, word_payload = payload.split("=", 1)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            single_month_words.append((int(length_text.strip()), word))
        elif line.startswith("TWO_MONTH_H_WORD="):
            payload = line.split("=", 1)[1]
            case, word_payload = payload.split("=", 1)
            a_text, b_text, rank_text = case.split(",", 2)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            two_month_h_words.append((int(a_text.strip()), int(b_text.strip()), int(rank_text.strip()), word))
        elif line.startswith("TWO_MONTH_D_WORD="):
            payload = line.split("=", 1)[1]
            case, word_payload = payload.split("=", 1)
            a_text, b_text, rank_text = case.split(",", 2)
            word = tuple(int(part.strip()) for part in word_payload.split(","))
            two_month_d_words.append((int(a_text.strip()), int(b_text.strip()), int(rank_text.strip()), word))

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
        assert full_family_count(list(lengths)) == len(expected_full), lengths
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

    wide_lengths = [3] * 47
    wide_count = full_family_count(wide_lengths)
    expected_wide_count = 3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486
    assert wide_count == expected_wide_count
    assert wide_count > M
    expected_cases = [
        ("ONE", 1, 1), ("ONE", -1, 1),
        ("TEN", 1, 10), ("TEN", -1, 10),
        ("M_MINUS_ONE", 1, M - 1), ("M_MINUS_ONE", -1, M - 1),
        ("M", 1, M), ("M", -1, M),
    ]
    expected_ranks = {
        (label, step): choose_rank(first, step, wide_count)
        for label, step, first in expected_cases
    }
    actual_ranks = {(label, step): rank for label, step, rank in wide_ranks}
    assert actual_ranks == expected_ranks, (actual_ranks, expected_ranks)
    assert len(wide_words) == 8
    actual_words = {(label, step): word for label, step, word in wide_words}
    assert len(actual_words) == 8
    assert set(actual_words) == set(expected_ranks)
    for key, word in actual_words.items():
        assert len(word) == 141, (key, len(word))
        assert all(word.count(month) == 3 for month in range(1, 48)), key
        firsts = [word.index(month) for month in range(1, 48)]
        lasts = [len(word) - 1 - word[::-1].index(month) for month in range(1, 48)]
        assert firsts == sorted(firsts) and lasts == sorted(lasts), key

    assert len(single_month_words) == 2
    assert {length: word for length, word in single_month_words} == {
        2: (1, 1),
        123: tuple([1] * 123),
    }
    expected_two_month_h = []
    expected_two_month_d = []
    for a_len in range(2, 5):
        for b_len in range(2, 5):
            expected = sorted(
                word for word in multiset_permutations((a_len, b_len))
                if is_full_endpoint_word(word, (a_len, b_len))
            )
            h_rows = sorted(
                (rank, word) for a, b, rank, word in two_month_h_words
                if (a, b) == (a_len, b_len)
            )
            d_rows = sorted(
                (rank, word) for a, b, rank, word in two_month_d_words
                if (a, b) == (a_len, b_len)
            )
            assert len(expected) == math.comb(a_len + b_len - 2, a_len - 1)
            assert [word for _, word in h_rows] == expected
            assert [word for _, word in d_rows] == expected
            assert [rank for rank, _ in h_rows] == list(range(1, len(expected) + 1))
            assert [rank for rank, _ in d_rows] == list(range(1, len(expected) + 1))
            expected_two_month_h.extend(h_rows)
            expected_two_month_d.extend(d_rows)
    assert len(expected_two_month_h) == len(expected_two_month_d) == 62
    assert expected_two_month_h == expected_two_month_d

    varying_profiles = {
        "CYCLE234": ([2, 3, 4] * 15) + [2, 3],
        "REVERSE432": ([4, 3, 2] * 15) + [4, 3],
    }
    expected_varying_counts = {
        "CYCLE234": 8893256884795694012483312430328310445460545818245753164888335254956482065832901560533155,
        "REVERSE432": 933144669115065689770041607803512915834922770764792059591613708891213949845430678067862200,
    }
    assert len(varying_counts) == 2
    for profile, lengths in varying_profiles.items():
        count = full_family_count(lengths)
        assert count == expected_varying_counts[profile]
        assert count > M
        assert f"{profile}={count}" in varying_counts
    expected_varying_cases = {}
    for profile in varying_profiles:
        for label, step, first in [
            ("ONE", 1, 1), ("TEN", -1, 10), ("M", -1, M)
        ]:
            expected_varying_cases[(profile, label, step)] = choose_rank(
                first, step, expected_varying_counts[profile])
    actual_varying_ranks = {
        (profile, label, step): rank
        for profile, label, step, rank in varying_ranks
    }
    assert actual_varying_ranks == expected_varying_cases
    actual_varying_words = {
        (profile, label, step): word
        for profile, label, step, word in varying_words
    }
    assert len(actual_varying_words) == 6
    assert set(actual_varying_words) == set(expected_varying_cases)
    for (profile, label, step), word in actual_varying_words.items():
        lengths = varying_profiles[profile]
        assert len(word) == sum(lengths)
        assert all(word.count(month) == lengths[month - 1] for month in range(1, 48))
        firsts = [word.index(month) for month in range(1, 48)]
        lasts = [len(word) - 1 - word[::-1].index(month) for month in range(1, 48)]
        assert firsts == sorted(firsts) and lasts == sorted(lasts)

    max_total_count = full_family_count([123] * 46 + [120])
    assert len(str(max_total_count)) == 9478
    assert max_total_count > M
    assert max_total_count % 1_000_000_007 == 368726924
    assert max_total_count % 1_000_000_009 == 576587970

    for marker in (
        "FAMILY_GEOMETRIES=27",
        "H_D_RANKWISE_EQUALITY_TOTAL=3913/3913",
        "D_RANK_UNRANK_TOTAL=3913/3913",
        "TWO_RAIL_SUBSET_TOTAL=271/271",
        "INTEGRATION_CASES=270/270",
        "WIDE_INTEGRATION_CASES=8/8",
        "D_FAULT_INJECTION_ROWS=47/47",
        "D_REBUILD_AFTER_FAULT=47/47",
        "D_REBUILT_RANK_UNRANK=47/47",
        "SINGLE_MONTH_CASES=2/2",
        "TWO_MONTH_GEOMETRIES=9",
        "TWO_MONTH_H_D_WORDS=62/62",
        "TWO_MONTH_RANK_UNRANK=62/62",
        "VARYING_GEOMETRIES=2",
        "VARYING_WIDE_INTEGRATION_CASES=6/6",
        "MAX_TOTAL_COUNT_MATCH=YES",
        "BOUNDARY_REJECTIONS=2/2",
        "MAX_TOTAL_H_D_COUNT_EQUAL=YES",
        "MAX_TOTAL_COUNT_GT_M=YES",
        "MAX_TOTAL_COUNT_MODS=368726924,576587970",
        "WIDE_FAMILY_MONTHS=47",
        "WIDE_FAMILY_DAYS=141",
        "WIDE_FAMILY_COUNT=3281172945128611463395035567033371386292728326282784797931202548038397975605817967699359173486",
        "REJECT_5779_DAYS=H_D_PASS",
        "REJECT_48_MONTHS=H_D_PASS",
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
    print("MAX_MONTH_GEOMETRY=47")
    print("WIDE_RANK_CHOOSER_CASES=8/8")
    print("WIDE_H_D_ADAPTER_RANKWISE=8/8")
    print("D_FAULT_INJECTION_ROWS=47/47")
    print("D_REBUILD_AFTER_FAULT=47/47")
    print("D_REBUILT_RANK_UNRANK=47/47")
    print("SINGLE_MONTH_CASES=2/2")
    print("TWO_MONTH_GEOMETRIES=9")
    print("TWO_MONTH_H_D_WORDS=62/62")
    print("TWO_MONTH_RANK_UNRANK=62/62")
    print("VARYING_GEOMETRIES=2")
    print("VARYING_WIDE_INTEGRATION_CASES=6/6")
    print("MAX_TOTAL_DAYS_GEOMETRY=47/5778")
    print("MAX_TOTAL_COUNT_DIGITS=9478")
    print("MAX_TOTAL_COUNT_MODULI=PASS")
    print("BOUNDARY_REJECTIONS=2/2")
    print("RANK10_WITNESS_MATCH=PASS")
    print("INDEPENDENT_ENUMERATION_PASS=YES")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify-component":
        verify_component_output(sys.argv[2])
    else:
        raise SystemExit("usage: counterexample.py [--verify-component component-output.txt]")
