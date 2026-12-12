#!/usr/bin/env python3
"""Точне плетіння через вставки ще не відкритих місяців і порядок закриття."""

from functools import lru_cache
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import sys

from stage48_discovery24_audit import (
    encode, expected as previous, old_word, order, row, scenarios, small_pick,
)
from structure_math20 import rank

PREVIOUS_SHA256 = "c8c6b1c246735c19f124e17c7944419d2b53585986ba3ef08db49390fb7eede3"
FROZEN_SHA256 = "a81d9073893f184236947b7eefebb8367ffc32e4820ed8ed643dc6fb267451b6"
MARKER = "STAGE_49_PATCH24_GREEN"
# Розмір родини для контрольного року має 6765 десяткових цифр.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(16000)


def factors(lengths):
    # G[j][n] рахує способи вставити ще не відкриті місяці j..m-1
    # у фіксований суфікс із n символів попередніх місяців.
    n = sum(lengths)
    layers = [None]*len(lengths) + [[1]*(n+1)]
    for j in reversed(range(len(lengths))):
        k = lengths[j]
        n -= k
        right = layers[j+1]
        total = 0
        coefficient = 1
        left = []
        for p in range(n+1):
            # За першою появою нового місяця залишаються p давніх символів.
            # Останній символ має закрити новий місяць. Решта k-2 копій
            # мають C(p+k-2, k-2) розміщень серед p давніх символів.
            total += coefficient * right[p+k-1]
            left.append(total)
            coefficient = coefficient * (p+k-1) // (p+1)
        layers[j] = left
    return layers


def wide_pick(lengths, first, step):
    if not lengths or min(lengths) < 2:
        raise ValueError("Для моделі потрібні окремі перша й остання появи")
    layers = factors(lengths)
    total = layers[0][0]
    wanted = rank((first, step), total)
    remaining = wanted
    opened = n = 0
    active = []
    base = 1
    word = []
    for _ in range(sum(lengths)):
        # B задає число слів лише з активних місяців з упорядкованим
        # закриттям. Для залишків r і їх префіксних сум P воно дорівнює
        # добутку C(P_i-1,r_i-1). Вставки дають спільний множник G.
        scale = layers[opened][n-1] if n else 0
        if remaining > base*scale:
            remaining -= base*scale
            qty = lengths[opened]-1
            opened += 1
            base *= comb(n+qty-1, qty-1)
            n += qty
            active.append((opened, qty))
            word.append(opened)
            continue

        target = (remaining-1)//scale+1
        hi = base
        p = n
        for i in reversed(range(len(active))):
            month, qty = active[i]
            # З p-1 місць до закриття поточного місяця p-qty належать
            # попереднім. Тому lo є числом слів, що починаються меншим ID.
            lo = hi*(p-qty)//(p-1) if p > 1 else 0
            if target > lo:
                word.append(month)
                remaining -= lo*scale
                base = hi-lo
                n -= 1
                if qty == 1:
                    del active[i]
                else:
                    active[i] = (month, qty-1)
                break
            p -= qty
            hi = lo
        else:
            raise ValueError("Невизначений блок лексикографічного порядку")
    if (base != 1 or remaining != 1 or active or opened != len(lengths)
            or n != 0 or order(lengths, word) != (1, 1)):
        raise ValueError("Некоректний кінцевий стан плетіння")
    return total, wanted, tuple(word)


@lru_cache(maxsize=1)
def real_weaving():
    """Повертає довжини, початок, крок, розмір родини, ранг від 1 та слово."""
    lengths, first, step = tuple(scenarios())[-1]
    root, position, word = wide_pick(lengths, first, step)
    frozen = Path(__file__).with_name("weaving_production_reference.json").read_bytes()
    if sha256(frozen).hexdigest() != FROZEN_SHA256:
        raise ValueError("Змінено контрольний файл незалежних обчислень")
    ref = json.loads(frozen)
    binary = root.to_bytes((root.bit_length()+7)//8, "big")
    rank0 = str(position-1).encode("ascii")
    csv = ",".join(map(str, word)).encode("ascii")
    if (tuple(ref["month_lengths"]) != lengths or ref["root_bits"] != root.bit_length()
            or sha256(binary).hexdigest() != ref["root_sha256"]
            or sha256(rank0).hexdigest() != ref["selected_rank0_sha256"]
            or sha256(csv).hexdigest() != ref["selected_word_sha256"]):
        raise ValueError("Реальне плетіння не збігається з незалежними контрольними сумами")
    return lengths, first, step, root, position, word


def expected():
    prior = previous()
    if len(prior) != 28 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Змінився еталон DISCOVERY24")
    rows = prior[:-1]
    for i, args in enumerate(scenarios(), 1):
        if i <= 6:
            result = wide_pick(*args)
            if result != small_pick(*args):
                raise ValueError("Дві моделі не узгоджуються для малого входу")
            size, position, word = result
        else:
            lengths, first, step, size, position, word = real_weaving()
            if (lengths, first, step) != args:
                raise ValueError("Змінився реальний запит")
        if old_word(*args) == word:
            raise ValueError("Неочікуваний збіг для регресійного входу")
        rows.append(row("PATCH", i, size, position, 0, *word))
    control = ((4,), 1, 1)
    _, _, word = wide_pick(*control)
    if old_word(*control) != word or word != (1, 1, 1, 1):
        raise ValueError("Не відтворено точний збіг")
    return rows + [row("CONTROL", 1, *word), MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних PATCH24")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    for i, j in ((27, 4), (28, 5), (-3, 2), (-3, 3), (-3, -1), (-2, 1)):
        copy = rows.copy()
        fields = copy[i].split("|")
        fields[j] = str(int(fields[j]) ^ 1)
        copy[i] = row(*fields)
        bad.append(encode(copy))
    if len(set(bad)) != 9:
        raise ValueError("Пошкодження не є різними")
    for data in bad:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Пропущено пошкодження даних")
    print("STAGE_49_PATCH24_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_49_PATCH24_DIFFERENTIAL=PASS|small=6|days=4244|bypass=7|equal=1")
