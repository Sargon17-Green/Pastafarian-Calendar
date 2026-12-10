"""Müstəqil Python tam-ədəd modeli; xam Rust sətirlərini yoxlayır."""
import itertools
import sys
from pathlib import Path

M = 2**127 - 1
ORDERS = tuple(itertools.permutations(range(1, 7)))


def save(x):
    return 1 + (x - 1) % M


def drop46(rank):
    order = ORDERS[rank - 1]
    s = (2, 3, 5, 7, 11)
    b = (11, 23, 37, 53, 71, 97)
    p = [save(rank**2 + s[j] * b[order[j]-1] + (2*j+3)*46)
         if j < 3 else 0 for j in range(6)]
    out = [0] * 6
    for j, x in enumerate(order):
        left, right = b[order[(j-1)%6]-1], b[order[(j+1)%6]-1]
        z = b[x-1] + 2*left + 3*right + p[j] + rank + s[j%5]
        out[x-1] = save(z*z + 5*left*right + 46*(j+1))
    return order, tuple(out)


def post(b, k):
    total = save(sum(b) + 149*k)
    order = ORDERS[(total - 1) % 720]
    out = [0] * 6
    for j, x in enumerate(order):
        l, r = b[order[(j-1)%6]-1], b[order[(j+1)%6]-1]
        z = b[x-1] + 3*l + 5*r + total + k + (j+1)**2
        out[x-1] = save(z*z + 7*l*r)
    return total, order, tuple(out)


def csv(v):
    return ",".join(map(str, v))


def read_records(path):
    actual = {}
    prefixed_d46 = False
    libtest_prefix = "test observed_matrix ... "
    for line in Path(path).read_text().splitlines():
        if line.startswith(libtest_prefix):
            if not line.startswith(libtest_prefix + "D46 "):
                raise ValueError("Libtest prefiksi gözlənilməz xam sətirə əlavə olunub")
            if prefixed_d46:
                raise ValueError("D46 qeydi libtest prefiksi ilə bir neçə dəfə gəlib")
            prefixed_d46 = True
            line = line[len(libtest_prefix):]
        parts = line.split()
        if not parts or parts[0] not in ("D46", "POST", "FINAL"):
            continue
        n = 3 if parts[0] == "POST" else 2
        key = tuple(parts[:n])
        if key in actual:
            raise ValueError("Təkrar xam sətir")
        actual[key] = parts[n:]
    return actual


def main(path):
    actual = read_records(path)
    diff = [0] * 12
    for rank in range(1, 721):
        order, b = drop46(rank)
        assert actual.pop(("D46", str(rank))) == [csv(order), csv(b)]
        for k in range(1, 13):
            total, p, b = post(b, k)
            assert actual.pop(("POST", str(rank), str(k))) == [str(total), csv(p), csv(b)]
            diff[k-1] += p != order
        assert actual.pop(("FINAL", str(rank))) == [csv(p)]
    assert not actual
    assert diff == [720,720,720,720,717,720,719,720,719,719,719,718]
    print("STAGE22_PYTHON=PASS ROWS=720 ROUNDS=8640 DIVERGENCE=718 EQUAL=2")


if __name__ == "__main__":
    main(sys.argv[1])
