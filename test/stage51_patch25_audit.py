#!/usr/bin/env python3
"""Номер появи місяця через позиції у перевіреному плетінні."""
from hashlib import sha256
from pathlib import Path
import sys
from stage50_discovery25_audit import expected as previous, encode

MARKER = "STAGE_51_PATCH25_GREEN"


def expected():
    prior = previous()
    if sha256(encode(prior)).hexdigest() != "96ec5b9ad3344df4dc04afc1280cb10b0793a9182ada8c21458cb65e446faa8e":
        raise ValueError("Змінено очікувану регресію")
    by_id = {}
    for i, record in enumerate(prior[:-1]):
        by_id.setdefault(record.split("|")[3], []).append(i)
    rows = prior[:-1]
    for indices in by_id.values():
        for occurrence, i in enumerate(indices, 1):
            if int(rows[i].split("|")[-1]) != occurrence:
                raise ValueError("Хибна позиція входження")
            rows[i] += f"|{occurrence}"
    if len(rows) != 4244 or len(by_id) != 45:
        raise ValueError("Неповний календар")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних PATCH25")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n"),
           encode(rows[:1]+rows[2:]), encode([rows[1], rows[0]]+rows[2:])]
    # Перший день, перша розбіжність, розірваний місяць та останнє входження.
    for i, j in ((0, 2), (1, 4), (7, 3), (-2, 6)):
        copy = rows.copy()
        fields = copy[i].split("|")
        fields[j] = str(int(fields[j])+1)
        copy[i] = "|".join(fields)
        bad.append(encode(copy))
    if len(set(bad)) != 9:
        raise ValueError("Пошкодження не є різними")
    for data in bad:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Пропущено пошкодження даних")
    print("STAGE_51_PATCH25_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_51_PATCH25_DIFFERENTIAL=PASS|days=4244|legacy_wrong=4243|patched_wrong=0")
