#!/usr/bin/env python3
"""Дослідження DISCOVERY03 щодо розрідженого прямого стану й алгебраїчного спряженого зворотного переходу поза виробничим кодом Chapel.

Одновимірний прямий перехід оптимізовано за допомогою розріджених інтервальних станів\nі точної біноміальної рекуренції. Транспонований перехід використовує пряму формулу для одного проміжку\nабо таку саму точну рекуренцію. Для скінченних
перевірок використовуємо незалежний еталон повного перебору часткового порядку появ.
Обмежена проба медіанного префікса з 6 символів не підтверджує результату PASS для ранжування цілого року.
"""
from collections import Counter
from itertools import accumulate, chain, islice, product, repeat
from operator import mul
from time import monotonic
from resource import getrusage, RUSAGE_SELF
from hashlib import sha256

from weaving_prefix_batch import extend_spec
from weaving_prefix_transfer import weight, count_prefix


from dataclasses import dataclass
from functools import lru_cache
from math import comb

@dataclass(frozen=True)
class SparseVector:
    offset: int
    values: tuple

    def total(self):
        return sum(self.values)

    def prefix(self, index):
        upto = min(len(self.values), index - self.offset + 1)
        return sum(self.values[:upto]) if upto > 0 else 0

    def dot(self, dense):
        return sum(value * dense[self.offset + t]
                   for t, value in enumerate(self.values))


@lru_cache(maxsize=96)
def free_gap_coefficients(n, k):
    """Точні C(k+d-2,d) для 1<=d<=n повторно використовуємо при кожному переході префікса.

    Коефіцієнт для d=0 дорівнює одиниці. При k=1 додатні відстані
    неможливі. Обмеження кешу не залежить від довжини префікса.
    """
    if k < 2:
        return (1,) + (0,) * n
    values = [1]
    value = 1
    for distance in range(1, n + 1):
        value = value * (k + distance - 2) // distance
        values.append(value)
    return tuple(values)


def sparse_transfer(previous, n, k, spec):
    """Точний перехід для одного допустимого проміжку чи неперервного інтервалу суфікса."""
    q, fixed_sum, first_fixed, tail = spec
    if q > n:
        return SparseVector(0, ())
    if fixed_sum or tail:
        i = first_fixed if fixed_sum else q
        if i < 0 or i > n:
            return SparseVector(0, ())
        prefix = previous.prefix(i)
        coefficient = weight(i, n, k, *spec) if prefix else 0
        return SparseVector(i+1, (prefix * coefficient,)) if coefficient else SparseVector(0, ())
    first = max(0, q)
    if first > n:
        return SparseVector(0, ())
    # Обчислюємо ті самі накопичені префікси й точні поелементні добутки
    # за допомогою циклів itertools/operator на рівні C у CPython. Ця зміна стосується
    # лише дослідницького коду й зберігає повноту, точність і схему динамічного програмування.
    # При i=first префікс охоплює previous[first], а подальші прирости дорівнюють
    # точно previous[i] або нулю поза носієм розрідженого вектора.
    width = n - first
    begin, stop = first + 1, n + 1
    overlap_begin = max(begin, previous.offset)
    overlap_stop = min(stop, previous.offset + len(previous.values))
    if overlap_begin < overlap_stop:
        updates = chain(
            repeat(0, overlap_begin - begin),
            islice(previous.values, overlap_begin - previous.offset,
                   overlap_stop - previous.offset),
            repeat(0, stop - overlap_stop))
    else:
        updates = repeat(0, width)
    # Обернений рядок коефіцієнтів містить C(k+n-i-2,n-i) для i=first..n.
    coefficients = free_gap_coefficients(n, k)
    out = list(map(mul,
                   accumulate(updates, initial=previous.prefix(first)),
                   reversed(coefficients[:width + 1])))
    start = first+1
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        return SparseVector(0, ())
    right = len(out)
    while right > left and out[right-1] == 0:
        right -= 1
    return SparseVector(start+left, tuple(out[left:right]))



def _reference_free_gap_transfer(previous, n, k, spec):
    """Невекторизована початкова рекуренція до оптимізації лише для парної перевірки продуктивності.

    Навмисно зберігаємо початковий цикл Python для точного порівняння
    незалежно від нової реалізації accumulate/map. Цей цикл не є новим
    еталоном часткового порядку появ і не використовується виробничим алгоритмом.
    """
    q, fixed_sum, _, tail = spec
    if fixed_sum or tail:
        raise ValueError("Еталон вільного проміжку потребує нульових fixed_sum і tail")
    first = max(0, q)
    if first > n:
        return SparseVector(0, ())
    prefix = previous.prefix(first)
    coefficients = free_gap_coefficients(n, k)
    out = []
    for i in range(first, n + 1):
        if i > first and previous.offset <= i < previous.offset + len(previous.values):
            prefix += previous.values[i - previous.offset]
        out.append(prefix * coefficients[n - i])
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        return SparseVector(0, ())
    right = len(out)
    while right > left and out[right - 1] == 0:
        right -= 1
    return SparseVector(first + 1 + left, tuple(out[left:right]))


def _support_pruned_free_gap_transfer(previous, n, k, spec):
    """Точне дослідницьке ядро вільного проміжку з пропуском гарантовано нульового початкового префікса.

    Для i < previous.offset значення previous.prefix(i) тотожно нульове навіть
    за знакових вхідних даних. Початок з max(q, 0, previous.offset) усуває лише
    доведено нульові вихідні позиції. Ця додаткова діагностика не змінює
    sparse_transfer() чи реалізації на Chapel.
    """
    q, fixed_sum, _, tail = spec
    if fixed_sum or tail:
        raise ValueError("Діагностика з обмеженням за носієм потребує вільного проміжку")
    first = max(0, q)
    if first > n or not previous.values:
        return SparseVector(0, ())
    first = max(first, previous.offset)
    if first > n:
        return SparseVector(0, ())
    width = n - first
    begin, stop = first + 1, n + 1
    overlap_begin = max(begin, previous.offset)
    overlap_stop = min(stop, previous.offset + len(previous.values))
    if overlap_begin < overlap_stop:
        updates = chain(
            repeat(0, overlap_begin - begin),
            islice(previous.values, overlap_begin - previous.offset,
                   overlap_stop - previous.offset),
            repeat(0, stop - overlap_stop))
    else:
        updates = repeat(0, width)
    coefficients = free_gap_coefficients(n, k)
    out = list(map(mul,
                   accumulate(updates, initial=previous.prefix(first)),
                   reversed(coefficients[:width + 1])))
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        return SparseVector(0, ())
    right = len(out)
    while right > left and out[right - 1] == 0:
        right -= 1
    return SparseVector(first + 1 + left, tuple(out[left:right]))



