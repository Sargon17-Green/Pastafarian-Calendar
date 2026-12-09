#!/usr/bin/env python3
"""Pure-Python model of source ticket/rank formulas; no Ada Calendar_Date runs."""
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

if __name__ == "__main__":
    main()
