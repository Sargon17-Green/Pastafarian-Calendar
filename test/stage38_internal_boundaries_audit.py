#!/usr/bin/env python3
"""Незалежне відновлення цілей і полів із замороженого знімка етапу 37."""
from bisect import bisect_left
from collections import Counter
from hashlib import sha1, sha256
from itertools import accumulate
from pathlib import Path
import gzip
import re
import sys

SNAPSHOT = "9da170e68aa7992913ec478ce9bbc03e7f4d05f6df2a41f9b4090eb5ee1317c4"
CATALOG = "db904918fee34488fa5585afb9041a3f24808195"
CONTRACT = [
    (-15053404, 5001, 9, 55, 15, 1),
    (-15053387, 5001, 9, 72, 41, 2),
    (-15051795, 5001, 9, 1664, 11, 40),
    (-15051794, 5001, 6, 1, 45, 34),
    (-15048629, 5001, 17, 420, 18, 107),
    (-15048628, 5001, 16, 1, 25, 104),
    (-15048125, 5001, 16, 504, 41, 123),
    (-15047902, 5001, 16, 727, 15, 114),
]

def require(ok, message):
    if not ok:
        raise SystemExit("STAGE_38_AUDIT_FAIL=" + message)

def names(text, key, count):
    match = re.search(r"\bconst\s+" + re.escape(key) +
                      r"\s*:[^\n]*=\s*\[(.*?)\];", text, re.S)
    require(match is not None, "Відсутній каталог " + key)
    values = re.findall(r'"([^"\n]*)"', match.group(1))
    require(len(values) == count and len(set(values)) == count and all(values),
            "Некоректний каталог " + key)
    return values

def oracle(snapshot, catalog):
    raw = gzip.decompress(Path(snapshot).read_bytes())
    require(sha256(raw).hexdigest() == SNAPSHOT, "SHA256 знімка")
    data = Path(catalog).read_bytes()
    require(sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
            == CATALOG, "Git SHA каталогу")
    cat = data.decode("utf-8")
    cuts = names(cat, "CUTLET_NAMES_UK", 17)
    months = names(cat, "MONTH_NAMES_UK", 47)
    markers, gates = {}, {}
    prefix = "YEAR_5001_"
    for line in raw.decode("utf-8").splitlines():
        if line.startswith("GATE|"):
            tag, idx, day = line.split("|")
            i, d = int(idx), int(day)
            require(i not in gates, "Повторені ворота")
            gates[i] = d
        elif line.startswith(prefix) and "=" in line:
            key, value = line[len(prefix):].split("=", 1)
            require(key not in markers, "Повторене поле " + key)
            markers[key] = value
        else:
            require(line == "YEAR_5001_STRUCTURE_BEGIN", "Невідомий рядок знімка")
    scalars = {"NUMBER": 5001, "OPEN_INDEX": 4, "CLOSE_INDEX": 14,
               "OPEN_DAY": -15053459, "CLOSE_DAY": -15047892,
               "FIRST_DAY": -15053458, "LAST_DAY": -15047892,
               "YEAR_LENGTH": 5567, "GATE_GAPS": 10, "CUTLET_COUNT": 8,
               "MONTH_COUNT": 46, "STRUCTURE_FAILURES": 0}
    require(all(int(markers[k]) == v for k, v in scalars.items()),
            "Метадані знімка")
    require(markers["STRUCTURE_RESULT"] == "PASS", "Не прийнятий знімок")
    vector_keys = {"CUTLET_PARTITION", "CUTLET_NAME_INDICES", "MONTH_LENGTHS",
                   "MONTH_WEAVING", "MONTH_NAME_INDICES"}
    require(set(markers) == set(scalars) | vector_keys |
            {"STRUCTURE_SECONDS", "STRUCTURE_CHECKS", "STRUCTURE_RESULT"},
            "Невідомі або відсутні поля знімка")
    v = {key: list(map(int, markers[key].split(","))) for key in vector_keys}
    op, close = scalars["OPEN_DAY"], scalars["CLOSE_DAY"]
    require(sorted(gates) == list(range(4, 15)) and
            gates[4] == op and gates[14] == close and
            all(gates[i] < gates[i + 1] for i in range(4, 14)),
            "Послідовність воріт")
    partition, ci = v["CUTLET_PARTITION"], v["CUTLET_NAME_INDICES"]
    lengths, weaving, mi = v["MONTH_LENGTHS"], v["MONTH_WEAVING"], v["MONTH_NAME_INDICES"]
    require(len(partition) == len(ci) == 8 and min(partition) > 0 and
            sum(partition) == 10 and len(set(ci)) == 8 and
            all(1 <= i <= 17 for i in ci), "Розбиття котлет")
    require(len(lengths) == len(mi) == 46 and
            all(4 <= n <= 123 for n in lengths) and
            len(set(mi)) == 46 and all(1 <= i <= 47 for i in mi) and
            sum(lengths) == len(weaving) == close - op == 5567 and
            Counter(weaving) == Counter(dict(enumerate(lengths, 1))),
            "Місяці та кратності")
    bounds = [gates[4 + i] for i in accumulate(partition)]
    short = min(range(1, 47), key=lambda i: (lengths[i-1], i))
    long = min(range(1, 47), key=lambda i: (-lengths[i-1], i))
    require((short, lengths[short-1], long, lengths[long-1]) == (36, 114, 1, 123),
            "Вибір короткого й довгого місяців")
    positions = {i: [] for i in range(1, 47)}
    for day, local in enumerate(weaving, op + 1):
        positions[local].append(day)
    sp, lp = positions[short], positions[long]
    require(lp[1] > lp[0] + 1, "Друге входження не відділене проміжком")
    targets = sorted([bounds[0], bounds[0]+1, bounds[-2], bounds[-2]+1,
                      sp[0], sp[-1], lp[-1], lp[1]])
    require(len(set(targets)) == 8 and all(op+1 < d < close for d in targets),
            "Вісім різних внутрішніх цілей")
    rows = []
    for d in targets:
        k = bisect_left(bounds, d)
        mid = weaving[d-op-1]
        rows.append((d, 5001, ci[k], d-([op]+bounds)[k],
                     mi[mid-1], bisect_left(positions[mid], d)+1))
    require(rows == CONTRACT, "Результат незалежного вибору не збігається з контрактом")
    return {d: (str(y), cuts[c-1], str(cd), months[m-1], str(md))
            for d,y,c,cd,m,md in rows}