def _windowed_free_gap_transfer(previous, n, k, spec):
    """Дослідницьке точне ядро повторюваного маршруту take.forward для вільного проміжку.

    Будуючи змінні префікси, перебираємо лише носій вхідних даних.
    Кінцева ділянка за межами носія використовує останній префікс безпосередньо,
    уникаючи повторного додавання нуля до великих цілих Python. Пропускаємо лише
    доведено нульові початкові позиції. Через можливу взаємну компенсацію знакових чисел
    внутрішні та кінцеві нульові префікси не вважаємо сталими.

    Джерело Chapel і звичайний sparse_transfer() залишаються незмінними.
    """
    q, fixed_sum, _, tail = spec
    if fixed_sum or tail:
        raise ValueError("Віконна діагностика потребує вільного проміжку")
    first = max(0, q)
    if first > n or not previous.values:
        return SparseVector(0, ())
    first = max(first, previous.offset)
    if first > n:
        return SparseVector(0, ())

    end = min(n, previous.offset + len(previous.values) - 1)
    initial = previous.prefix(first)
    if end > first:
        active = islice(previous.values, first + 1 - previous.offset,
                        end + 1 - previous.offset)
        prefixes = chain(accumulate(active, initial=initial),
                         repeat(previous.prefix(end), n - end))
    else:
        prefixes = repeat(initial, n - first + 1)

    width = n - first
    row = free_gap_coefficients(n, k)
    out = list(map(mul, prefixes, reversed(row[:width + 1])))
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        return SparseVector(0, ())
    right = len(out)
    while right > left and out[right - 1] == 0:
        right -= 1
    return SparseVector(first + 1 + left, tuple(out[left:right]))


def _unsliced_coeff_free_gap_transfer(previous, n, k, spec):
    """Дослідницьке ядро take.forward з обходом кешованого рядка коефіцієнтів.

    Уникаємо виділення зрізу вказівників coefficients[:width+1] при кожному
    переході вільного проміжку. Обходимо незмінений кешований рядок у зворотному напрямку
    й пропускаємо перші 'first' елементів. Коефіцієнт для i дорівнює точно row[n-i].
    Арифметика префіксів і компенсація знакових чисел залишаються незмінними.
    Обмежений експеримент не змінює виробничого коду Chapel.
    """
    q, fixed_sum, _, tail = spec
    if fixed_sum or tail:
        raise ValueError("Діагностика без зрізів потребує вільного проміжку")
    first = max(0, q)
    if first > n:
        return SparseVector(0, ())
    width = n - first
    begin, stop = first + 1, n + 1
    overlap_begin = max(begin, previous.offset)
    overlap_stop = min(stop, previous.offset + len(previous.values))
    if overlap_begin < overlap_stop:
        updates = chain(repeat(0, overlap_begin - begin),
                        islice(previous.values,
                               overlap_begin - previous.offset,
                               overlap_stop - previous.offset),
                        repeat(0, stop - overlap_stop))
    else:
        updates = repeat(0, width)
    coefficients = islice(reversed(free_gap_coefficients(n, k)), first, None)
    out = list(map(mul, accumulate(updates,
                                   initial=previous.prefix(first)),
                   coefficients))
    assert len(out) == width + 1
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        return SparseVector(0, ())
    right = len(out)
    while right > left and out[right - 1] == 0:
        right -= 1
    return SparseVector(first + 1 + left, tuple(out[left:right]))



def _phased_free_gap_transfer(previous, n, k, spec):
    """Дослідницька поетапна модель для розподілу витрат на перехід.

    Відокремлення побудови префікса від множення великих цілих змінює
    послідовність виділення пам’яті. Час етапів має лише діагностичне значення й не визначає
    відсотків часу об’єднаного виробничого ядра. Не вибирати для Chapel.
    Результат побітно збігається зі sparse_transfer для всіх знакових
    даних, включно з компенсацією, k=1, порожнім носієм і q>n.
    """
    q, fixed_sum, _, tail = spec
    if fixed_sum or tail:
        raise ValueError("Поетапна діагностика потребує вільного проміжку")
    started = monotonic()
    first = max(0, q)
    if first > n:
        ended = monotonic()
        return SparseVector(0, ()), {
            "prepare": ended - started, "prefix": 0.0,
            "multiply": 0.0, "trim": 0.0,
            "total": ended - started, "cells": 0,
            "flat_tail_cells": 0}
    width = n - first
    begin, stop = first + 1, n + 1
    overlap_begin = max(begin, previous.offset)
    overlap_stop = min(stop, previous.offset + len(previous.values))
    if overlap_begin < overlap_stop:
        updates = chain(
            repeat(0, overlap_begin - begin),
            islice(previous.values, overlap_begin - previous.offset,
                   overlap_stop - previous.offset),
            repeat(0, stop - overlap_stop))
    else:
        updates = repeat(0, width)
    prepared = monotonic()
    prefixes = tuple(accumulate(updates, initial=previous.prefix(first)))
    accumulated = monotonic()
    coefficients = free_gap_coefficients(n, k)
    out = list(map(mul, prefixes, reversed(coefficients[:width + 1])))
    multiplied = monotonic()
    left = 0
    while left < len(out) and out[left] == 0:
        left += 1
    if left == len(out):
        result = SparseVector(0, ())
    else:
        right = len(out)
        while right > left and out[right - 1] == 0:
            right -= 1
        result = SparseVector(first + 1 + left, tuple(out[left:right]))
    finished = monotonic()
    assert len(prefixes) == len(out) == width + 1
    return result, {
        "prepare": prepared - started,
        "prefix": accumulated - prepared,
        "multiply": multiplied - accumulated,
        "trim": finished - multiplied,
        "total": finished - started,
        "cells": width + 1,
        "flat_tail_cells": max(
            0, n - max(first, previous.offset + len(previous.values) - 1))
    }


