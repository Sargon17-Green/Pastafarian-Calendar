"""PATCH14 müqaviləsindən əvvəl ailələrin ölçü və resurs sərhədləri. Təqvim çağırılmır."""
import json
from collections import Counter
from math import comb, factorial, perm

M = 2**127 - 1
MAX_DAYS = 5778
MAX_MONTHS = 47


def exact_count(days, slots):
    # (1 + z + ... + z^119)^slots çoxhədlisinin müvafiq əmsalı.
    degree = days - 4*slots
    return sum((-1)**i * comb(slots, i) * comb(degree - 120*i + slots - 1, slots - 1)
               for i in range(degree//120 + 1))


def month_counts():
    # Hər sətir yalnız əvvəlki sətirdən və 120 üzvlük sürüşən cəmdən asılıdır.
    row = [1] + [0]*MAX_DAYS
    classes = Counter()
    independent = 0
    largest = (0, 0, 0)
    for slots in range(1, MAX_MONTHS+1):
        new = [0]*(MAX_DAYS+1)
        window = 0
        for days in range(4, MAX_DAYS+1):
            window += row[days-4]
            if days >= 124:
                window -= row[days-124]
            new[days] = window
        row = new
        if slots < 3:
            continue
        for days in range(252, min(MAX_DAYS, slots*123)+1):
            n = row[days]
            assert n > 0 and n <= 120**slots < M**3
            assert n == exact_count(days, slots)
            independent += 1
            classes[1 + (n > M) + (n > M**2)] += 1
            largest = max(largest, (n, days, slots))
    assert independent == sum(min(47, d//4)-(d+122)//123+1 for d in range(252, MAX_DAYS+1))
    return dict(cases=independent, digits=dict(classes), maximum=str(largest[0]),
                maximum_bits=largest[0].bit_length(), days=largest[1], months=largest[2])


def name_counts():
    values = {k: perm(47, k) for k in range(3, 48)}
    assert all(x == factorial(47)//factorial(47-k) for k, x in values.items())
    assert values[24] <= M < values[25] <= 2**128-1 < values[26] < M*M
    # İki rəqəmli xüsusi şahid. first=1, istiqamət −1, rəqəmlər 0 və M−1.
    n = values[26]
    initial = 1 + (M-1)*M
    limit = (M*M//n)*n
    gap = initial - limit
    assert gap == (M*M % n) - M + 1 > 2**128-1
    assert limit < initial <= M*M and initial-gap == limit < initial-(gap-1)
    return dict(short=sum(x <= M for x in values.values()),
                wide=sum(x > M for x in values.values()),
                above_u128=sum(x >= 2**128 for x in values.values()),
                n25=str(values[25]), n26=str(n), first=1, step=-1,
                initial=str(initial), limit=str(limit), rejected=str(gap),
                rejected_bits=gap.bit_length())


def weave_bounds():
    # 47 ay, hər birində 122 gün. Hər ayın ilk və son gününü sabit sıraya qoyuruq.
    # Ortada qalan 120 günün bütün simvol ardıcıllıqları qanunidir.
    assert 252 <= 47*122 <= MAX_DAYS
    lower = factorial(47*120) // (factorial(120)**47)
    upper = 47**MAX_DAYS
    low_digits = high_digits = 1
    while M**low_digits < lower:
        low_digits += 1
    while M**high_digits < upper:
        high_digits += 1
    assert M**(low_digits-1) < lower <= upper <= M**high_digits
    return dict(witness_days=47*122, lower_bits=lower.bit_length(), lower_digits=low_digits,
                global_upper_bits=upper.bit_length(), global_upper_digits=high_digits)


def miniature_distances():
    # Kiçik sintetik halqalarda istiqamətli məsafənin müstəqil yoxlaması.
    # Sınaq yalnız ilk sərhədi ölçür. Təqvim dərəcəsi qaytarmır.
    cases = transitions = rejected = wraps = longest = 0
    for places, largest_base in [(2, 24), (3, 10), (4, 5)]:
        for base in range(2, largest_base+1):
            space = base**places
            for first in range(1, base+1):
                for step in (-1, 1):
                    digits = [(first-1+i*step) % base for i in range(places)]
                    initial = 1+sum(d * base**j for j, d in enumerate(digits))
                    for n in range(space//base+1, space+1):
                        limit = space//n*n
                        x, distance = initial, 0
                        while x > limit:
                            x = 1 + (x-1+step) % space
                            distance += 1
                            assert distance <= space-limit
                        marker = 1 if step > 0 else limit
                        target = initial if initial <= limit else marker
                        assert distance == ((target-initial)*step) % space
                        assert x == target
                        cases += 1
                        transitions += distance
                        rejected += distance > 0
                        wraps += distance > 0 and step > 0
                        longest = max(longest, distance)
    assert 0 < wraps < rejected < cases
    return dict(cases=cases, rejected=rejected, wraps=wraps,
                transitions=transitions, longest=longest)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Yoxlamalar aktiv olmalıdır")
    print(json.dumps(dict(months=month_counts(), names=name_counts(), weaving=weave_bounds(),
                          synthetic=miniature_distances()),
                     sort_keys=True, indent=2))
