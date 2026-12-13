#!/usr/bin/env python3
"""Незалежний еталон широкого вибору. Не імпортує код кандидата."""
from collections import Counter
from pathlib import Path
import sys

from stage22_discovery11_audit import expected_records

M = 2**127 - 1
N = M + 1
SPACE = M * M


def ring_answer(first, step, offset):
    return 1 + ((first - 1 + step * offset) % M)


def wide_oracle(first, step, n):
    places = 1
    space = M
    while space < n:
        places += 1
        space *= M

    wide0 = 1
    weight = 1
    for j in range(places):
        wide0 += (ring_answer(first, step, j) - 1) * weight
        weight *= M

    limit = (space // n) * n
    current = wide0
    rejected = 0
    while current > limit:
        current = 1 + ((current - 1 + step) % space)
        rejected += 1
        if rejected > 2:
            raise ValueError("Кількість відхилень широкого вибору перевищує межу крайової перевірки")
    rank = (current - 1) % n + 1
    return places, space, wide0, limit, current, rejected, rank


def wide_number_edge(wide0, step, n, space):
    limit = (space // n) * n
    current = wide0
    rejected = 0
    while current > limit:
        current = 1 + ((current - 1 + step) % space)
        rejected += 1
        if rejected > 2:
            raise ValueError("Кількість відхилень на межі M^2 перевищує ліміт")
    return current, rejected, (current - 1) % n + 1


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in (
        "STAGE_28_DISCOVERY14_EXPECTED_RED=CONFIRMED",
        "NATIVE_EXIT=1_EXPECTED",
    ):
        if lines.count(marker) != 1:
            raise ValueError("Відсутній або повторений маркер " + marker)
    if any("STAGE_28_UNEXPECTED_WIDE_RETURN" in line for line in lines):
        raise ValueError("Маршрут широкого вибору несподівано повернув результат")

    _, _, _, _, successors, bowls, _, _, _ = expected_records()
    expected_streams = {}
    for case in range(1, 7):
        for q in range(1, 7):
            next_id = successors[case, q][0]
            first = ring_answer(
                (bowls[case, q][0] + 182) ** 2
                + 179 * bowls[case, next_id][0] + 1,
                1, 0
            )
            direction_number = ring_answer(
                (first + 195) ** 2 + 193 * first + 197 * bowls[case, 6][0],
                1, 0
            )
            step = 1 if direction_number % 2 == 1 else -1
            expected_streams[case, q] = (first, step)

    short_rows = {}
    wide_attempts = {}
    wide_rejections = {}
    for line in lines:
        if line.startswith("STAGE_28_SHORT|"):
            p = line.split("|")
            key = (int(p[1]), int(p[2]))
            if key in short_rows or len(p) != 8:
                raise ValueError("Повторений або хибний запис короткого вибору")
            short_rows[key] = tuple(map(int, p[3:8]))
        elif line.startswith("STAGE_28_WIDE_ATTEMPT|"):
            p = line.split("|")
            key = (int(p[1]), int(p[2]))
            if key in wide_attempts or len(p) != 6:
                raise ValueError("Повторена або хибна спроба широкого вибору")
            wide_attempts[key] = (int(p[3]), int(p[4]), int(p[5]))
        elif line.startswith("STAGE_28_WIDE_REJECTION|"):
            p = line.split("|")
            key = (int(p[1]), int(p[2]))
            if key in wide_rejections or len(p) != 5:
                raise ValueError("Повторена або хибна відмова широкого вибору")
            if p[3:] != ["exit=1", "reason=INVALID_SMALL_SELECTOR_INPUT"]:
                raise ValueError("Хибна причина відмови широкого вибору")
            wide_rejections[key] = True

    keys = {(case, q) for case in range(1, 7) for q in range(1, 7)}
    if set(short_rows) != keys or set(wide_attempts) != keys or set(wide_rejections) != keys:
        raise ValueError("Для короткого й широкого вибору потрібно рівно по 36 унікальних записів")
    if lines.count("STAGE_28_SHORT_CASE=PASS") != 6:
        raise ValueError("Хибні маркери завершення короткого вибору")
    if lines.count("STAGE_28_WIDE_ROUTE=LEGACY_SHORT_REUSE") != 36:
        raise ValueError("Хибна кількість маркерів широкого вибору")
    if sum("Invalid small selector input" in line for line in lines) != 36:
        raise ValueError("Очікувалося рівно 36 захисних відмов короткого вибору")

    positive = negative = 0
    rank_counts = Counter()
    limit_small = (M // 10) * 10
    for key in sorted(keys):
        first, step = expected_streams[key]
        if step == 1:
            positive += 1
        else:
            negative += 1

        short_expected = first
        short_rejected = 0
        while short_expected > limit_small:
            short_expected = ring_answer(short_expected, step, 1)
            short_rejected += 1
            if short_rejected > 10:
                raise ValueError("Забагато відхилень у контрольному короткому виборі")
        short_selected = (short_expected - 1) % 10 + 1
        if short_rows[key] != (first, step, short_expected, short_rejected, short_selected):
            raise ValueError("Розбіжність короткого вибору для " + repr(key))

        if wide_attempts[key] != (first, step, N):
            raise ValueError("Маршрут широкого вибору не отримав фактичний потік Patch12/Discovery13 для " + repr(key))
        places, space, wide0, limit, accepted, rejected, rank = wide_oracle(first, step, N)
        if places != 2 or space != SPACE or limit != SPACE - 1 or rejected != 0:
            raise ValueError("Неочікувані межі широкого простору природного потоку")
        expected_rank = N if step == 1 else 2
        if rank != expected_rank:
            raise ValueError("Невідповідність нормативного широкого рангу для " + repr(key))
        rank_counts[rank] += 1
        print(
            "STAGE_28_WIDE_ORACLE_ROW|"
            + "|".join(map(str, (key[0], key[1], first, step, wide0, limit, rank, rejected)))
        )

    if (positive, negative) != (15, 21):
        raise ValueError("Розподіл напрямків відрізняється від 15/21")
    if rank_counts != Counter({N: 15, 2: 21}):
        raise ValueError("Розподіл широких рангів відрізняється від M+1:15, 2:21")

    edge_values = [
        ("one", 1),
        ("two", 2),
        ("limit_minus_one", SPACE - 2),
        ("limit", SPACE - 1),
        ("space_M_squared", SPACE),
    ]
    edge_count = 0
    for label, wide0 in edge_values:
        for step in (1, -1):
            accepted, rejected, rank = wide_number_edge(wide0, step, N, SPACE)
            if label == "space_M_squared":
                # В обох напрямках досягаємо допустимого діапазону рівно за один крок.
                expected = (1, 1) if step == 1 else (SPACE - 1, 1)
                if (accepted, rejected) != expected:
                    raise ValueError("Хибний напрямок переходу через межу M^2")
            else:
                if accepted != wide0 or rejected != 0:
                    raise ValueError("Неочікуване зміщення на межі M^2")
            print(
                "STAGE_28_M2_EDGE|"
                + "|".join(map(str, (label, step, wide0, accepted, rejected, rank)))
            )
            edge_count += 1

    if edge_count != 10:
        raise ValueError("Неповне покриття напрямків на межі M^2")
    print(
        "STAGE_28_WIDE_ORACLE|natural=36/36|positive=15|negative=21|"
        "rank=M+1:15,2:21|places=2|space=M^2|M2_edges=10/10"
    )
    print("STAGE_28_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")


if __name__ == "__main__":
    main()