def sparse_transpose(after, n, k, spec):
    """Точне T^t за прямою формулою для рядків з одним проміжком і рекурентно для решти."""
    q, fixed_sum, first_fixed, tail = spec
    if q > n:
        return [0] * (n+1)
    if fixed_sum or tail:
        i = first_fixed if fixed_sum else q
        if i < 0 or i > n:
            return [0] * (n+1)
        coefficient = weight(i,n,k,*spec)
        value = after[i+1] * coefficient
        return [value] * (i+1) + [0] * (n-i)
    result = [0] * (n+1)
    acc = after[n+1]
    result[n] = acc
    coefficient = 0
    for distance in range(1, n-q+1):
        if k >= 2:
            coefficient = k-1 if distance == 1 else coefficient * (k+distance-2) // distance
        i = n-distance
        if after[i+1] and coefficient:
            acc += after[i+1] * coefficient
        result[i] = acc
    if q > 0:
        result[:min(q,n+1)] = [acc]*min(q,n+1)
    return result


class SparseDualWeaving:
    def __init__(self, lengths, observe_transfers=False):
        if not lengths or any(type(x) is not int or x < 1 for x in lengths):
            raise ValueError("Потрібні додатні цілі довжини")
        self.lengths = tuple(lengths)
        self.m = len(lengths)
        self.n = sum(lengths)
        # Вимірювання за запитом зі збереженням арифметики й переходів стану.
        self.observe_transfers = bool(observe_transfers)
        self.transfer_metrics = {
            phase: {
                "calls": 0, "seconds": 0.0, "free_interval_cells": 0,
                "fixed_calls": 0, "output_cells": 0,
                "per_month_seconds": [0.0] * (self.m + 1),
                "per_month_calls": [0] * (self.m + 1),
            } for phase in ("blocks", "take")
        }
        self.used = [0] * (self.m + 1)
        self.opened = self.closed = self.position = 0
        self.specs = [None, None] + [(0, 0, -1, 0)] * (self.m - 1)
        self.sizes = [0] * (self.m + 1)
        self.states = [None] * (self.m + 1)
        n = lengths[0]
        v = SparseVector(1, (1,))
        self.states[1], self.sizes[1] = v, n
        for j in range(2, self.m + 1):
            v = sparse_transfer(v, n, lengths[j-1], self.specs[j])
            n += lengths[j-1]
            self.states[j], self.sizes[j] = v, n
        self.total = v.total()
        self.cached = None
        # Перший подальший перехід для кандидата j вже обчислено у
        # blocks(). Зберігаємо цей точний стан до використання вибору в take().
        self.cached_candidate_states = None
        self.reused_candidate_transfers = 0

    def _forward(self, previous, n, k, spec, phase, month):
        """Вимірювання точного переходу без змін вхідних чи вихідних даних.

        free_interval_cells рахує відвідані вихідні позиції без підрахунку множень.
        Початкові переходи конструктора навмисно виключено.
        """
        if not self.observe_transfers:
            return sparse_transfer(previous, n, k, spec)
        started = monotonic()
        result = sparse_transfer(previous, n, k, spec)
        elapsed = monotonic() - started
        metric = self.transfer_metrics[phase]
        metric["calls"] += 1
        metric["seconds"] += elapsed
        metric["output_cells"] += len(result.values)
        metric["per_month_seconds"][month] += elapsed
        metric["per_month_calls"][month] += 1
        q, fixed_sum, first_fixed, tail = spec
        if q <= n and (fixed_sum or tail):
            metric["fixed_calls"] += 1
        elif q <= n:
            metric["free_interval_cells"] += max(0, n - max(0, q) + 1)
        return result

    def eligible(self, c):
        if not 1 <= c <= self.m:
            return False
        left = self.lengths[c-1] - self.used[c]
        return (left > 0 and c <= self.opened + 1
                and (left != 1 or c == self.closed + 1))

    @staticmethod
    def transpose(after,n,k,spec):
        return sparse_transpose(after,n,k,spec)

    def blocks(self):
        if self.cached is not None:
            return self.cached
        # Для обмеження пам’яті послідовно передаємо спряжені вектори у зворотному напрямку. Для місяця j
        # суфікс сприймає кандидата як попередню літеру для кожного c<j.
        adj = [1] * (self.n + 1)
        out = [0] * (self.m + 1)
        prepared = [None] * (self.m + 1)
        for j in range(self.m, 1, -1):
            if self.eligible(j):
                own = extend_spec(self.specs[j], j, j)
                v = self._forward(self.states[j-1], self.sizes[j-1],
                                  self.lengths[j-1], own, "blocks", j)
                out[j] = v.dot(adj)
                prepared[j] = v
            older = extend_spec(self.specs[j], j, 1)
            adj = self.transpose(adj, self.sizes[j-1],
                                 self.lengths[j-1], older)
        if self.eligible(1):
            out[1] = self.states[1].dot(adj)
        if sum(out) != self.total:
            raise AssertionError(("Розбиття за кандидатами", self.position))
        self.cached = tuple(out)
        self.cached_candidate_states = tuple(prepared)
        return self.cached

    def take(self, c):
        if not self.eligible(c):
            raise ValueError("Недопустимий наступний символ")
        ways = self.blocks()[c]
        if ways <= 0:
            raise ValueError("Немає допустимого продовження")
        start = max(2, c)
        prepared = (self.cached_candidate_states[c]
                    if c > 1 and self.cached_candidate_states is not None
                    else None)
        v = self.states[start-1]
        for j in range(start, self.m + 1):
            self.specs[j] = extend_spec(self.specs[j], j, c)
            if j == c and prepared is not None:
                # Той самий точний перехід від states[c-1] був потрібний для
                # розбиття за кандидатами, тому не обчислюємо його повторно в take().
                v = prepared
                self.reused_candidate_transfers += 1
            else:
                v = self._forward(v, self.sizes[j-1], self.lengths[j-1],
                                  self.specs[j], "take", j)
            self.states[j] = v
        self.used[c] += 1
        self.position += 1
        if self.used[c] == 1:
            self.opened += 1
        if self.used[c] == self.lengths[c-1]:
            self.closed += 1
        self.total = ways
        self.cached = None
        self.cached_candidate_states = None
        assert self.total == self.states[self.m].total()