def main():
    require(len(sys.argv) in (4, 5), "Аргументи: plan|audit ЗНІМОК КАТАЛОГ [ДОКАЗИ]")
    mode, snapshot, catalog = sys.argv[1:4]
    expected = oracle(snapshot, catalog)
    if mode == "plan":
        require(len(sys.argv) == 4, "Аргументи плану")
        print(*expected, sep="\n")
        return
    require(mode == "audit" and len(sys.argv) == 5, "Аргументи аудиту")
    out = Path(sys.argv[4])
    paths = sorted(out.glob("api-*.log"))
    require({p.name for p in paths} == {f"api-{d}.log" for d in expected},
            "Відсутні або зайві журнали цілей")
    seen = set()
    for p in paths:
        lines = p.read_text(encoding="utf-8").splitlines()
        require(len(lines) == 2 and lines[1] == "STAGE_38_API=PASS",
                "Хибний нативний протокол для " + p.name)
        fields = lines[0].split("|")
        require(len(fields) == 7 and fields[0] == "DATE", "Невідомі поля нативного виводу")
        d = int(fields[1])
        require(d in expected and d not in seen and p.name == f"api-{d}.log",
                "Невідома, повторена або неправильно названа дата")
        require(tuple(fields[2:]) == expected[d],
                f"Розбіжність {d}: {tuple(fields[2:])!r} != {expected[d]!r}")
        seen.add(d)
        print(f"STAGE_38_TARGET=PASS|{d}|fields=5")
    require(seen == set(expected), "Неповне покриття")
    print("STAGE_38_CALENDAR_DATE_DIFFERENTIAL=PASS|targets=8|fields=40")

if __name__ == "__main__":
    main()
