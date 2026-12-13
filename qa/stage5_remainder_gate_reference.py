#!/usr/bin/env python3
"""ਬਾਕੀ ਵਿਧੀ ਦੀ ਜਾਂਚ ਲਈ ਪਹਿਲੇ ਚਾਰ ਰਿਣਾਤਮਕ ਕਦਮਾਂ ਦਾ ਪੂਰਨ ਅੰਕ ਹਵਾਲਾ।

ਸਿਰਫ਼ ਪਿੰਨ ਕੀਤੇ Oracle.xba ਦੀ ਗਣਨਾ ਦਾ ਸੁਤੰਤਰ ਲਾਗੂਕਰਨ।
ਕੋਈ LibreOffice ਕਾਲ ਜਾਂ ਪੜਾਅ ਦੀ ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।
"""
from hashlib import sha1, sha256
from itertools import permutations
import json
from pathlib import Path

M = 2**127 - 1
F = -15055671
ORDERS = tuple(permutations(range(6)))
PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
FROZEN = {
    "visible_input": "548b21667c1c2cd8e312854d28db50748b5d571d066e81a0f404dc560611dc43",
    "visible_output": "812984608fb236bbb6258522ae9c1aa545373f40405a47bf0453ac03fbcbd1fb",
    "drops_input": "fb16aa90f39d6787d260412a7dce223f94c3fe74c96d80dac88c5940561a6ab0",
    "drops_output": "463ac289a6fdb3cd872c2dfd957933c26508d9ea9a669bed98961f0a21e3e8f2",
}


def save(x):
    return 1 + (x - 1) % M


def stones():
    table = [(17, 29, 43, 71, 101)]
    for i in range(2, 47):
        a, b, c, d, e = table[-1]
        table.append(tuple(map(save, (a*a + 3*b + i, b*b + 5*c + a,
                                      c*c + 7*d + b, d*d + 11*e + c, e*e + 13*a + d))))
    return table


def timeline(counts, table):
    initial = []
    for k, row in enumerate(table[:7], 1):
        coeff = (1, 2*k+1, 3*k+1, 4*k+2, 4*k+4)
        x = save(sum(a*b for a, b in zip(counts, coeff, strict=True)) + sum(row))
        for g in range(1, 8):
            x = save(x*x + 3*x + row[(g-1) % 5] + g)
        initial.append(x)
    values = {1-k: x for k, x in enumerate(initial, 1)}
    for i, row in enumerate(table, 1):
        u, v, w = (values[i-j] for j in (1, 3, 7))
        x = save(sum(a*b for a, b in zip(counts, row, strict=True)) + u + 3*v + 5*w + i)
        for g in range(11):
            a, b, c, d = PRIMES[g:g+4]
            x = save(x*x + a*x + b*u + c*v + d*w + row[g % 5])
        values[i] = x
    return initial, [values[i] for i in range(1, 47)]


def initial_bowls(counts):
    a, b, c, d, e = counts
    return [save((a + b*j + c + d + e + p*p)**2 + j)
            for j, p in enumerate((17, 19, 23, 29, 31, 37), 1)]


def apply_drops(start, visible, table):
    bowls = list(start)
    for i, (drop, row) in enumerate(zip(visible, table, strict=True), 1):
        order = ORDERS[(drop-1) % 720]
        old = bowls.copy()
        for p, j in enumerate(order):
            l, r = old[order[p-1]], old[order[(p+1) % 6]]
            pour = save(drop*drop + row[p]*old[j] + (3+2*p)*i) if p < 3 else 0
            x = old[j] + 2*l + 3*r + pour + drop + row[p % 5]
            bowls[j] = save(x*x + 5*l*r + i*(p+1))
        yield tuple(bowls), order


def stir(last):
    bowls = list(last)
    for i in range(1, 13):
        old = bowls.copy()
        saved = save(sum(old) + 149*i)
        order = ORDERS[(saved-1) % 720]
        for p, j in enumerate(order):
            l, r = old[order[p-1]], old[order[(p+1) % 6]]
            x = old[j] + 3*l + 5*r + saved + i + (p+1)**2
            bowls[j] = save(x*x + 7*l*r + i)
    return bowls


def rank(first, direction):
    assert 1 <= first <= M and direction in (-1, 1)
    limit = (M // 922) * 922
    for k in range(M - limit + 1):
        x = save(first + k*direction)
        if x <= limit:
            return 1 + (x-1) % 922, k
    raise AssertionError("ਚੋਣ ਦੀ ਹੱਦ ਪਾਰ ਹੋਈ")


def encode(rows):
    return "".join("\t".join(map(str, row)) + "\t\n" for row in rows).encode("ascii")


def reference(n, table):
    assert 1 <= n <= 4
    counts = (1, 2*n, n+1, 2*n+1, 1)
    hidden, visible = timeline(counts, table)
    start = initial_bowls(counts)
    history = list(apply_drops(start, visible, table))
    assert len(history) == 46
    if n == 1:
        raw = {
            "visible_input": encode([counts, hidden, *table]),
            "visible_output": "".join(f"{v}\n" for v in visible).encode("ascii"),
            "drops_input": encode([start] + [[v, *row] for v, row in zip(visible, table, strict=True)]),
            "drops_output": encode([(*b, *(j+1 for j in order)) for b, order in history]),
        }
        assert {k: sha256(v).hexdigest() for k, v in raw.items()} == FROZEN
    last, order = history[-1]
    bowls = stir(last)
    adjacent = order[(order.index(0)+1) % 6]
    first = save((bowls[0] + 182)**2 + 179*bowls[adjacent] + 1)
    direction = 1 if save((first + 195)**2 + 193*first + 197*bowls[5]) % 2 else -1
    choice, rejected = rank(first, direction)
    return {"step": -n, "first": first, "direction": direction, "rejected": rejected,
            "rank": choice, "gap": 41 + choice}


def main():
    if not __debug__:
        raise RuntimeError("ਸਾਰੀਆਂ ਜਾਂਚਾਂ ਚਾਲੂ ਹੋਣੀਆਂ ਚਾਹੀਦੀਆਂ ਹਨ")
    src = (Path(__file__).resolve().parents[1] / "basic/Standard/Oracle.xba").read_bytes()
    assert sha1(b"blob %d\0" % len(src) + src).hexdigest() == "82dfc537453ad2b4653c4042ff63c2a115c913d0"
    assert rank(M, 1) == (1, 1) and rank(M, -1) == (922, M % 922)
    assert rank(M - M % 922, 1) == (922, 0)
    table = stones()
    gates = {0: F}
    result = []
    for n in range(1, 5):
        evidence = reference(n, table)
        assert 42 <= evidence["gap"] <= 963
        gates[-n] = gates[1-n] - evidence["gap"]
        result.append(dict(evidence, day=gates[-n]))
    a, b = gates[-3], gates[-2]
    indices = [max(i for i, day in gates.items() if day <= t) for t in (a-1, a, a+1, b)]
    assert indices == [-4, -3, -3, -2]
    print(json.dumps({"steps": result, "S5Gate(-3)": [a, b, *indices],
                      "native_invocations": 0, "stage5_accepted": False}, indent=2))


if __name__ == "__main__":
    main()