def dual_unrank(lengths, rank):
    s = SparseDualWeaving(lengths)
    if type(rank) is not int or not 0 <= rank < s.total:
        raise ValueError("Хибний ранг")
    word = []
    for _ in range(s.n):
        for c, ways in enumerate(s.blocks()[1:], 1):
            if rank >= ways:
                rank -= ways
            else:
                s.take(c)
                word.append(c)
                break
        else:
            raise AssertionError("Немає продовження")
    assert rank == 0 and s.total == 1
    return tuple(word)


def dual_rank(lengths, word):
    s = SparseDualWeaving(lengths)
    if len(word) != s.n or Counter(word) != Counter(
            {i+1: k for i, k in enumerate(lengths)}):
        raise ValueError("Хибна кратність")
    rank = 0
    for c in word:
        rank += sum(s.blocks()[1:c])
        s.take(c)
    assert s.total == 1
    return rank


def test_free_gap_accumulation_differential():
    """Точне порівняння зі старим циклом для обмежених крайових, розріджених і великих цілочислових випадків.

    Незалежні щільні й транспоновані перевірки та еталон часткового порядку появ у CI
    залишаються обов’язковими. Ця порівняльна регресія не замінює самостійного
    прийняття продуктивності чи незалежного комбінаторного еталона.
    """
    checks = 0
    for n in (0, 1, 4, 17, 96, 250):
        shapes = (
            SparseVector(0, tuple((i + 3)**4 for i in range(n + 1))),
            SparseVector(n // 4, tuple((i + 1)**9 for i in range(n // 3))),
            SparseVector(n // 2, (0, 0, 7, 0, 12)),
            SparseVector(n + 2, ()),
        )
        for k in (1, 2, 7, 125):
            for q in (-1, 0, 1, n // 2, n, n + 1):
                for previous in shapes:
                    expected = SparseVector(0, ())
                    if q <= n:
                        first = max(0, q)
                        prefix = previous.prefix(first)
                        row = free_gap_coefficients(n, k)
                        values = []
                        for i in range(first, n + 1):
                            if (i > first and previous.offset <= i
                                    < previous.offset + len(previous.values)):
                                prefix += previous.values[i - previous.offset]
                            values.append(prefix * row[n - i])
                        lo = 0
                        while lo < len(values) and values[lo] == 0:
                            lo += 1
                        if lo < len(values):
                            hi = len(values)
                            while hi > lo and values[hi - 1] == 0:
                                hi -= 1
                            expected = SparseVector(first + 1 + lo,
                                                    tuple(values[lo:hi]))
                    observed = sparse_transfer(previous, n, k, (q, 0, -1, 0))
                    pruned = _support_pruned_free_gap_transfer(
                        previous, n, k, (q, 0, -1, 0))
                    assert observed == expected, (n, k, q, previous.offset)
                    assert pruned == expected, (n, k, q, previous.offset)
                    checks += 1
    assert checks == 576
    print("WEAVING_SPARSE_ACCUMULATE_DIFFERENTIAL_CHECKS=" + str(checks))
    print("WEAVING_SPARSE_ACCUMULATE_DIFFERENTIAL=PASS")
    print("WEAVING_SPARSE_SUPPORT_PRUNE_DIFFERENTIAL_CHECKS=" + str(checks))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_DIFFERENTIAL=PASS")



def test_support_prune_signed_differential():
    """Обмежена точна перевірка знаків і компенсації для дослідницького ядра вільного проміжку.

    У знакових векторах, на відміну від допустимих станів підрахунку, можлива компенсація
    до нуля всередині префікса. Відсікати можна лише математично гарантовані початкові
    нулі. Заборонено обрізати на місці компенсації, яка згодом може зникнути.
    Початковий скалярний цикл дає точне регресійне порівняння. Для комбінаторних підрахунків
    обов’язковим залишається окремий щільний еталон і перевірка часткового порядку появ.
    """
    checks = 0
    for n in (0, 1, 4, 17, 64, 127):
        vectors = (
            SparseVector(0, tuple((1 if i % 2 == 0 else -1) * (i + 1)
                                  for i in range(n + 1))),
            SparseVector(n // 3, tuple((1 if i % 2 == 0 else -1)
                                      * (i + 3)**3
                                      for i in range(max(1, n // 2)))),
            SparseVector(n // 2, (5, -5, 7, -7, 0)),
            SparseVector(n + 3, ()),
        )
        for k in (1, 2, 7, 125):
            for q in (-1, 0, 1, n // 2, n, n + 1):
                spec = (q, 0, -1, 0)
                for previous in vectors:
                    expected = _reference_free_gap_transfer(previous, n, k,
                                                            spec)
                    assert sparse_transfer(previous, n, k, spec) == expected
                    assert _support_pruned_free_gap_transfer(
                        previous, n, k, spec) == expected
                    assert _windowed_free_gap_transfer(
                        previous, n, k, spec) == expected
                    assert _unsliced_coeff_free_gap_transfer(
                        previous, n, k, spec) == expected
                    phased, phase_times = _phased_free_gap_transfer(
                        previous, n, k, spec)
                    assert phased == expected
                    assert phase_times["cells"] == max(0, n - max(0, q) + 1)
                    checks += 1
    assert checks == 576
    print("WEAVING_SPARSE_SUPPORT_PRUNE_SIGNED_CHECKS=" + str(checks))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_SIGNED_DIFFERENTIAL=PASS")
    print("WEAVING_TAKE_WINDOWED_SIGNED_CHECKS=" + str(checks))
    print("WEAVING_TAKE_WINDOWED_SIGNED_DIFFERENTIAL=PASS")
    print("WEAVING_TAKE_UNSLICED_SIGNED_CHECKS=" + str(checks))
    print("WEAVING_TAKE_UNSLICED_SIGNED_DIFFERENTIAL=PASS")
    print("WEAVING_TAKE_PHASE_SIGNED_CHECKS=" + str(checks))
    print("WEAVING_TAKE_PHASE_SIGNED_DIFFERENTIAL=PASS")


def test_finite():
    from weaving_small_exact_oracle import brute_words, poset_oracle
    cases = [p for m in range(1, 5)
             for p in product(range(1, 5), repeat=m) if sum(p) <= 8]
    cases += [(2, 2, 2, 2, 2), (2, 3, 2, 2), (3, 2, 3, 2),
              (2, 2, 3, 3), (3, 3, 2, 2), (4, 3, 2),
              (2, 4, 3), (1, 2, 1, 3), (3, 1, 2, 2)]
    cases = list(dict.fromkeys(cases))
    roundtrips = partitions = reused = unsliced_linked = 0
    for lengths in cases:
        accepted = brute_words(lengths)
        count, oracle_rank, oracle_unrank, _ = poset_oracle(lengths)
        assert SparseDualWeaving(lengths).total == count == len(accepted)
        for i, word in enumerate(accepted):
            assert dual_unrank(lengths, i) == oracle_unrank(i) == word
            assert dual_rank(lengths, word) == oracle_rank(word) == i
            roundtrips += 2
            state = SparseDualWeaving(lengths)
            for symbol in word:
                assert sum(state.blocks()) == state.total
                expected_first = (
                    sparse_transfer(
                        state.states[symbol-1], state.sizes[symbol-1],
                        state.lengths[symbol-1],
                        extend_spec(state.specs[symbol], symbol, symbol))
                    if symbol > 1 else None)
                old_hits = state.reused_candidate_transfers
                state.take(symbol)
                for month in range(max(2, symbol), state.m + 1):
                    current_spec = state.specs[month]
                    if current_spec[1] == 0 and current_spec[3] == 0:
                        actual = _unsliced_coeff_free_gap_transfer(
                            state.states[month - 1], state.sizes[month - 1],
                            state.lengths[month - 1], current_spec)
                        assert actual == state.states[month]
                        unsliced_linked += 1
                hit = state.reused_candidate_transfers - old_hits
                assert hit == (1 if symbol > 1 else 0)
                if expected_first is not None:
                    assert state.states[symbol] == expected_first
                reused += hit
                partitions += 1
    assert len(cases) == 137 and roundtrips == 1982 and partitions == 8361
    assert 0 < reused < partitions
    assert unsliced_linked > 0
    # Точне порівняння скінченних випадків. Засоби вимірювання мають зберігати всі стани.
    sample = (2, 3, 2)
    word = dual_unrank(sample, 0)
    watched = SparseDualWeaving(sample, observe_transfers=True)
    control = SparseDualWeaving(sample)
    for symbol in word:
        assert watched.blocks() == control.blocks()
        watched.take(symbol)
        control.take(symbol)
        assert watched.states == control.states
    assert watched.reused_candidate_transfers == control.reused_candidate_transfers
    for phase in ("blocks", "take"):
        metric = watched.transfer_metrics[phase]
        assert metric["calls"] > 0 and metric["seconds"] >= 0.0
        assert sum(metric["per_month_calls"]) == metric["calls"]
    test_free_gap_accumulation_differential()
    test_support_prune_signed_differential()
    print("WEAVING_SPARSE_OBSERVABILITY_SMOKE=PASS")
    print("WEAVING_SPARSE_FINITE_REUSED_TRANSFERS=" + str(reused))
    print("WEAVING_SPARSE_FINITE_CASES=137")
    print("WEAVING_SPARSE_FINITE_RANK_ROUNDTRIPS=1982")
    print("WEAVING_SPARSE_FINITE_PARTITIONS=8361")
    print("WEAVING_SPARSE_FINITE_RESULT=PASS")
    print("WEAVING_TAKE_UNSLICED_ORACLE_LINKED_CHECKS=" +
          str(unsliced_linked))
    print("WEAVING_TAKE_UNSLICED_ORACLE_LINKED_RESULT=PASS")



def test_paired_hot_month_free_gap(state):
    """Порівняння двох точних ядер на одному виконавці з ідентичним станом великих цілих.

    Діагностика A/B не засвідчує прискорення між запусками чи прийняття повного
    ранжування й відновлення за медіанним рангом. Чергування ABBA зменшує дрейф.
    """
    from statistics import median

    j = state.m  # Місяць 45. Найвитратніша ділянка за незалежним спостереженням.
    previous, n = state.states[j-1], state.sizes[j-1]
    k, spec = state.lengths[j-1], state.specs[j]
    assert spec[1] == 0 and spec[3] == 0 and spec[0] <= n
    assert len(previous.values) > 0 and previous.total() > 0
    expected = _reference_free_gap_transfer(previous, n, k, spec)
    assert sparse_transfer(previous, n, k, spec) == expected

    samples = {"loop": [], "accumulate": []}
    methods = {"loop": _reference_free_gap_transfer,
               "accumulate": sparse_transfer}
    checks = 1
    # Шість вимірів на ядро з чергуванням ABBA для зменшення впливу дрейфу часу.
    for _ in range(3):
        for key in ("loop", "accumulate", "accumulate", "loop"):
            started = monotonic()
            result = methods[key](previous, n, k, spec)
            samples[key].append(monotonic() - started)
            assert result == expected
            checks += 1
    assert checks == 13
    old = median(samples["loop"])
    new = median(samples["accumulate"])
    print("WEAVING_SPARSE_HOT_MONTH_AB_MONTH=" + str(j))
    print("WEAVING_SPARSE_HOT_MONTH_AB_N=" + str(n))
    print("WEAVING_SPARSE_HOT_MONTH_AB_INPUT_CELLS=" +
          str(len(previous.values)))
    print("WEAVING_SPARSE_HOT_MONTH_AB_OUTPUT_CELLS=" +
          str(len(expected.values)))
    print("WEAVING_SPARSE_HOT_MONTH_AB_CHECKS=" + str(checks))
    print("WEAVING_SPARSE_HOT_MONTH_AB_LOOP_MEDIAN_SECONDS=" +
          format(old, ".6f"))
    print("WEAVING_SPARSE_HOT_MONTH_AB_ACCUMULATE_MEDIAN_SECONDS=" +
          format(new, ".6f"))
    print("WEAVING_SPARSE_HOT_MONTH_AB_RATIO_NEW_OVER_OLD=" +
          format(new / old, ".4f") if old else
          "WEAVING_SPARSE_HOT_MONTH_AB_RATIO_NEW_OVER_OLD=UNAVAILABLE")
    print("WEAVING_SPARSE_HOT_MONTH_AB_EQUALITY=PASS")
    # Окрема парна діагностика для варіанта з урахуванням носія
    # зі своїми обмеженнями. Зберігаємо наявні показники ABBA для loop/accumulate.
    assert _support_pruned_free_gap_transfer(previous, n, k, spec) == expected
    support_samples = {"baseline": [], "pruned": []}
    support_methods = {"baseline": sparse_transfer,
                       "pruned": _support_pruned_free_gap_transfer}
    for _ in range(3):
        for key in ("baseline", "pruned", "pruned", "baseline"):
            started = monotonic()
            observed = support_methods[key](previous, n, k, spec)
            support_samples[key].append(monotonic() - started)
            assert observed == expected
    baseline = median(support_samples["baseline"])
    pruned = median(support_samples["pruned"])
    guaranteed_zero_slots = max(0, min(n + 1,
                                      previous.offset - max(0, spec[0])))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOT_MONTH_CHECKS=13")
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOT_MONTH_ZERO_SLOTS=" +
          str(guaranteed_zero_slots))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_BASELINE_MEDIAN_SECONDS=" +
          format(baseline, ".6f"))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_MEDIAN_SECONDS=" +
          format(pruned, ".6f"))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_RATIO_NEW_OVER_BASELINE=" +
          (format(pruned / baseline, ".4f") if baseline else "UNAVAILABLE"))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOT_MONTH_EQUALITY=PASS")
    print("WEAVING_SPARSE_SUPPORT_PRUNE_PERFORMANCE_ACCEPTANCE=NOT_TESTED")
    print("WEAVING_SPARSE_HOT_MONTH_AB_PERFORMANCE_ACCEPTANCE=NOT_TESTED")



def test_support_prune_hotset(state):
    """Дослідницька точна парна перевірка п’яти місяців з виміряними значними витратами на перехід.

    Для кожного місяця проводимо три раунди ABBA з однаковим станом справжнього медіанного префікса
    з шести символів. Перевіряється рівність. Час є діагностичним показником і не засвідчує
    прийняття продуктивності для повного року або репрезентативної вибірки.
    """
    from statistics import median

    months = (39, 42, 43, 44, 45)
    assert state.m == 45
    checks = 0
    summed_baseline = summed_pruned = 0.0
    for j in months:
        previous, n = state.states[j-1], state.sizes[j-1]
        k, spec = state.lengths[j-1], state.specs[j]
        assert spec[1] == 0 and spec[3] == 0 and spec[0] <= n
        assert previous.values
        expected = _reference_free_gap_transfer(previous, n, k, spec)
        assert sparse_transfer(previous, n, k, spec) == expected
        assert _support_pruned_free_gap_transfer(previous, n, k,
                                                 spec) == expected
        checks += 1
        samples = {"baseline": [], "pruned": []}
        methods = {"baseline": sparse_transfer,
                   "pruned": _support_pruned_free_gap_transfer}
        for _ in range(3):
            for key in ("baseline", "pruned", "pruned", "baseline"):
                started = monotonic()
                observed = methods[key](previous, n, k, spec)
                samples[key].append(monotonic() - started)
                assert observed == expected
                checks += 1
        baseline = median(samples["baseline"])
        pruned = median(samples["pruned"])
        assert baseline > 0.0
        summed_baseline += baseline
        summed_pruned += pruned
        zero_slots = max(0, min(n + 1,
                                previous.offset - max(0, spec[0])))
        print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTH_" + str(j) +
              "_ZERO_SLOTS=" + str(zero_slots))
        print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTH_" + str(j) +
              "_OUTPUT_CELLS=" + str(len(expected.values)))
        print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTH_" + str(j) +
              "_BASELINE_MEDIAN_SECONDS=" + format(baseline, ".6f"))
        print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTH_" + str(j) +
              "_PRUNED_MEDIAN_SECONDS=" + format(pruned, ".6f"))
        print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTH_" + str(j) +
              "_RATIO=" + format(pruned / baseline, ".4f"))
    assert checks == 65
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_MONTHS=39,42,43,44,45")
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_CHECKS=" + str(checks))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_SUM_MEDIAN_RATIO=" +
          format(summed_pruned / summed_baseline, ".4f"))
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_EQUALITY=PASS")
    print("WEAVING_SPARSE_SUPPORT_PRUNE_HOTSET_PERFORMANCE_ACCEPTANCE=NOT_TESTED")



