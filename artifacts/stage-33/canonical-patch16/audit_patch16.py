from pathlib import Path
import csv, sys
from decimal import Decimal
from itertools import combinations
p = Path(sys.argv[1])
def read(name):
    with (p / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))
def integer(s):
    d = Decimal(s)
    assert d.is_finite() and d == d.to_integral_value()
    return int(d)
def unique(rows, fields):
    data = {tuple(r[k] if k == 'label' else integer(r[k]) for k in fields) for r in rows}
    assert len(data) == len(rows)
    return data
fields = ('label','open_pos','close_pos','gap_count','day_length')
def points(name):
    result = {}
    for label,i,d in unique(read(name),('label','pos','day')):
        assert i not in result.setdefault(label,{})
        result[label][i] = d
    for ds in result.values():
        assert sorted(ds) == list(range(1,len(ds)+1))
        assert all(ds[i]<ds[i+1] for i in range(1,len(ds)))
    return result
def enumerate_pairs(ds, ceiling):
    return {(label,i,j,j-i,v[j]-v[i]) for label,v in ds.items() for i,j in combinations(sorted(v),2) if j-i>=6 and 252<=v[j]-v[i]<=ceiling}
def fixture(n,total,origin):
    q,r = divmod(total,n)
    return {i+1:origin+i*q+min(i,r) for i in range(n+1)}
original = points('discovery16_points.csv')
assert sum(map(len,original.values())) == 100
assert sum(len(v)*(len(v)-1)//2 for v in original.values()) == 410
legacy = unique(read('discovery16_legacy.csv'),fields)
actual = unique(read('patch16_actual.csv'),fields)
assert legacy == enumerate_pairs(original,5781) and len(legacy)==67
assert actual == enumerate_pairs(original,5778) and len(actual)==64
assert legacy-actual == {('seven5779',1,8,7,5779),('seven5780',1,8,7,5780),('seven5781',1,8,7,5781)}
edges = points('patch16_edge_points.csv')
assert edges == {label:fixture(n,total,origin) for label,n,total,origin in [
    ('two',1,42,0),
    ('sixpoints',5,100,0),
    ('floor251',6,251,0),
    ('floor252',6,252,0),
    ('ceiling5778',6,5778,0),
    ('ceiling5779',6,5779,0),
    ('ceiling5780',6,5780,0),
    ('ceiling5781',6,5781,0),
    ('ceiling5782',6,5782,0),
    ('max33',32,16000,0),
    ('wide_positive',7,5778,1000000000000000000000000000000),
    ('wide_negative',7,5778,-1000000000000000000000000000000),
]}
edge_rows = unique(read('patch16_edge_actual.csv'),fields)
assert edge_rows == enumerate_pairs(edges,5778)
assert len(edges)==12
print(f'PATCH16_INTEGER_AUDIT=PASS PAIRS=410 OUTPUT=64 LEGACY_ONLY=3 EDGE_CASES=12 EDGE_OUTPUT={len(edge_rows)}')
