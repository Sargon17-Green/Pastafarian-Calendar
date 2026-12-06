#!/usr/bin/env python3
import itertools, pathlib, sys
p=pathlib.Path(sys.argv[1])
bases=[0,-15055671,10**74]  # replaced below by exact decimal input
bases[2]=int("100000000000000000000000000000000000000000000000000000000000000000000000000")
lengths=[-1,0,251,252,253,5776,5777,5778,5779,5780,5781,5782,100000]
spans=[-1,5,6,7]
rows=["base\tlength\tspan\tlegacy\tpatched"]
filtered=[]
divergence=0
for b,l,s in itertools.product(range(3),lengths,spans):
    old=int(s>=6 and 252<=l<=5781)
    new=int(s>=6 and 252<=l<=5778)
    divergence+=old!=new
    rows.append(f"{b}\t{l}\t{s}\t{old}\t{new}")
    if new: filtered.append(f"{bases[b]}\t{l}\t{s}")
rows+=["FILTER_BEGIN",*filtered,"FILTER_END","INDEX_EXTREME_FORWARD\t1","INDEX_EXTREME_REVERSE\t0","EMPTY\t0"]
expected="\n".join(rows)+"\n"
(p.parent/"expected.tsv").write_text(expected)
assert p.read_text()==expected,"EXACT_DIFFERENTIAL_FAIL"
assert divergence==18 and len(filtered)==30
print(f"STAGE33_PATCH16_SEAM_PASS rows=156 filtered={len(filtered)} reconstructed_legacy_divergences={divergence} mismatch=0")
