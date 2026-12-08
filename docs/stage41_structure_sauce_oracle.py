"""Auditoria dos registos decimais contra o oráculo normativo independente."""
import csv
import sys
with open(sys.argv[1], encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
cases = [
    (0, 0, -15055571, -15055571, -15055660),
    (0, 1, -15055571, -15055306, -15055660),
    (0, 2, -15055571, -15054671, -15055660),
    (0, 3, -15055571, -15055660, -15055660),
    (1, 0, -15055671, -15057702, -15057702),
    (1, 1, -15055671, -15057701, -15057702),
    (1, 2, -15055671, -15057686, -15057702),
    (1, 3, -15055671, -15053459, -15057702),
]
it = iter(rows)
for g, i, c, t, p in cases:
    dif = 0
    for j in range(1, 7):
        for kind in ("TIGELA", "ORDEM"):
            row = next(it)
            assert row[:4] == [kind, str(g), str(i), str(j)], row
            assert len(row) == 10, row
            ghost, old, semantic, selected, received, oracle = map(int, row[4:])
            assert ghost == old and semantic == selected == received == oracle, row
            dif += ghost != oracle
    if t == p:
        assert next(it) == ["ISOLAMENTO", str(g), str(i), "6"]
        assert dif == 0
    else:
        assert dif > 0, (g, i)
    assert next(it) == ["CASO", *map(str, (g, i, c, t, p, dif, 1))]
assert next(it) == ["ETAPA41_FIM"]
assert next(it, None) is None
print("ETAPA41_VERIFICADA casos=8 campos=96 isolamento=2 chamadas=8")
