#!/usr/bin/env python3
"""Незалежне відтворення полів дати року 5001 із нативного журналу структури."""
from collections import Counter
from pathlib import Path
import re
import sys

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("STAGE_37_AUDIT_FAIL=" + message)

def read_markers(path: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.startswith("YEAR_5001_"):
            require(key not in result, f"Повторений маркер {key} у файлі {path}")
            result[key] = value
    return result

def parse_ints(value: str, label: str) -> list[int]:
    require(value != "", f"Порожній список цілих чисел {label}")
    try:
        return [int(part) for part in value.split(",")]
    except ValueError as exc:
        raise SystemExit(f"STAGE_37_AUDIT_FAIL=Хибний список цілих чисел {label}: {exc}")

def catalog_array(source: str, name: str) -> list[str]:
    match = re.search(
        rf"const\s+{re.escape(name)}\s*:[^\n]*=\s*\[(.*?)\];",
        source,
        flags=re.DOTALL,
    )
    require(match is not None, f"У каталозі відсутній масив {name}")
    return re.findall(r'"([^"]*)"', match.group(1))

def expected_date(
    target_day: int,
    year_number: int,
    open_index: int,
    close_index: int,
    open_day: int,
    close_day: int,
    gates: dict[int, int],
    cutlet_partition: list[int],
    cutlet_name_indices: list[int],
    month_weaving: list[int],
    month_name_indices: list[int],
    cutlet_names: list[str],
    month_names: list[str],
) -> dict[str, str]:
    offset = target_day - (open_day + 1)
    require(0 <= offset < len(month_weaving), f"Цільовий день поза межами року {target_day}")
    cursor = open_index
    cutlet_index = -1
    day_in_cutlet = -1
    cutlet_name = ""
    for i, part in enumerate(cutlet_partition):
        next_gate = cursor + part
        require(cursor in gates and next_gate in gates, "Відсутні граничні ворота котлети")
        first_cutlet_day = gates[cursor] + 1
        last_cutlet_day = gates[next_gate]
        if first_cutlet_day <= target_day <= last_cutlet_day:
            cutlet_index = i
            day_in_cutlet = target_day - first_cutlet_day + 1
            canonical = cutlet_name_indices[i]
            cutlet_name = cutlet_names[canonical - 1]
            break
        cursor = next_gate
    require(cutlet_index >= 0, f"Жодна котлета не охоплює цільового дня {target_day}")
    month_id = month_weaving[offset]
    require(1 <= month_id <= len(month_name_indices), "Ідентифікатор місяця поза списком індексів назв")
    month_name_index = month_name_indices[month_id - 1]
    month_name = month_names[month_name_index - 1]
    day_in_month = sum(1 for value in month_weaving[: offset + 1] if value == month_id)
    return {
        "yearNumber": str(year_number),
        "cutletName": cutlet_name,
        "dayInCutlet": str(day_in_cutlet),
        "monthName": month_name,
        "dayInMonth": str(day_in_month),
    }

def main() -> int:
    if len(sys.argv) != 5:
        print("Запускайте командою stage37_discovery19_audit.py STRUCTURE_LOG API_FIRST_LOG API_LAST_LOG CATALOG")
        return 2
    structure_path, first_path, last_path, catalog_path = sys.argv[1:]
    structure = read_markers(structure_path)
    first_api = read_markers(first_path)
    last_api = read_markers(last_path)
    require(structure.get("YEAR_5001_STRUCTURE_RESULT") == "PASS", "Відсутній маркер PASS нативної перевірки структури")
    require(first_api.get("YEAR_5001_API_RESULT") == "PASS", "Відсутній маркер PASS нативної перевірки API першого дня")
    require(last_api.get("YEAR_5001_API_RESULT") == "PASS", "Відсутній маркер PASS нативної перевірки API останнього дня")

    year_number = int(structure["YEAR_5001_NUMBER"])
    open_index = int(structure["YEAR_5001_OPEN_INDEX"])
    close_index = int(structure["YEAR_5001_CLOSE_INDEX"])
    open_day = int(structure["YEAR_5001_OPEN_DAY"])
    close_day = int(structure["YEAR_5001_CLOSE_DAY"])
    first_day = int(structure["YEAR_5001_FIRST_DAY"])
    last_day = int(structure["YEAR_5001_LAST_DAY"])
    year_length = int(structure["YEAR_5001_YEAR_LENGTH"])
    gate_gaps = int(structure["YEAR_5001_GATE_GAPS"])
    cutlet_count = int(structure["YEAR_5001_CUTLET_COUNT"])
    month_count = int(structure["YEAR_5001_MONTH_COUNT"])

    require(year_number == 5001, "Номер року має дорівнювати 5001")
    require((open_index, close_index, open_day, close_day) ==
            (4, 14, -15053459, -15047892), "Межі року 5001 відрізняються від запису Stage36")
    require(first_day == open_day + 1 and last_day == close_day, "Хибний розрахунок крайніх днів року")
    require(year_length == close_day - open_day == 5567, "Довжина року відрізняється від запису Stage36")
    require(gate_gaps == close_index - open_index, "Хибна кількість проміжків між воротами")

    cutlet_partition = parse_ints(structure["YEAR_5001_CUTLET_PARTITION"], "розбиття на котлети")
    cutlet_name_indices = parse_ints(structure["YEAR_5001_CUTLET_NAME_INDICES"], "індекси назв котлет")
    month_lengths = parse_ints(structure["YEAR_5001_MONTH_LENGTHS"], "довжини місяців")
    month_weaving = parse_ints(structure["YEAR_5001_MONTH_WEAVING"], "плетіння місяців")
    month_name_indices = parse_ints(structure["YEAR_5001_MONTH_NAME_INDICES"], "індекси назв місяців")

    require(len(cutlet_partition) == cutlet_count == len(cutlet_name_indices), "Невідповідність довжин векторів котлет")
    require(sum(cutlet_partition) == gate_gaps and all(x > 0 for x in cutlet_partition),
            "Розбиття на котлети не охоплює проміжки між воротами належним чином")
    require(len(set(cutlet_name_indices)) == len(cutlet_name_indices), "Назви котлет повторюються")
    require(all(1 <= x <= 17 for x in cutlet_name_indices), "Індекс назви котлети поза допустимими межами")
    require(len(month_lengths) == month_count == len(month_name_indices), "Невідповідність довжин векторів місяців")
    require(all(4 <= x <= 123 for x in month_lengths), "Довжина місяця поза допустимими межами")
    require(sum(month_lengths) == year_length, "Сума довжин місяців відрізняється від довжини року")
    require(len(set(month_name_indices)) == len(month_name_indices), "Назви місяців повторюються")
    require(all(1 <= x <= 47 for x in month_name_indices), "Індекс назви місяця поза допустимими межами")
    require(len(month_weaving) == year_length, "Хибна довжина плетіння місяців")
    require(Counter(month_weaving) == Counter({i + 1: n for i, n in enumerate(month_lengths)}),
            "Хибна кількість появ місяців у плетінні")

    gates: dict[int, int] = {}
    for line in Path(structure_path).read_text(encoding="utf-8").splitlines():
        if line.startswith("GATE|"):
            parts = line.split("|")
            require(len(parts) == 3, "Хибний формат рядка GATE")
            index, day = int(parts[1]), int(parts[2])
            require(index not in gates, f"Повторений індекс воріт {index}")
            gates[index] = day
    require(sorted(gates) == list(range(open_index, close_index + 1)), "Неповний або надлишковий набір індексів воріт")
    require(all(gates[i] < gates[i + 1] for i in range(open_index, close_index)),
            "Дні воріт не утворюють строго зростаючої послідовності")
    require(gates[open_index] == open_day and gates[close_index] == close_day,
            "Крайні ворота не збігаються з межами в описі року")

    catalog = Path(catalog_path).read_text(encoding="utf-8")
    cutlet_names = catalog_array(catalog, "CUTLET_NAMES_UK")
    month_names = catalog_array(catalog, "MONTH_NAMES_UK")
    require(len(cutlet_names) == 17 and len(month_names) == 47, "Хибна кількість назв у каталозі")

    target_specs = (
        ("api-first", first_api, first_day),
        ("api-last", last_api, last_day),
    )
    compared_fields = 0
    for mode, api, target_day in target_specs:
        require(api.get("YEAR_5001_API_MODE") == mode, f"Невідповідність режиму API {mode}")
        require(int(api["YEAR_5001_API_TARGET_DAY"]) == target_day, f"Невідповідність цільового дня API для режиму {mode}")
        expected = expected_date(
            target_day,
            year_number,
            open_index,
            close_index,
            open_day,
            close_day,
            gates,
            cutlet_partition,
            cutlet_name_indices,
            month_weaving,
            month_name_indices,
            cutlet_names,
            month_names,
        )
        actual = {
            "yearNumber": api["YEAR_5001_API_ACTUAL_YEAR_NUMBER"],
            "cutletName": api["YEAR_5001_API_ACTUAL_CUTLET_NAME"],
            "dayInCutlet": api["YEAR_5001_API_ACTUAL_DAY_IN_CUTLET"],
            "monthName": api["YEAR_5001_API_ACTUAL_MONTH_NAME"],
            "dayInMonth": api["YEAR_5001_API_ACTUAL_DAY_IN_MONTH"],
        }
        require(actual == expected, f"{mode} — розбіжність API. Очікується {expected!r}, отримано {actual!r}")
        if mode == "api-first":
            require(expected["dayInCutlet"] == "1" and expected["dayInMonth"] == "1",
                    "Перший день року має бути першим днем котлети й місяця")
        print(f"STAGE_37_{mode.upper()}_DIFFERENTIAL=PASS|target={target_day}|fields=5")
        compared_fields += len(expected)

    require(compared_fields == 10, "Очікувалося рівно десять порівнянь полів")
    print("STAGE_37_STRUCTURE_ORACLE=PASS|gates=11|cutlets=" + str(cutlet_count) +
          "|months=" + str(month_count) + "|days=" + str(year_length))
    print("STAGE_37_CALENDAR_DATE_DIFFERENTIAL=PASS|targets=2|fields=10")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())