def test_take_windowed_hotset(state):
    """П’ять справжніх станів місяців після take. Точне парне порівняння ABBA лише для діагностики.

    Стани отримано після шести справжніх медіанних виборів з перевіркою кореня. Три раунди ABBA
    на місяць обмежують витрати на вимірювання. Ці типові вхідні дані переходів
    не охоплюють повного вимірювання прямого й зворотного ранжування 4244 символів.
    """
    from statistics import median

    months = (39, 42, 43, 44, 45)
    assert state.m == 45
    total_checks = 0
    base_sum = new_sum = 0.0
    for j in months:
        previous, n = state.states[j-1], state.sizes[j-1]
        k, spec = state.lengths[j-1], state.specs[j]
        assert spec[1] == 0 and spec[3] == 0 and spec[0] <= n
        expected = _reference_free_gap_transfer(previous, n, k, spec)
        assert sparse_transfer(previous, n, k, spec) == expected
        assert _windowed_free_gap_transfer(previous, n, k, spec) == expected
        total_checks += 1
        samples = {"base": [], "windowed": []}
        methods = {"base": sparse_transfer,
                   "windowed": _windowed_free_gap_transfer}
        for _ in range(3):
            for key in ("base", "windowed", "windowed", "base"):
                started = monotonic()
                actual = methods[key](previous, n, k, spec)
                samples[key].append(monotonic() - started)
                assert actual == expected
                total_checks += 1
        old = median(samples["base"])
        new = median(samples["windowed"])
        assert old > 0.0
        base_sum += old
        new_sum += new
        supported_end = min(n, previous.offset + len(previous.values) - 1)
        print("WEAVING_TAKE_WINDOWED_MONTH_" + str(j) +
              "_SKIPPED_ZERO_TAIL=" + str(max(0, n - supported_end)))
        print("WEAVING_TAKE_WINDOWED_MONTH_" + str(j) +
              "_BASE_SECONDS=" + format(old, ".6f"))
        print("WEAVING_TAKE_WINDOWED_MONTH_" + str(j) +
              "_NEW_SECONDS=" + format(new, ".6f"))
        print("WEAVING_TAKE_WINDOWED_MONTH_" + str(j) +
              "_RATIO=" + format(new / old, ".4f"))
    assert total_checks == 65
    print("WEAVING_TAKE_WINDOWED_HOTSET_MONTHS=39,42,43,44,45")
    print("WEAVING_TAKE_WINDOWED_HOTSET_CHECKS=" + str(total_checks))
    print("WEAVING_TAKE_WINDOWED_HOTSET_SUM_MEDIAN_RATIO=" +
          format(new_sum / base_sum, ".4f"))
    print("WEAVING_TAKE_WINDOWED_HOTSET_EQUALITY=PASS")
    print("WEAVING_TAKE_WINDOWED_FULL_PERFORMANCE_ACCEPTANCE=NOT_TESTED")


