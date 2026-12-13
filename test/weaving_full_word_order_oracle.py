#!/usr/bin/env python3
"""Незалежна перевірка свідка FIFO за першими й останніми появами за лінійний час.

Дослідницька перевірка не імпортує Chapel, розріджений перехід чи GMP і не підтверджує
прийняття етапу 6. Перевіряється лише належність слова без його лексикографічного рангу.
"""
from itertools import permutations, product


def verify_fifo_word(lengths, word):
    """Відхиляє слова, у яких перші або останні появи порушують порядок місяців.

    Ця потокова перевірка порядку появ незалежна від алгоритмів переходів,
    підрахунку, ранжування й відновлення за рангом.
    """
    if not lengths or any(type(n) is not int or n < 1 for n in lengths):
        raise ValueError("Довжини місяців мають бути додатними цілими числами")
    if len(word) != sum(lengths):
        raise ValueError("Не збігається довжина слова")
    left = list(lengths)
    opened = closed = 0
    for symbol in word:
        if type(symbol) is not int or not 1 <= symbol <= len(left):
            raise ValueError("Хибний ідентифікатор місяця")
        index = symbol - 1
        if left[index] == 0:
            raise ValueError("Перевищено кратність місяця")
        if left[index] == lengths[index]:
            if symbol != opened + 1:
                raise ValueError("Порушено порядок перших появ")
            opened += 1
        if left[index] == 1:
            if symbol != closed + 1:
                raise ValueError("Порушено порядок останніх появ")
            closed += 1
        left[index] -= 1
    if any(left) or opened != len(lengths) or closed != len(lengths):
        raise ValueError("Неповний порядок появ")
    return len(word)


def test_small_exhaustive():
    # Незалежний позиційний еталон перебирає всі перестановки мультимножини
    # й порівнює індекси перших та останніх появ без підрахунку переходів динамічного програмування.
    families = [p for m in range(1, 5)
                for p in product(range(1, 4), repeat=m) if sum(p) <= 8]
    families.append((2, 2, 2, 2))
    families = tuple(dict.fromkeys(families))
    cases = accepted = rejected = 0
    for lengths in families:
        word_base = tuple(i + 1 for i, n in enumerate(lengths) for _ in range(n))
        for word in set(permutations(word_base)):
            first = [word.index(i) for i in range(1, len(lengths) + 1)]
            last = [len(word) - 1 - word[::-1].index(i)
                    for i in range(1, len(lengths) + 1)]
            expected = first == sorted(first) and last == sorted(last)
            try:
                observed = verify_fifo_word(lengths, word) == len(word)
            except ValueError:
                observed = False
            assert observed == expected, (lengths, word, observed, expected)
            accepted += observed
            rejected += not observed
            cases += 1
    # Явні перевірки форми, типу й навмисно некоректних даних.
    invalid = [((2, 2), (1, 2, 1)),
               ((2, 2), (1, 1, 2, 0)),
               ((2, 2), (1, 1, 2, 3)),
               ((2, 2), (1, 1, 1, 2)),
               ((2, 2), (2, 1, 1, 2)),
               ((2, 2), (1, 2, 2, 1)),
               ((2, 2), (True, 1, 2, 2))]
    for lengths, word in invalid:
        try:
            verify_fifo_word(lengths, word)
        except ValueError:
            pass
        else:
            raise AssertionError((lengths, word, "Помилково прийнято хибні дані"))
    assert verify_fifo_word((2, 2), (1, 2, 1, 2)) == 4
    print("WEAVING_FIFO_ORACLE_FAMILIES=" + str(len(families)))
    print("WEAVING_FIFO_ORACLE_PERMUTATIONS=" + str(cases))
    print("WEAVING_FIFO_ORACLE_ACCEPTED=" + str(accepted))
    print("WEAVING_FIFO_ORACLE_REJECTED=" + str(rejected))
    print("WEAVING_FIFO_ORACLE_ADVERSARIAL=" + str(len(invalid)))
    print("WEAVING_FIFO_ORACLE_RESULT=PASS")


if __name__ == "__main__":
    test_small_exhaustive()
