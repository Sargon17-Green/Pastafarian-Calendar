"""Independent direct integer oracle and frozen Stage30 measured-gap comparison."""
import csv,sys
from pathlib import Path
p=Path(sys.argv[1])
F=-15055671
mags=(1,2,3,45,922,5778,15055671,15055672,2**127-1,10**100)
remaining={s*m for m in mags for s in (-1,1)}
with (p/'patch15_actual.csv').open(newline='') as f:
    for r in csv.DictReader(f):
        s=int(r['signed_step'])
        remaining.remove(s)
        assert int(r['actual_day'])==int(r['expected_day'])==F+s
        assert int(r['legacy_day'])==int(r['old_day'])==int(r['expected_legacy'])==F+abs(s)
assert not remaining
print('PATCH15_COORDINATE_AUDIT=PASS CASES=20')
frozen={-922:(125,669),-45:(827,766),-2:(441,818),-1:(503,345),1:(345,345),2:(818,818),45:(766,766),922:(669,669)}
with (p/'patch15_gap_actual.csv').open(newline='') as f:
    for r in csv.DictReader(f):
        s=int(r['signed_step'])
        gap,legacy=frozen.pop(s)
        assert int(r['actual_day'])==F+s
        assert int(r['actual_gap'])==int(r['production_gap'])==int(r['expected_gap'])==gap
        assert int(r['legacy_gap'])==int(r['expected_legacy_gap'])==legacy
assert not frozen
print('PATCH15_GAP_AUDIT=PASS CASES=8')