def test_take_unsliced_hotset(state):
    """Обмежене парне порівняння ABBA для справжніх станів take медіанного префікса.

    Повний скінченний еталон часткового порядку появ для ранжування й відновлення
    та знакове скалярне порівняння залишаються незалежними перевірками правильності.
    Ця перевірка охоплює лише п’ять станів переходу із загального обсягу 4244 днів.
    """
    from statistics import median

    months = (39, 42, 43, 44, 45)
    assert state.m == 45
    checks = 0
    baseline_sum = candidate_sum = 0.0
    for month in months:
        previous, n = state.states[month-1], state.sizes[month-1]
        k, spec = state.lengths[month-1], state.specs[month]
        assert spec[1] == 0 and spec[3] == 0 and spec[0] <= n
        expected = _reference_free_gap_transfer(previous, n, k, spec)
        assert sparse_transfer(previous, n, k, spec) == expected
        assert _unsliced_coeff_free_gap_transfer(
            previous, n, k, spec) == expected
        checks += 1
        times = {"baseline": [], "unsliced": []}
        functions = {"baseline": sparse_transfer,
                     "unsliced": _unsliced_coeff_free_gap_transfer}
        for _ in range(3):
            for key in ("baseline", "unsliced", "unsliced", "baseline"):
                start = monotonic()
                observed = functions[key](previous, n, k, spec)
                times[key].append(monotonic() - start)
                assert observed == expected
                checks += 1
        baseline = median(times["baseline"])
        candidate = median(times["unsliced"])
        assert baseline > 0
        baseline_sum += baseline
        candidate_sum += candidate
        print("WEAVING_TAKE_UNSLICED_MONTH_" + str(month) +
              "_BASE_SECONDS=" + format(baseline, ".6f"))
        print("WEAVING_TAKE_UNSLICED_MONTH_" + str(month) +
              "_NEW_SECONDS=" + format(candidate, ".6f"))
        print("WEAVING_TAKE_UNSLICED_MONTH_" + str(month) +
              "_RATIO=" + format(candidate / baseline, ".4f"))
    assert checks == 65
    print("WEAVING_TAKE_UNSLICED_HOTSET_MONTHS=39,42,43,44,45")
    print("WEAVING_TAKE_UNSLICED_HOTSET_CHECKS=" + str(checks))
    print("WEAVING_TAKE_UNSLICED_HOTSET_SUM_MEDIAN_RATIO=" +
          format(candidate_sum / baseline_sum, ".4f"))
    print("WEAVING_TAKE_UNSLICED_HOTSET_EQUALITY=PASS")
    print("WEAVING_TAKE_UNSLICED_FULL_PERFORMANCE_ACCEPTANCE=NOT_TESTED")



