#!/usr/bin/env python3
"""கட்டம் 42 — இரண்டு சாறுகளையும் 17 வாயில் நாட்களையும் முழு எண்களில் மீள்கணக்கிடுக.

இக்கிளையின் sql/03..14 கணிதத்திலிருந்து தனியே எழுதிய முன்கணிப்பு.
sql/test/96 இன் நாள் இணைகளும் sql/test/142,152 இன் ஆண்டு எல்லைகளுமே
நிலையான உள்ளீடுகள். SQL இயக்கமோ, வரலாற்று இயக்கப் பதிவோ அல்ல.
"""
import json
from itertools import permutations

M = 2**127 - 1
F = -15055671
# கிண்ணக் குறியீடுகள் உள்ளே 0..5; இறுதி வெளியீட்டில் 1..6.
ORDERS = tuple(permutations(range(6)))
PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def save(x):
    return (x - 1) % M + 1


def count(day):
    return 2 * abs(day - F) + (day >= F)


def sauce(c, t):
    left, right = count(c), count(t)
    distance = abs(t - c) + 1
    connection = left + right
    direction = 2 + (t > c) - (t < c)
    counts = (left, right, distance, connection, direction)
    bowls = [
        save((left + right*i + distance + connection + direction + p*p)**2 + i)
        for i, p in enumerate((17, 19, 23, 29, 31, 37), 1)
    ]

    # ஏழு மறைத் துளிகளையும் 0, −1, …, −6 என்ற இடங்களில் வைத்துப்
    # பின்னர் ஒவ்வொரு வெளித் துளிக்கும் i−1, i−3, i−7 ஐ நேரடியாகப் பெறுக.
    stones = (17, 29, 43, 71, 101)
    drops = {}
    table = []
    for i in range(1, 47):
        table.append(stones)
        if i <= 7:
            x = save(left + (2*i+1)*right + (3*i+1)*distance
                     + (4*i+2)*connection + 4*(i+1)*direction + sum(stones))
            for j in range(7):
                x = save(x*x + 3*x + stones[j % 5] + j + 1)
            drops[1-i] = x
        a, b, d, e, f = stones
        stones = tuple(map(save, (a*a + 3*b + i + 1, b*b + 5*d + a,
                                  d*d + 7*e + b, e*e + 11*f + d, f*f + 13*a + e)))

    # ஒவ்வொரு சுற்றிலும் முன்னைய ஆறு கிண்ணங்களிலிருந்து ஒரே நேரத்தில்
    # புதிய நிலை உருவாகும். வரிசை அகரவரிசைப் பட்டியலிலிருந்து தேர்வாகும்.
    for i, stones in enumerate(table, 1):
        a, b, d = (drops[i-j] for j in (1, 3, 7))
        x = save(sum(v*w for v, w in zip(stones, counts)) + a + 3*b + 5*d + i)
        for j in range(11):
            add = sum(v*w for v, w in zip(PRIMES[j:j+4], (x, a, b, d)))
            x = save(x*x + add + stones[j % 5])
        drops[i] = x
        order = ORDERS[(x-1) % 720]
        buf = [0]*6
        for j, k in enumerate(order):
            before, after = bowls[order[j-1]], bowls[order[(j+1) % 6]]
            pour = save(x*x + stones[j]*bowls[k] + (2*j+3)*i) if j < 3 else 0
            mix = bowls[k] + 2*before + 3*after + pour + x + stones[j % 5]
            buf[k] = save(mix*mix + 5*before*after + i*(j+1))
        bowls = buf

    # பன்னிரண்டு இறுதிக் கலக்கங்களுக்குப் பின்னும் 46வது துளியின்
    # வரிசையைத்தான் கேள்விக்குப் பயன்படுத்த வேண்டும்.
    for i in range(1, 13):
        s = save(sum(bowls) + 149*i)
        perm = ORDERS[(s-1) % 720]
        buf = [0]*6
        for j, k in enumerate(perm):
            before, after = bowls[perm[j-1]], bowls[perm[(j+1) % 6]]
            mix = bowls[k] + 3*before + 5*after + s + i + (j+1)**2
            buf[k] = save(mix*mix + 7*before*after)
        bowls = buf
    return bowls, [n+1 for n in order]


def gap(i):
    # கிண்ணம் 1, முத்திரை 1. தேர்வில் நிராகரிப்பு ஏற்பட்டால்
    # அதே திசையில் வளையத்தில் தொடர்க. சீரான நிகழ்தகவைக் கருதவில்லை.
    b, order = sauce(F, F+i)
    successor = order[(order.index(1)+1) % 6] - 1
    first = save((b[0]+182)**2 + 179*b[successor] + 1)
    direction = save((first+195)**2 + 193*first + 197*b[5])
    step = 1 if direction % 2 else -1
    ticket = first
    while ticket > M//922*922:
        ticket = save(ticket + step)
    return 42 + (ticket-1) % 922


def derive():
    sauces = []
    for name, c, t in (('foundation', F, F), ('offset', F-3, F+2)):
        b, order = sauce(c, t)
        sauces.append(dict(id=name, bowls=b, order=order, calculation_day=c, target_day=t))

    # அடித்தள வாயிலிலிருந்து 19 பின்னோக்கிய, 4 முன்னோக்கிய இடைவெளிகள்.
    days = {0: F}
    for i in range(1, 20):
        days[-i] = days[1-i] - gap(-i)
        if i <= 4:
            days[i] = days[i-1] + gap(i)

    years = []
    for year, lo, hi, start, end in (
        (4998, -19, -12, -15064992, -15061829),
        (5000, -4, 4, -15057703, -15053459),
    ):
        if (days[lo], days[hi]) != (start, end):
            raise ValueError(f'{year} ஆம் ஆண்டின் வாயில் எல்லைகள் பொருந்தவில்லை')
        years.append(dict(g=hi-lo, year_number=year, open_gate_index=lo,
                          gate_days=[days[j] for j in range(lo, hi+1)]))
    return dict(sauces=sauces, years=years)


if __name__ == '__main__':
    print(json.dumps(derive(), ensure_ascii=False))
