"""Остаточне порівняння повного журналу й окремих доказів далеких років."""

import sys
from hashlib import sha256
from pathlib import Path
from stage54_integration_audit import catalogs, date_fields, encode, FOUNDATION as F
from stage55_far import dates, YEAR_SHA256

MARKER = "STAGE_55_AUDIT_GREEN"
TARGETS = [(F,F), (F,-15057703), (F,-15053458), (F+1,F-1), (F-1,F+1),
           (F,F-1), (F,F+1), (F,-15057702), (F,-15053459), (F,-15057704), (F,-15047892)]


def date_line(number, c, t):
    return "|".join(map(str, ("DATE", number, c, t, *date_fields(c,t))))


def expected():
    rows = ["PRIMITIVES|PASS", "STRUCTURE|PASS"]
    rows += [date_line(i,c,t) for i,(c,t) in enumerate(TARGETS,1)]
    rows.append("RELIABILITY|PASS")
    for kind, labels in zip(("CUTLET","MONTH"), catalogs()):
        rows.extend(f"{kind}|{i}|{name}" for i,name in enumerate(labels,1))
        if tuple(sorted(labels)) == labels:
            raise ValueError("Тест порядку не відрізняє сортування за назвою")
    rows.append(date_line(99,F,F))
    rows += dates().decode().splitlines()
    if len(rows) != 82:
        raise ValueError("Неповний журнал")
    return rows + [MARKER]


def match(got, want):
    if got != want:
        raise ValueError("Розбіжність незалежного журналу")


def selftest(rows, data):
    damaged = [data+b"\n", encode(rows[:-1]), data.replace(b"\n",b"\r\n")]
    for i in (0,3,13,14,78,81):
        damaged.append(encode(rows[:i]+[rows[i]+"!"]+rows[i+1:]))
    if len(set(damaged)) != 9:
        raise ValueError("Збіг спотворень")
    for blob in damaged:
        try:
            match(blob, data)
        except ValueError:
            continue
        raise ValueError("Аудитор прийняв спотворений журнал")
    print("STAGE_55_AUDIT_AUDITOR_SELFTEST=PASS|rejected=9")


def check_evidence(folder):
    walk = (folder/"walk.log").read_bytes()
    match(walk, (folder/"expected-years.log").read_bytes())
    if sha256(walk).hexdigest() != YEAR_SHA256 or len(walk.splitlines()) != 5001:
        raise ValueError("Розбіжність переходів років")
    match((folder/"catalog-c.log").read_bytes(),(folder/"catalog-utf.log").read_bytes())
    statuses = (folder/"cases.log").read_text().splitlines()
    probes = [1,2,3,4,4,101]+[5]*20+[102,103]
    if len(statuses) != len(probes):
        raise ValueError("Не всі випробування завершено")
    for line,probe in zip(statuses,probes):
        number,code,seconds = map(int,line.split("|"))
        if number != probe or code != 0 or not 0 <= seconds <= 121:
            raise ValueError("Порушено межу окремого випробування")


if __name__ == "__main__":
    rows = expected()
    data = encode(rows)
    if sys.argv[1:] == ["--self-test"]:
        selftest(rows,data)
    elif len(sys.argv) == 2:
        log = Path(sys.argv[1])
        match(log.read_bytes(),data)
        check_evidence(log.parent)
        print("STAGE_55_AUDIT_DIFFERENTIAL=PASS|dates=15|fields=75|years=5001|names=64|locales=2")
    else:
        raise SystemExit("Потрібно задати журнал або режим самоперевірки")
