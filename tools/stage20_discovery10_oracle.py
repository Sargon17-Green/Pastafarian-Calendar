"""DISCOVERY10: faktiki xam Rust çıxışının müstəqil tam ədəd yoxlanması."""
import itertools
import sys
from pathlib import Path

M = (1 << 127) - 1
S = (2, 3, 5, 7, 11)
B = (11, 23, 37, 53, 71, 97)


def save(x):
    return 1 + (x - 1) % M


def model(d, i, s, b, a, in_place):
    ids = [x - 1 for x in a]
    pours = tuple(save(d*d + s[j]*b[ids[j]] + (2*j+3)*i)
                  for j in range(3)) + (0, 0, 0)
    w = list(b)
    values = []
    for j, k in enumerate(ids):
        l, r = ids[j-1], ids[(j+1) % 6]
        x = w if in_place else b
        u = x[k] + 2*x[l] + 3*x[r] + pours[j] + d + s[j % 5]
        v = save(u*u + 5*x[l]*x[r] + i*(j+1))
        w[k] = v
        values.append(v)
    return pours, tuple(values), tuple(w)


def fields(line, marker, expected):
    parts = line.split(marker, 1)[1].split()
    pairs = [p.split("=", 1) for p in parts]
    if len(pairs) != len(expected) or set(k for k, _ in pairs) != set(expected):
        raise ValueError("Sətir sahələri uyğun deyil")
    return dict(pairs)


def arr(f, k):
    return tuple(map(int, f[k].split(",")))


def verify(path):
    rows, boundaries = {}, set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "STAGE20_RAW " in line:
            f = fields(line, "STAGE20_RAW ", ("rank", "alias", "pours", "legacy", "physical", "snapshot"))
            rank = int(f["rank"])
            if rank in rows:
                raise ValueError("Təkrar sıra")
            rows[rank] = f
        elif "STAGE20_BOUNDARY " in line:
            f = fields(line, "STAGE20_BOUNDARY ", ("drop", "ordinal", "stones", "bowls", "alias", "pours", "legacy", "physical"))
            d, i = int(f["drop"]), int(f["ordinal"])
            key = (d, i)
            wide = 1 << 300
            s, b, a = (-wide, wide, 0, 7, -wide), (wide, -wide, 0, 1, 2, 3), (6, 1, 5, 2, 4, 3)
            if key in boundaries or (arr(f, "stones"), arr(f, "bowls"), arr(f, "alias")) != (s, b, a):
                raise ValueError("Sərhəd girişi uyğun deyil")
            if tuple(arr(f, k) for k in ("pours", "legacy", "physical")) != model(d, i, s, b, a, True):
                raise ValueError("Sərhəd nəticəsi uyğun deyil")
            boundaries.add(key)
    if set(rows) != set(range(1, 721)):
        raise ValueError("Matrisa natamamdır")
    wide = 1 << 300
    if boundaries != set(itertools.product((-wide, 0, wide), (1, 46))):
        raise ValueError("Sərhəd matrisa natamamdır")
    counts = [0]*6
    for rank, alias in enumerate(itertools.permutations(range(1, 7)), 1):
        f = rows[rank]
        p, legacy, physical = model(rank, 46, S, B, alias, True)
        _, snapshot, snapshot_physical = model(rank, 46, S, B, alias, False)
        if (arr(f, "alias"), arr(f, "pours"), arr(f, "legacy"), arr(f, "physical"), arr(f, "snapshot")) != (alias, p, legacy, physical, snapshot):
            raise ValueError(f"Sıra {rank} uyğunsuzdur")
        if physical == snapshot_physical:
            raise ValueError(f"Fiziki nəticə fərqlənmir: {rank}")
        for j in range(6):
            counts[j] += legacy[j] != snapshot[j]
    if counts != [0, 720, 720, 720, 720, 720]:
        raise ValueError("Mövqe sayları uyğun deyil")
    print("STAGE20_PYTHON=PASS ROWS=720 VALUES=4320 DIFFERENT=3600 EQUAL=720 PHYSICAL=720 BOUNDARIES=6")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("İstifadə: python3 stage20_discovery10_oracle.py stdout.txt")
    verify(sys.argv[1])