def test_take_phase_hotset(state):
    """Обмежений точний експеримент з розподілу витрат за фазами для п’яти місяців і шести вимірів на варіант.

    Парне порівняння ABBA із 65 перевірок зіставляє початковий об’єднаний перехід
    і поетапну модель. Витрати на префікс, множення й обрізання стосуються лише моделі,
    без калібрування часток початкового ядра. Прийняття для 4244 днів не засвідчено.
    """
    from statistics import median

    months = (39, 42, 43, 44, 45)
    assert state.m == 45
    checks = 0
    aggregate = {key: 0.0 for key in
                 ("baseline", "phased", "prefix", "multiply", "trim")}
    total_cells = flat_tail_cells = 0
    for month in months:
        previous, n = state.states[month-1], state.sizes[month-1]
        k, spec = state.lengths[month-1], state.specs[month]
        assert spec[1] == 0 and spec[3] == 0 and spec[0] <= n
        expected = _reference_free_gap_transfer(previous, n, k, spec)
        observed, metrics = _phased_free_gap_transfer(
            previous, n, k, spec)
        assert observed == expected == sparse_transfer(
            previous, n, k, spec)
        checks += 1
        samples = {"baseline": [], "phased": []}
        phase_samples = {key: [] for key in
                         ("prefix", "multiply", "trim")}
        for _ in range(3):
            for method in ("baseline", "phased", "phased", "baseline"):
                if method == "baseline":
                    start = monotonic()
                    actual = sparse_transfer(previous, n, k, spec)
                    duration = monotonic() - start
                else:
                    actual, details = _phased_free_gap_transfer(
                        previous, n, k, spec)
                    duration = details["total"]
                    assert (abs(
                        sum(details[key] for key in
                            ("prepare", "prefix", "multiply", "trim"))
                        - duration) < 0.000001)
                    for key in phase_samples:
                        phase_samples[key].append(details[key])
                assert actual == expected
                samples[method].append(duration)
                checks += 1
        baseline = median(samples["baseline"])
        phased = median(samples["phased"])
        assert baseline > 0.0 and phased > 0.0
        for key, value in (("baseline", baseline), ("phased", phased)):
            aggregate[key] += value
        for key in phase_samples:
            aggregate[key] += median(phase_samples[key])
        total_cells += metrics["cells"]
        flat_tail_cells += metrics["flat_tail_cells"]
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_BASE_SECONDS=" + format(baseline, ".6f"))
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_SPLIT_SECONDS=" + format(phased, ".6f"))
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_PREFIX_SECONDS=" +
              format(median(phase_samples["prefix"]), ".6f"))
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_MULTIPLY_SECONDS=" +
              format(median(phase_samples["multiply"]), ".6f"))
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_TRIM_SECONDS=" +
              format(median(phase_samples["trim"]), ".6f"))
        print("WEAVING_TAKE_PHASE_MONTH_" + str(month) +
              "_FLAT_TAIL_CELLS=" + str(metrics["flat_tail_cells"]))
    assert checks == 65
    assert total_cells > 0 and 0 <= flat_tail_cells <= total_cells
    print("WEAVING_TAKE_PHASE_HOTSET_MONTHS=39,42,43,44,45")
    print("WEAVING_TAKE_PHASE_HOTSET_CHECKS=" + str(checks))
    print("WEAVING_TAKE_PHASE_HOTSET_CELLS=" + str(total_cells))
    print("WEAVING_TAKE_PHASE_HOTSET_FLAT_TAIL_CELLS=" +
          str(flat_tail_cells))
    for key in ("baseline", "phased", "prefix", "multiply", "trim"):
        print("WEAVING_TAKE_PHASE_SUM_" + key.upper() + "_SECONDS=" +
              format(aggregate[key], ".6f"))
    print("WEAVING_TAKE_PHASE_SPLIT_OVER_BASE=" +
          format(aggregate["phased"] / aggregate["baseline"], ".4f"))
    print("WEAVING_TAKE_PHASE_HOTSET_EQUALITY=PASS")
    print("WEAVING_TAKE_PHASE_FULL_PERFORMANCE_ACCEPTANCE=NOT_TESTED")


