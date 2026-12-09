#!/usr/bin/env python3
"""Pure-Python model of source formulas; no Ada calendar function is executed."""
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
    picks = [choose_rank(answer_at(first, step, i), step, 3 - i)
             for i in range(3)]
    rank = choose_rank(first, step, 6)
    old = from_choices(lengths, picks)
    print({"M": M, "lengths": lengths, "first": first, "step": step,
           "tickets": picks, "global_rank": rank, "old_weave": old})
    assert picks == [1, 1, 1]
    assert rank == 4
    print("PURE_MODEL_PASS")

if __name__ == "__main__":
    main()
