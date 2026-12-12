"""Арифметичний еталон структури року. Працює лише з цілими числами Python."""

from itertools import permutations

M = (1 << 127) - 1
FOUNDATION = -15055671
_IDS = (1, 2, 3, 4, 5, 6)
_ORDERS = tuple(permutations(_IDS))
_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def _save(x):
    return x % M or M


def _stones():
    row = (17, 29, 43, 71, 101)
    yield row
    for i in range(2, 47):
        row = tuple(_save(x*x + p*y + z) for x, p, y, z in zip(
            row, (3, 5, 7, 11, 13), row[1:] + row[:1], (i,) + row[:-1]))
        yield row


_STONES = tuple(_stones())


def _day(d):
    return 2 * abs(d - FOUNDATION) + int(d >= FOUNDATION)


def _neighbors(order):
    return enumerate(zip(order[-1:] + order[:-1], order, order[1:] + order[:1]), 1)


def sauce(c, t):
    """Повертає шість чаш після перемішування та порядок на краплі 46."""
    a, b = _day(c), _day(t)
    d, h, sign = abs(t-c)+1, a+b, 2 + (t > c) - (t < c)
    # Від найдавнішого прихованого значення до найновішого.
    history = []
    for k in range(7, 0, -1):
        row = _STONES[k-1]
        x = _save(a + (2*k+1)*b + (3*k+1)*d + (4*k+2)*h + (4*k+4)*sign + sum(row))
        for j, stone in enumerate(row + row[:2], 1):
            x = _save(x * (x+3) + stone + j)
        history.append(x)

    bowls = {i: _save((a + i*b + d + h + sign + p*p)**2 + i)
             for i, p in enumerate((17, 19, 23, 29, 31, 37), 1)}
    for i, row in enumerate(_STONES, 1):
        last, third, seventh = history[-1], history[-3], history[-7]
        x = _save(sum(w*v for w, v in zip(row, (a, b, d, h, sign)))
                  + last + 3*third + 5*seventh + i)
        for j in range(11):
            u, v, w, z = _PRIMES[j:j+4]
            x = _save(x*(x+u) + v*last + w*third + z*seventh + row[j % 5])
        history.append(x)
        order = _ORDERS[(x-1) % 720]
        new = {}
        for pos, (lft, mid, rgt) in _neighbors(order):
            stone = row[(pos-1) % 5]
            pour = _save(x*x + stone*bowls[mid] + (2*pos+1)*i) if pos <= 3 else 0
            y = bowls[mid] + 2*bowls[lft] + 3*bowls[rgt] + pour + x + stone
            new[mid] = _save(y*y + 5*bowls[lft]*bowls[rgt] + i*pos)
        bowls = new

    # Порядок для запитів зафіксовано до першого з 12 перемішувань.
    for stir in range(1, 13):
        total = _save(sum(bowls.values()) + 149*stir)
        sequence = _ORDERS[(total-1) % 720]
        new = {}
        for pos, (lft, mid, rgt) in _neighbors(sequence):
            y = bowls[mid] + 3*bowls[lft] + 5*bowls[rgt] + total + stir + pos*pos
            new[mid] = _save(y*y + 7*bowls[lft]*bowls[rgt])
        bowls = new
    return tuple(bowls[i] for i in _IDS), order


def ask(s, bowl, seal):
    """Повертає початкову відповідь і напрямок обходу кільця."""
    values, order = s
    successor = order[(order.index(bowl)+1) % 6]
    first = _save((values[bowl-1] + seal + 181)**2 + 179*values[successor-1] + seal)
    direction = _save((first + seal + 194)**2 + 193*first + 197*values[5])
    return first, 2*(direction % 2)-1


def rank(stream, n):
    """Точний ранг від одиниці. Відхилений хвіст кільця проходимо аналітично."""
    first, step = stream
    if n < 1 or step not in (-1, 1) or not 1 <= first <= M:
        raise ValueError("Некоректна родина або потік відповідей")
    value, space = 0, 1
    digit = first-1
    while space < n or space == 1:
        value += space*digit
        space *= M
        digit = (digit+step) % M
    if value >= space - space % n:
        # Після хвоста крок +1 приводить до нуля, −1 до кінця останнього блоку.
        return 1 if step == 1 else n
    return value % n + 1
