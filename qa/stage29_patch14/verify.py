"""Müstəqil tamədədi oracle; kiçik halqalar literal yoxlanılır."""
import itertools
import math
import sys
from pathlib import Path

sys.set_int_max_str_digits(0)
M = 2**127 - 1
CAP = 1_000_000


def oracle(base, n, first, step):
    k = 1
    while base**k < n:
        k += 1
    space = base**k
    initial = 1 + sum(
        ((first - 1 + j * step) % base) * base**j for j in range(k)
    )
    limit = n * (space // n)
    if initial <= limit:
        accepted, distance = initial, 0
    else:
        accepted = 1 if step > 0 else limit
        distance = ((accepted - initial) * step) % space
        assert distance > 0
        assert limit < initial <= space
        assert distance == (space - initial + 1 if step > 0 else initial - limit)
    if base != M or n in (M-1, M, M+1, M+2, 2*M, 2*M+1):
        w = initial
        steps = 0
        while w > limit:
            w = 1 + (w - 1 + step) % space
            steps += 1
            assert steps <= 140
        assert (w, steps) == (accepted, distance)
    route = "SHORT" if n <= base else "LITERAL" if distance <= CAP else "JUMP"
    return k, space, initial, limit, accepted, distance, (accepted-1) % n + 1, route


def cases():
    i = 0
    for m in range(2, 9):
        for n in range(1, min(m**3, 140)+1):
            for first, step in itertools.product(range(1, m+1), (-1, 1)):
                i += 1
                yield f"S{i}", m, n, first, step
    assert i == 7836
    for i, (n, first, step) in enumerate(itertools.product(
        (M-1, M, M+1, M+2, 2*M, 2*M+1), (1, 2, M-1, M), (-1, 1)
    ), 1):
        yield f"D{i}", M, n, first, step
    # Kompozisiya sayı daxilolma-çıxılma ilə ayrıca hesablanır.
    t = 2985 - 47*4
    composition = sum(
        (-1)**j * math.comb(47, j) * math.comb(t-120*j+46, 46)
        for j in range(min(47, t//120)+1)
    )
    sizes = [
        2**128-1, 2**128, M**2-1, M**2, M**2+1, M**3, M**3+1,
        math.perm(47, 25), math.perm(47, 26), math.perm(47, 47),
        composition, math.factorial(5640)//math.factorial(120)**47, 47**5778,
    ]
    for i, (n, first, step) in enumerate(itertools.product(
        sizes, (1, 2, M-1, M), (-1, 1)
    ), 1):
        yield f"B{i}", M, n, first, step


def main():
    raw = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    assert raw[-1] == "PATCH14_ROWS=7988"
    expected = list(cases())
    assert len(raw) == len(expected)+1 == 7989
    small_rejected = 0
    large = 0
    witness = False
    routes = {"SHORT": 0, "LITERAL": 0, "JUMP": 0}
    for line, case in zip(raw[:-1], expected):
        ident, base, n, first, step = case
        result = oracle(base, n, first, step)
        actual = line.split("\t")
        assert actual == list(map(str, (*case, *result))), ident
        k, _, _, _, _, rejected, rank, route = result
        routes[route] += 1
        small_rejected += ident.startswith("S") and rejected > 0
        large = max(large, k)
        if n == math.perm(47, 26) and first == 1 and step == -1:
            assert rejected == 3330466264504608952828161368609574092803
            assert rank == n
            witness = True
    assert small_rejected == 1404 and large == 253 and witness
    assert routes["JUMP"] > 0 and routes["LITERAL"] > 0 and routes["SHORT"] > 0
    print(f"PATCH14_ORACLE=PASS ROWS=7988 SMALL=7836 DOMAIN=48 LARGE=104 "
          f"REJECTED_SMALL={small_rejected} MAX_DIGITS={large} ROUTES={routes}")


if __name__ == "__main__":
    main()
