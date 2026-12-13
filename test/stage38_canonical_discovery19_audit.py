#!/usr/bin/env python3
"""Незалежна перевірка записів про колізії кешу за номером року."""
import sys
from pathlib import Path

F = -15055671
ORDER = [("X","A"),("X","A"),("X","B"),("X","C"),("X","D"),("X","D"),
         ("Y","B"),("Y","A"),("Y","B")]
CONTEXTS = {"A": (F,5000), "B": (F+12000,5000), "C": (F-12000,5000), "D": (F,5001)}
MARKER = "STAGE_38_DISCOVERY19_EXPECTED_RED"

def check(condition, message):
    if not condition:
        raise ValueError(message)

def audit(lines):
    check(len(lines) == 18 and lines[-1] == MARKER, "Неповний або зайвий журнал")
    expected = {}
    for n, name in enumerate(CONTEXTS):
        oracle = lines[2*n].split("|")
        actual = lines[2*n+1].split("|")
        check(len(oracle) == len(actual) == 8 and oracle[:2] == ["ORACLE",name]
              and actual[:2] == ["ACTUAL",name] and oracle[2:] == actual[2:],
              "Розбіжність незалежного еталона і попереднього маршруту")
        value = tuple(map(int, oracle[2:]))
        day, number, oi, ci, od, cd = value
        check((day, number) == CONTEXTS[name] and ci-oi >= 6 and 252 <= cd-od <= 5778,
              "Неприпустимий контекст або інтервал")
        if name != "D":
            check(od < day <= cd, "Рік 5000 не містить дня дії")
        expected[name] = value
    a,b,c,d = (expected[x] for x in "ABCD")
    check(c[5] < a[4] and a[5] < b[4], "Інтервали не розділені")
    check(d[2] == a[3] and d[4] == a[5], "Наступний рік не суміжний")
    cache = {}
    misses = hits = wrongs = 0
    for n,(bucket,name) in enumerate(ORDER,1):
        wanted = expected[name]
        key = (bucket,wanted[1])
        hit = key in cache
        cached = cache.setdefault(key,wanted)
        wrong = cached != wanted
        want = ["LOOKUP",str(n),bucket,name,str(int(hit)),*map(str,cached),str(int(wrong))]
        check(lines[7+n].split("|") == want, "Неправильний запис влучення або колізії")
        misses += not hit
        hits += hit
        wrongs += wrong
    check((misses,hits,wrongs) == (3,6,3), "Не доведено три колізії")
    return misses,hits,wrongs

def selftest():
    # Штучні дані призначені лише для перевірки аудитора та не підтверджують нативного результату.
    values = {"A": (F,5000,-4,4,F-1000,F+1000),
              "B": (F+12000,5000,20,28,F+11000,F+13000),
              "C": (F-12000,5000,-28,-20,F-13000,F-11000),
              "D": (F,5001,4,12,F+1000,F+3000)}
    rows = []
    for name,value in values.items():
        for prefix in ("ORACLE","ACTUAL"):
            rows.append("|".join([prefix,name,*map(str,value)]))
    cache = {}
    for n,(bucket,name) in enumerate(ORDER,1):
        wanted = values[name]
        key = (bucket,wanted[1])
        hit = key in cache
        cached = cache.setdefault(key,wanted)
        rows.append("|".join(["LOOKUP",str(n),bucket,name,str(int(hit)),
                             *map(str,cached),str(int(cached!=wanted))]))
    rows.append(MARKER)
    check(audit(rows) == (3,6,3), "Самотест: коректний зразок відхилено")
    mutations = [rows[:-1], rows+["EXTRA"], rows[:1]+[rows[1].replace("5000","5001")]+rows[2:]]
    for i in (8,9,10,11,12,16):
        corrupt = rows.copy()
        tokens = corrupt[i].split("|")
        tokens[-1] = str(1-int(tokens[-1]))
        corrupt[i] = "|".join(tokens)
        mutations.append(corrupt)
    rejected = 0
    for corrupt in mutations:
        try:
            audit(corrupt)
        except (ValueError, IndexError, KeyError):
            rejected += 1
    check(rejected == len(mutations) == 9,"Самотест не відхилив пошкодження")
    print("STAGE_38_DISCOVERY19_AUDITOR_SELFTEST=PASS|rejected=9")

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        selftest()
    elif len(sys.argv) == 2:
        misses,hits,wrongs = audit(Path(sys.argv[1]).read_text().splitlines())
        print(f"STAGE_38_DISCOVERY19_DIFFERENTIAL=PASS_EXPECTED_RED|baselines=4|misses={misses}|hits={hits}|wrong={wrongs}")
    else:
        raise SystemExit("Потрібен журнал або --self-test")
