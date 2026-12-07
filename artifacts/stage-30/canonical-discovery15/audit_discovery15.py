"""Independent integer coordinate oracle, not a gap or sauce oracle."""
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
