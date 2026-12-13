#!/usr/bin/env python3
"""Незалежний аудит переходів років за нативною таблицею воріт."""

from pathlib import Path
import sys

M = 2**127 - 1
FOUNDATION_DAY = -15055671
YEAR_MIN_DAYS = 252
YEAR_MAX_DAYS = 5778
MIN_GATE_GAPS = 6
GATE_GAP_MIN = 42
GATE_GAP_MAX = 963
MARKER = "STAGE_36_DISCOVERY18_GREEN"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def choose_rank(first, step, count):
    require(1 <= first <= M and step in (-1, 1), "Пошкоджений потік")
    require(count >= 1, "Порожня родина")
    acceptance_limit = (M // count) * count
    for offset in range(2 * count + 4):
        value = 1 + ((first - 1 + step * offset) % M)
        if value <= acceptance_limit:
            return 1 + ((value - 1) % count)
    raise SystemExit("Відхилення потоку не завершилося в обмеженому бюджеті")


def candidate_tuple(open_index, close_index, gates):
    open_day = gates[open_index]
    close_day = gates[close_index]
    return (open_index, close_index, open_day, close_day, close_day - open_day)


def year_tuple(number, open_index, close_index, gates):
    return (number, open_index, close_index, gates[open_index], gates[close_index])


def parse_native(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    require(lines and lines[-1] == MARKER and lines.count(MARKER) == 1,
            "Відсутній або повторений маркер нативної перевірки")

    meta = None
    bounds = None
    gates = {}
    family_counts = {}
    candidates = {}
    streams = {}
    years = {}
    boundaries = {}
    rejections = []

    for line in lines[:-1]:
        fields = line.split("|")
        tag = fields[0]

        if tag == "META":
            require(len(fields) == 5 and meta is None, "Некоректний META")
            require(fields[1] == "FOUNDATION_DAY" and fields[3] == "M",
                    "Невідомий формат META")
            meta = (int(fields[2]), int(fields[4]))
        elif tag == "GATE_BOUNDS":
            require(len(fields) == 4 and bounds is None, "Некоректний GATE_BOUNDS")
            bounds = tuple(map(int, fields[1:]))
        elif tag == "GATE":
            require(len(fields) == 3, "Некоректний GATE")
            index, day = map(int, fields[1:])
            require(index not in gates, "Повторний індекс воріт")
            gates[index] = day
        elif tag == "FAMILY":
            require(len(fields) == 3, "Некоректний FAMILY")
            route, count = fields[1], int(fields[2])
            require(route not in family_counts, "Повторна кандидатна родина")
            family_counts[route] = count
            candidates[route] = []
        elif tag == "CANDIDATE":
            require(len(fields) == 8, "Некоректний CANDIDATE")
            route = fields[1]
            require(route in candidates, "Кандидат без оголошеної родини")
            ordinal, open_index, close_index, open_day, close_day, length = map(int, fields[2:])
            require(ordinal == len(candidates[route]), "Порушено порядок кандидатів")
            candidates[route].append(
                (open_index, close_index, open_day, close_day, length)
            )
        elif tag == "STREAM":
            require(len(fields) == 8, "Некоректний STREAM")
            route = fields[1]
            require(route not in streams, "Повторний потік")
            streams[route] = tuple(map(int, fields[2:]))
        elif tag == "YEAR":
            require(len(fields) == 7, "Некоректний YEAR")
            route = fields[1]
            require(route not in years, "Повторний результат року")
            years[route] = tuple(map(int, fields[2:]))
        elif tag == "BOUNDARY":
            require(len(fields) == 8, "Некоректний BOUNDARY")
            case_id = int(fields[1])
            require(case_id not in boundaries, "Повторна гранична перевірка")
            boundaries[case_id] = tuple(map(int, fields[2:]))
        elif tag == "REJECTION":
            require(len(fields) == 4, "Некоректний REJECTION")
            rejections.append(tuple(map(int, fields[1:])))
        else:
            raise SystemExit(f"Невідомий нативний запис {tag}")

    require(meta == (FOUNDATION_DAY, M), "Невірні константи FOUNDATION_DAY або M")
    require(bounds is not None, "Немає меж таблиці воріт")
    minimum, maximum, count = bounds
    require(count == maximum - minimum + 1 == len(gates), "Неповна таблиця воріт")
    require(set(gates) == set(range(minimum, maximum + 1)), "Пропуск індексу воріт")
    require(gates.get(0) == FOUNDATION_DAY, "Ворота 0 не збігаються з FOUNDATION_DAY")

    ordered_days = [gates[index] for index in range(minimum, maximum + 1)]
    require(all(a < b for a, b in zip(ordered_days, ordered_days[1:])),
            "Дні воріт не є строго зростаючими")
    gaps = [b - a for a, b in zip(ordered_days, ordered_days[1:])]
    require(all(GATE_GAP_MIN <= gap <= GATE_GAP_MAX for gap in gaps),
            "Проміжок між воротами поза межами 42..963")

    routes = {"YEAR5000", "NEXT1", "NEXT2", "PREV1", "PREV2"}
    require(set(family_counts) == routes, "Неповний набір кандидатних родин")
    require(set(candidates) == routes and set(streams) == routes and set(years) == routes,
            "Неповні дані маршрутів")
    require(set(boundaries) == set(range(1, 10)), "Потрібно рівно дев'ять меж")
    return gates, family_counts, candidates, streams, years, boundaries, minimum, maximum, rejections


def year5000_candidates(gates, minimum, maximum):
    result = []
    for open_index in range(minimum, maximum):
        for close_index in range(open_index + 1, maximum + 1):
            if close_index - open_index < MIN_GATE_GAPS:
                continue
            row = candidate_tuple(open_index, close_index, gates)
            length = row[4]
            if length < YEAR_MIN_DAYS:
                continue
            if length > YEAR_MAX_DAYS:
                break
            if row[2] < FOUNDATION_DAY <= row[3]:
                result.append(row)
    return sorted(result, key=lambda row: (row[4], row[2]))


def next_candidates(gates, known_year, maximum):
    open_index = known_year[2]
    open_day = gates[open_index]
    result = []
    for close_index in range(open_index + 1, maximum + 1):
        row = candidate_tuple(open_index, close_index, gates)
        if row[4] > YEAR_MAX_DAYS:
            break
        if close_index - open_index >= MIN_GATE_GAPS and row[4] >= YEAR_MIN_DAYS:
            result.append(row)
    require(result, "Немає кандидатів наступного року")
    return result


def previous_candidates(gates, known_year, minimum):
    close_index = known_year[1]
    close_day = gates[close_index]
    result = []
    for open_index in range(close_index - 1, minimum - 1, -1):
        row = candidate_tuple(open_index, close_index, gates)
        if row[4] > YEAR_MAX_DAYS:
            break
        if close_index - open_index >= MIN_GATE_GAPS and row[4] >= YEAR_MIN_DAYS:
            result.append(row)
    require(result, "Немає кандидатів попереднього року")
    return result


def main():
    (gates, family_counts, candidates, streams, years, boundaries,
     minimum, maximum, rejections) = parse_native(sys.argv[1])
    expected_rejections = [
        (43, 1, 1), (43, -1, 43),
        (5, 1, 1), (5, -1, 5),
        (6, 1, 1), (6, -1, 6),
    ]
    require(rejections == expected_rejections,
            "Нативні проби відхилення не збігаються з очікуваними")

    expected_families = {}
    expected_years = {}

    def validate_route(route, expected_family, seal, target_day):
        expected_families[route] = expected_family
        require(candidates[route] == expected_family,
                f"Розбіжність кандидатної родини {route}")
        require(family_counts[route] == len(expected_family),
                f"Невірна кількість кандидатів {route}")
        stream_seal, stream_target, first, step, count, reported_rank = streams[route]
        require((stream_seal, stream_target) == (seal, target_day),
                f"Невірний контекст потоку {route}")
        require(count == len(expected_family),
                f"Розмір простору потоку {route}")
        rank = choose_rank(first, step, count)
        require(rank == reported_rank, f"Хибний ранг з відліком від 1 для {route}")
        return rank

    base_family = year5000_candidates(gates, minimum, maximum)
    require(len(base_family) == 43,
            "Незалежний еталон не відтворив 43 кандидати року 5000")
    base_rank = validate_route("YEAR5000", base_family, 10, FOUNDATION_DAY)
    base_candidate = base_family[base_rank - 1]
    expected_years["YEAR5000"] = (
        5000, base_candidate[0], base_candidate[1],
        base_candidate[2], base_candidate[3]
    )

    next1_family = next_candidates(gates, expected_years["YEAR5000"], maximum)
    next1_rank = validate_route("NEXT1", next1_family, 11,
                                expected_years["YEAR5000"][4])
    next1_candidate = next1_family[next1_rank - 1]
    expected_years["NEXT1"] = (
        5001, expected_years["YEAR5000"][2], next1_candidate[1],
        expected_years["YEAR5000"][4], next1_candidate[3]
    )

    next2_family = next_candidates(gates, expected_years["NEXT1"], maximum)
    next2_rank = validate_route("NEXT2", next2_family, 11,
                                expected_years["NEXT1"][4])
    next2_candidate = next2_family[next2_rank - 1]
    expected_years["NEXT2"] = (
        5002, expected_years["NEXT1"][2], next2_candidate[1],
        expected_years["NEXT1"][4], next2_candidate[3]
    )

    prev1_family = previous_candidates(gates, expected_years["YEAR5000"], minimum)
    prev1_rank = validate_route("PREV1", prev1_family, 12,
                                expected_years["YEAR5000"][3])
    prev1_candidate = prev1_family[prev1_rank - 1]
    expected_years["PREV1"] = (
        4999, prev1_candidate[0], expected_years["YEAR5000"][1],
        prev1_candidate[2], expected_years["YEAR5000"][3]
    )

    prev2_family = previous_candidates(gates, expected_years["PREV1"], minimum)
    prev2_rank = validate_route("PREV2", prev2_family, 12,
                                expected_years["PREV1"][3])
    prev2_candidate = prev2_family[prev2_rank - 1]
    expected_years["PREV2"] = (
        4998, prev2_candidate[0], expected_years["PREV1"][1],
        prev2_candidate[2], expected_years["PREV1"][3]
    )

    require(years == expected_years,
            "Вибрані інтервали не відповідають незалежному еталону")

    for route, year in years.items():
        number, open_index, close_index, open_day, close_day = year
        require(open_index < close_index, f"Некоректні індекси {route}")
        require(gates[open_index] == open_day and gates[close_index] == close_day,
                f"Дні не відповідають індексам {route}")
        require(close_index - open_index >= MIN_GATE_GAPS,
                f"Недостатньо проміжків воріт {route}")
        require(YEAR_MIN_DAYS <= close_day - open_day <= YEAR_MAX_DAYS,
                f"Довжина року поза межами {route}")

    base = years["YEAR5000"]
    next1 = years["NEXT1"]
    next2 = years["NEXT2"]
    prev1 = years["PREV1"]
    prev2 = years["PREV2"]
    require(next1[1] == base[2] and next1[3] == base[4],
            "NEXT1 не суміжний з YEAR5000")
    require(next2[1] == next1[2] and next2[3] == next1[4],
            "NEXT2 не суміжний з NEXT1")
    require(prev1[2] == base[1] and prev1[4] == base[3],
            "PREV1 не суміжний з YEAR5000")
    require(prev2[2] == prev1[1] and prev2[4] == prev1[3],
            "PREV2 не суміжний з PREV1")

    expected_boundaries = [
        (base[3] - 1, prev1),
        (base[3], prev1),
        (base[3] + 1, base),
        (base[4] - 1, base),
        (base[4], base),
        (base[4] + 1, next1),
        (next1[4], next1),
        (next1[4] + 1, next2),
        (prev1[3], prev2),
    ]
    for case_id, (target_day, expected_year) in enumerate(expected_boundaries, 1):
        actual = boundaries[case_id]
        require(actual == (target_day, *expected_year),
                f"Невірний результат findTargetYear для межі {case_id}")
        require(expected_year[3] < target_day <= expected_year[4],
                f"Порушено включення/виключення межі {case_id}")

    require(boundaries[2][0] == base[3] and boundaries[2][1] == prev1[0],
            "Відкрита нижня межа YEAR5000 не перевірена")
    require(boundaries[5][0] == base[4] and boundaries[5][1] == base[0],
            "Включена верхня межа YEAR5000 не перевірена")
    require(boundaries[7][0] == next1[4] and boundaries[7][1] == next1[0],
            "Включена верхня межа NEXT1 не перевірена")
    require(boundaries[9][0] == prev1[3] and boundaries[9][1] == prev2[0],
            "Відкрита нижня межа PREV1 не перевірена")

    print(
        "STAGE_36_DIFFERENTIAL=PASS"
        f"|gates={len(gates)}|year5000_candidates=43"
        "|next=2|previous=2|boundaries=9|streams=5"
    )


if __name__ == "__main__":
    main()
