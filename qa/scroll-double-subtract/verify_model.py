#!/usr/bin/env python3
"""Verifikasyon endepandan Python pou pwosedi doubman/soustraksyon an."""

from __future__ import annotations

import json
import random

M = 2**127 - 1


def double_subtract_remainder(value: int, modulus: int):
    if modulus <= 0:
        raise ValueError("Divizè a dwe pozitif")

    negative = value < 0
    magnitude = abs(value)
    powers = []
    current = modulus

    while current <= magnitude:
        powers.append(current)
        current *= 2

    remaining = magnitude
    steps = []
    for multiple in reversed(powers):
        before = remaining
        taken = remaining >= multiple
        if taken:
            remaining -= multiple
        steps.append((multiple, before, taken, remaining))

    absolute_remainder = remaining
    if negative and absolute_remainder:
        remainder = modulus - absolute_remainder
    else:
        remainder = absolute_remainder

    trace = {
        "powers": powers,
        "next_power": current,
        "steps": steps,
        "absolute_remainder": absolute_remainder,
        "remainder": remainder,
    }
    return remainder, trace


def verify_case(value: int, modulus: int):
    remainder, trace = double_subtract_remainder(value, modulus)
    assert remainder == value % modulus
    assert 0 <= remainder < modulus
    assert trace["next_power"] > abs(value)

    powers = trace["powers"]
    if powers:
        assert powers[0] == modulus
        assert powers[-1] <= abs(value)
        assert trace["next_power"] == powers[-1] * 2
    else:
        assert trace["next_power"] == modulus

    assert all(powers[i] == powers[i - 1] * 2
               for i in range(1, len(powers)))

    remaining = abs(value)
    for multiple, before, taken, after in trace["steps"]:
        assert before == remaining
        assert taken == (remaining >= multiple)
        assert after == (before - multiple if taken else before)
        assert after <= before
        remaining = after

    assert remaining == trace["absolute_remainder"]
    save = modulus if remainder == 0 else remainder
    assert save == (modulus if value % modulus == 0 else value % modulus)
    return len(powers), sum(1 for step in trace["steps"] if step[2])


def main():
    cases = 0
    doubling_entries = 0
    actual_subtractions = 0

    fixed = [
        0, 1, -1, M - 1, M, M + 1, 2 * M - 1, 2 * M, 2 * M + 1,
        3 * M - 1, 3 * M, 3 * M + 1, 4 * M - 1, 4 * M, 4 * M + 1,
        5 * M + 17, M * M - 1, M * M, M * M + 1, M**5 + 123456789,
        -(M - 1), -M, -(M + 1), -(2 * M - 1), -(2 * M), -(2 * M + 1),
        -(M**5 + 987654321),
    ]

    for value in fixed:
        d, s = verify_case(value, M)
        cases += 1
        doubling_entries += d
        actual_subtractions += s

    small_moduli = [
        1, 2, 3, 7, 9, 10, 9999999, 10000000, 10000001,
        2**64 - 1, 2**64 + 1,
    ]
    for modulus in small_moduli:
        values = [
            0, 1, -1, modulus - 1, modulus, modulus + 1,
            2 * modulus - 1, 2 * modulus, 2 * modulus + 1,
            3 * modulus + 17, -(3 * modulus + 17), 10**100 + 123,
        ]
        for value in values:
            d, s = verify_case(value, modulus)
            cases += 1
            doubling_entries += d
            actual_subtractions += s

    rng = random.Random(20261213)
    for _ in range(5000):
        modulus_bits = rng.randint(1, 1024)
        modulus = rng.getrandbits(modulus_bits) or 1
        value_bits = rng.randint(0, 8192)
        value = rng.getrandbits(value_bits)
        if rng.randrange(2):
            value = -value
        d, s = verify_case(value, modulus)
        cases += 1
        doubling_entries += d
        actual_subtractions += s

    rejected_invalid_moduli = 0
    for invalid in (0, -1):
        try:
            double_subtract_remainder(5, invalid)
        except ValueError:
            rejected_invalid_moduli += 1
        else:
            raise AssertionError("Yon divizè ki pa pozitif pa te rejte")

    # Gwo sote rejè PATCH 13 la: pa gen iterasyon sou rejè yo.
    options = 2**126 + 1
    seed = M
    limit = (M // options) * options
    rejected = seed - limit
    accepted = seed - rejected
    rank = 1 + ((accepted - 1) % options)

    assert limit == options
    assert rejected == 2**126 - 2
    assert rejected > 2**64
    assert accepted == options
    assert rank == options

    seeds = [1, M - 1, M]
    positions = [
        0, 1, 2, M - 1, M, M + 1, 2 * M + 17,
        rejected - 1, rejected, rejected + 1,
    ]
    stream_checks = 0
    for first in seeds:
        for direction in (-1, 1):
            for index in positions:
                value = first + direction * index
                candidate_remainder, _ = double_subtract_remainder(value, M)
                candidate_save = M if candidate_remainder == 0 else candidate_remainder
                existing_save = M if value % M == 0 else value % M
                assert candidate_save == existing_save
                stream_checks += 1

    print(json.dumps({
        "eta": "PASS",
        "ka_total": cases,
        "ka_fwontye_M": len(fixed),
        "ka_divize_jeneral": len(small_moduli) * 12,
        "ka_owaza": 5000,
        "antre_doublaj_total": doubling_entries,
        "soustraksyon_efektif_total": actual_subtractions,
        "divize_ki_pa_pozitif_rejte": rejected_invalid_moduli,
        "pozisyon_repons_PATCH13": stream_checks,
        "kantite_reje_gwo": str(rejected),
        "reje_gwo_plis_pase_2_pisans_64": rejected > 2**64,
        "repons_aksepte": str(accepted),
        "rank_PATCH13": str(rank),
        "bit_M": M.bit_length(),
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
