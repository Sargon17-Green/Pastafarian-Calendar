"""Independent integer coordinate oracle plus bounded production oneGateGap output audit."""
import csv, sys
from pathlib import Path

MAGS=(1,2,3,45,922,5778,15055671,15055672,2**127-1,10**100)
F=-15055671
remaining={sgn*m for m in MAGS for sgn in (-1,1)}
pos=neg=0
with (Path(sys.argv[1])/'discovery15_actual.csv').open(newline='') as inp:
    for row in csv.DictReader(inp):
        s=int(row['signed_step'])
        remaining.remove(s)
        norm=F+s
        diff=0 if s>0 else -2*s
        got=int(row['legacy_actual'])
        assert int(row['normative_expected'])==norm
        assert int(row['legacy_expected'])==got==norm+diff
        if s>0: pos+=1
        else: neg+=1
assert not remaining and (pos,neg)==(10,10)
print('DISCOVERY15_COORDINATE_AUDIT=PASS POSITIVE=10 NEGATIVE_RED=10')

expected_gap_steps={-922,-45,-2,-1,1,2,45,922}
gap_rows={}
with (Path(sys.argv[1])/'discovery15_gap_actual.csv').open(newline='') as inp:
    for row in csv.DictReader(inp):
        s=int(row['signed_step'])
        assert s in expected_gap_steps and s not in gap_rows
        assert int(row['normative_day'])==F+s
        assert int(row['legacy_day'])==F+abs(s)
        canonical=int(row['canonical_gap'])
        legacy=int(row['legacy_gap'])
        assert canonical>0 and legacy>0
        if s>0:
            assert canonical==legacy
        gap_rows[s]=(canonical,legacy)
assert set(gap_rows)==expected_gap_steps
divergences=sum(1 for s,(canonical,legacy) in gap_rows.items() if s<0 and canonical!=legacy)
print(f'DISCOVERY15_GAP_PROBE_AUDIT=PASS CASES=8 LEGACY_GAP_DIVERGENCES={divergences}/4')