def test_median_prefix():
    from weaving_reachability_oracle import MONTH_LENGTHS
    months = MONTH_LENGTHS
    assert len(months) == 45 and sum(months) == 4244
    started = monotonic()
    state = SparseDualWeaving(months)
    root = state.total
    assert root.bit_length() == 22470
    digest = sha256(root.to_bytes((root.bit_length()+7)//8, "big")).hexdigest()
    assert digest == "925c8a377ab6e61ed5d71f5ca7b7b5b184923308a0b7a27113bbd0085af0c5da"
    # Проба навмисно охоплює лише перші шість виборів для total//2.
    residual_rank = root // 2
    prefix = []
    for _ in range(6):
        blocks = state.blocks()
        for c in range(1, 46):
            if residual_rank >= blocks[c]:
                residual_rank -= blocks[c]
            else:
                state.take(c)
                prefix.append(c)
                break
        else:
            raise AssertionError("Немає допустимого переходу для медіанного префікса")
    assert tuple(prefix) == (1, 2, 3, 4, 5, 6)
    assert state.total == count_prefix(months, tuple(prefix))
    elapsed = monotonic() - started
    rss = getrusage(RUSAGE_SELF).ru_maxrss
    assert elapsed < 25.0 and rss < 512*1024, (elapsed, rss)
    print("WEAVING_SPARSE_FULL_MONTHS=45")
    print("WEAVING_SPARSE_FULL_DAYS=4244")
    print("WEAVING_SPARSE_MEDIAN_PREFIX_SYMBOLS=6")
    print("WEAVING_SPARSE_MEDIAN_PREFIX_SECONDS=" + format(elapsed, ".3f"))
    print("WEAVING_SPARSE_MEDIAN_PREFIX_RSS_KIB=" + str(rss))
    print("WEAVING_SPARSE_MEDIAN_PREFIX_RESULT=PASS")
    print("WEAVING_SPARSE_FULL_MEDIAN_RANK_UNRANK=NOT_TESTED")
    test_paired_hot_month_free_gap(state)
    test_support_prune_hotset(state)
    test_take_windowed_hotset(state)
    test_take_unsliced_hotset(state)
    test_take_phase_hotset(state)


if __name__ == "__main__":
    test_finite()
    test_median_prefix()
