"""Oráculo independente: separadores e enumeração exaustiva, sem código Pascal."""
import csv, itertools, math, sys
rows = iter(csv.reader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
total = red = green = 0
for g in range(6,13):
    for k in range(6,g+1):
        n = math.comb(g-1,k-1)
        for r, cuts in enumerate(itertools.combinations(range(1,g),k-1),1):
            p = (0,*cuts,g)
            expected = [g,k,n,r,*[b-a for a,b in zip(p,p[1:])]]
            assert list(map(int,next(rows))) == expected, expected
            total += 1
            for gate in range(1,g):
                if gate in cuts: green += 1
                else: red += 1
            # Controlos: sem portão interior, a família inteira é válida.
            assert len(cuts)==k-1 and sum(expected[4:])==g
g,k=137,17
n=math.comb(g-1,k-1)
assert list(map(int,next(rows))) == [g,k,n,1,*([1]*(k-1)),g-k+1]
assert list(map(int,next(rows))) == [g,k,n,n,g-k+1,*([1]*(k-1))]
assert next(rows,None) is None
assert red>0 and green>0 and n>2**63-1

expected_rejections = {
    "COUNT_G_BELOW", "COUNT_G_ABOVE", "COUNT_K_BELOW", "COUNT_K_ABOVE",
    "COUNT_K_GT_G", "SELECT_OPEN_BELOW", "SELECT_OPEN_ABOVE",
    "SELECT_CLOSE_BELOW", "SELECT_CLOSE_ABOVE", "SELECT_DELTA_BELOW",
    "SELECT_DELTA_ABOVE", "SELECT_K_BELOW", "SELECT_K_ABOVE",
    "SELECT_K_GT_G", "SELECT_RANK_NEGATIVE", "SELECT_RANK_ZERO",
    "SELECT_RANK_ABOVE_MAX",
}
negative_lines = [line.rstrip("\r\n").split("\t") for line in
                  open(sys.argv[2], encoding="utf-8")]
assert all(len(row) == 2 for row in negative_lines), negative_lines
cases = [(name, result) for name, result in negative_lines
         if name in expected_rejections]
controls = {name: result for name, result in negative_lines
            if name in {"BOUNDARY_MIN", "BOUNDARY_MAX"}}
summary = {name: result for name, result in negative_lines
           if name in {"NEGATIVE_CASES", "NEGATIVE_REJECTED", "NEGATIVE_UNEXPECTED"}}
assert len(cases) == len(expected_rejections)
assert {name for name, _ in cases} == expected_rejections
assert all(result == "ERangeError" for _, result in cases)
assert controls == {"BOUNDARY_MIN": "ACEITE", "BOUNDARY_MAX": "ACEITE"}
assert summary == {"NEGATIVE_CASES": "17", "NEGATIVE_REJECTED": "17",
                   "NEGATIVE_UNEXPECTED": "0"}
assert len(negative_lines) == len(expected_rejections) + 5
print(f"linhas={total+2} divergencias={red} coincidencias={green} "
      f"contagem_maxima={n} rejeicoes={len(cases)}/17 controlos_limite=2/2")
