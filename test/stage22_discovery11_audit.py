#!/usr/bin/env python3
"""Незалежний повний еталон для Discovery11 з 46 краплями та 12 подальшими перемішуваннями."""
from pathlib import Path
import sys

from stage18_discovery09_audit import (
    FOUNDATION_DAY, HIDDEN_COEFFICIENTS, HIDDEN_GRIND_STONES,
    VISIBLE_GRINDS, make_stones, save,
)
from stage18_pours_audit import POUR_CASES, PRIMES, initial_bowls, parse_rows

def lex_unrank0(rank0):
    if not 0 <= rank0 < 720:
        raise ValueError(f"Ранг поза межами 0..719: {rank0}")
    remaining = [1, 2, 3, 4, 5, 6]
    order = []
    for slots_left in range(6, 0, -1):
        block = __import__("math").factorial(slots_left - 1)
        digit, rank0 = divmod(rank0, block)
        order.append(remaining.pop(digit))
    return tuple(order)

def hidden_values(counts, stones):
    action, target, distance, connection, direction = counts
    hidden = {}
    for k, (a, b, c, d) in enumerate(HIDDEN_COEFFICIENTS, start=1):
        x = action + a*target + b*distance + c*connection + d*direction
        x += sum(stones[k-1])
        x = save(x)
        for grind, stone_index in enumerate(HIDDEN_GRIND_STONES, start=1):
            x = save(x*x + 3*x + stones[k-1][stone_index] + grind)
        hidden[k] = x
    return hidden

def next_in_order(order, queried_id):
    pos = order.index(queried_id)
    return order[(pos + 1) % 6]

def expected_case(c, t, stones):
    from stage18_discovery09_audit import day_count
    action, target = day_count(c), day_count(t)
    distance = abs(t-c) + 1
    connection = action + target
    direction = 1 if t < c else (2 if t == c else 3)
    counts = (action, target, distance, connection, direction)
    hidden = hidden_values(counts, stones)

    visible = {}
    drops = {}
    for i in range(1, 47):
        def prior(back):
            slot = i - back
            return visible[slot] if slot >= 1 else hidden[1-slot]
        p1, p3, p7 = prior(1), prior(3), prior(7)
        stone = stones[i-1]
        x = save(stone[0]*action + stone[1]*target + stone[2]*distance
                 + stone[3]*connection + stone[4]*direction + p1 + 3*p3 + 5*p7 + i)
        for a, b, cc, d, stone_index in VISIBLE_GRINDS:
            x = save(x*x + a*x + b*p1 + cc*p3 + d*p7 + stone[stone_index])
        visible[i] = x
        drops[i] = x

    bowls = dict(enumerate(initial_bowls(c, t), 1))
    order46 = None
    for i in range(1, 47):
        drop = drops[i]
        order = lex_unrank0((drop-1) % 720)
        if i == 46:
            order46 = order
        old = bowls.copy()
        pours = [
            save(drop*drop + stones[i-1][p]*old[order[p]] + (3,5,7)[p]*i)
            if p < 3 else 0 for p in range(6)
        ]
        factors = [stones[i-1][p] for p in (0,1,2,3,4,0)]
        pending = old.copy()
        for p, bowl in enumerate(order):
            prev_id, next_id = order[(p-1)%6], order[(p+1)%6]
            s = old[bowl] + 2*old[prev_id] + 3*old[next_id] + pours[p] + drop + factors[p]
            pending[bowl] = save(s*s + 5*old[prev_id]*old[next_id] + i*(p+1))
        bowls = pending

    post_stirs = {}
    final_order = None
    for stir in range(1, 13):
        old = bowls.copy()
        saved_sum = save(sum(old.values()) + 149*stir)
        order_number = (saved_sum-1) % 720 + 1
        order = lex_unrank0(order_number-1)
        pending = old.copy()
        for position, bowl in enumerate(order, start=1):
            prev_id, next_id = order[(position-2)%6], order[position%6]
            s = old[bowl] + 3*old[prev_id] + 5*old[next_id] + saved_sum + stir + position*position
            pending[bowl] = save(s*s + 7*old[prev_id]*old[next_id])
        bowls = pending
        post_stirs[(stir,)] = (saved_sum, order_number)
        final_order = order

    successors = {
        (queried_id,): (next_in_order(order46, queried_id),
                        next_in_order(final_order, queried_id))
        for queried_id in range(1, 7)
    }
    order_rows = {
        (position,): (order46[position-1], final_order[position-1])
        for position in range(1, 7)
    }
    return drops, post_stirs, order_rows, successors, bowls, order46, final_order

def expected_records():
    stones = make_stones()
    inputs, drops, poststirs, orders, successors, final_bowls = {}, {}, {}, {}, {}, {}
    overwritten_cases = mismatches = controls = 0
    for case, (c, t) in POUR_CASES.items():
        result = expected_case(c, t, stones)
        case_drops, case_post, case_orders, case_successors, bowls, order46, final_order = result
        drop46 = case_drops[46]
        inputs[(case,)] = (c, t, drop46, (drop46-1) % 720)
        for i, value in case_drops.items():
            drops[(case, i)] = (value,)
        for (stir,), values in case_post.items():
            poststirs[(case, stir)] = values
        for (position,), values in case_orders.items():
            orders[(case, position)] = values
        for (queried_id,), values in case_successors.items():
            successors[(case, queried_id)] = values
            if values[0] == values[1]:
                controls += 1
            else:
                mismatches += 1
        for bowl_id, value in bowls.items():
            final_bowls[(case, bowl_id)] = (value,)
        if order46 != final_order:
            overwritten_cases += 1
    return inputs, drops, poststirs, orders, successors, final_bowls, overwritten_cases, mismatches, controls

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage22_discovery11_audit.py NATIVE_LOG")
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=1", "STAGE_22_DISCOVERY11_EXPECTED_RED=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError(f"Відсутній або повторений маркер {marker}")
    coverage = "STAGE_22_COVERAGE|order_overwritten=6/6|successor_mismatch=30/36|controls=6/36"
    if lines.count(coverage) != 1:
        raise ValueError("Неочікуваний маркер покриття нативної перевірки Discovery11")

    expected = expected_records()
    inputs, drops, poststirs, orders, successors, final_bowls, overwritten, mismatches, controls = expected
    observed = (
        parse_rows(lines, "STAGE_22_INPUT", 1, 4),
        parse_rows(lines, "STAGE_22_DROP", 2, 1),
        parse_rows(lines, "STAGE_22_POSTSTIR", 2, 2),
        parse_rows(lines, "STAGE_22_ORDER", 2, 2),
        parse_rows(lines, "STAGE_22_SUCCESSOR", 2, 2),
        parse_rows(lines, "STAGE_22_FINAL_BOWL", 2, 1),
    )
    if observed != (inputs, drops, poststirs, orders, successors, final_bowls):
        raise ValueError("Розбіжність повного порівняння 46 крапель, подальших перемішувань, перезаписаного порядку, наступника чи кінцевого стану чаш")
    if (len(drops), len(poststirs), len(orders), len(successors), len(final_bowls),
        overwritten, mismatches, controls) != (276, 72, 36, 36, 36, 6, 30, 6):
        raise ValueError("Неочікуване покриття Discovery11")

    print("STAGE_22_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    print("STAGE_22_COVERAGE|drops=276/276|poststirs=72/72|orders=36/36|"
          f"successor_mismatch={mismatches}/36|controls={controls}/36|final_bowls=36/36")

if __name__ == "__main__":
    main()
