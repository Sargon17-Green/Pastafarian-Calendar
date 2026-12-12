#!/usr/bin/env python3
"""توليد شواهد الطفرات السبع والتحقق الحسابي منها فقط، بلا تشغيل للمفسر."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys


PIN = "09b43bec1afab26d2a9c42dedfd50d73063fa7d4"
HASHES = {
    "src/bigint.false": "6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3",
    "src/monster_bootstrap.false": "71c50735f6476656317a89dc6f9c8e38e834b372523e7475a449364a0c6ef518",
    "tools/stage23_differential.py": "f2aa3f3252bd3999a0770142a5ecdf44aa95574606c304bc070aedff0284cccd",
    "tools/stage23_measure.py": "ab97bd7a64da8707c9a42407a753c260b673f19585ec0c87e412287ad4a4355e",
    "tools/preintegration_op57_design_oracle.mjs": "bb5aacf9423a9dab03545f3784bbef912d5d044a6cc01a773f96baa1a7965b9e",
}
MUTANTS = ("old_epoch", "old_direction", "old_aux", "old_offset",
           "old_rank", "truncated_rank", "wrong_order")
ORDER = tuple(itertools.permutations(range(1, 7)))
DAY = -15055671


def sha(data):
    return hashlib.sha256(data).hexdigest()


def replace_once(s, a, b):
    assert a != b and s.count(a) == 1 and b not in s
    t = s.replace(a, b)
    assert t.count(b) == 1 and t.replace(b, a) == s
    return t


def javascript(js):
    # تضاف نقاط قراءة فقط داخل الحساب، ثم تستعاد البايتات الأصلية بترتيب عكسي.
    edits = [
        ("let bowls=initial.slice(),order46,lastBatch;", "let bowls=initial.slice(),order46,lastBatch; const traces=[];"),
        ("   return save(x*x+2n*left", "   if(i===0&&j===0) traces.push([P,aux]);\n   return save(x*x+2n*left"),
        ("   const o=order(r),old=bowls;", "   traces.push([t,r]); const o=order(r),old=bowls;"),
        ("  return {counts,hidden,visible,initial,", "  return {traces,counts,hidden,visible,initial,"),
        (" return {scope:", " return {tests:Object.fromEntries(Object.keys(mutants).map(k=>[k,solve(E,E,k)])),scope:"),
    ]
    traced = js
    for a,b in edits:
        traced = replace_once(traced, a, b)
    undo = traced
    for a,b in reversed(edits):
        undo = undo.replace(b, a)
    assert undo == js

    def run(script):
        return subprocess.check_output(["node", "--input-type=module", "-"], input=script.encode(), timeout=30)

    raw = run(js)
    assert sha(raw) == "56362391fd13b8db95c4801c7a48e8046431627580c7c66f00dc42e08dacfcd5"
    ref, result = json.loads(raw), json.loads(run(traced))
    tests = result.pop("tests")
    traces = [row.pop("traces") for row in result["records"]]
    assert result == ref and len(traces) == 48
    tests[""] = dict(result["records"][0], traces=traces[0])
    del tests[""]["pair"]
    assert set(tests) == set(MUTANTS) | {""}
    return ref, tests, sha(traced.encode())


def solve(mutation, stones):
    # مدخل الشاهد الأول ثابت، ولذا يكون اليومان متساويين في كل الحالات.
    def save(x):
        assert x > 0
        return 1 + (x-1) % ((1<<127)-1)

    c = -4*DAY if mutation == "old_epoch" else 1
    counts = [c,c,1,2*c,1 if mutation == "old_direction" else 2]
    timeline = {}
    for i in range(1,8):
        coefficients = [1,2*i+1,3*i+1,4*i+2,4*i+4]
        t = save(sum(a*b for a,b in zip(coefficients,counts)) + sum(stones[i-1]))
        for j in range(7):
            t = save(t*t + 3*t + stones[i-1][j%5] + j+1)
        timeline[-i] = t
    primes = [3,5,7,11,13,17,19,23,29,31,37,41,43,47]
    for i, row in enumerate(stones):
        a,b,d = (timeline[i-j] for j in (1,3,7))
        t = save(sum(x*y for x,y in zip(row,counts)) + a+3*b+5*d+i+1)
        for j in range(11):
            t = save(t*t + sum(x*y for x,y in zip(primes[j:j+4], (t,a,b,d))) + row[j%5])
        timeline[i] = t
    visible = [timeline[i] for i in range(46)]
    initial = [save(c+i*c+sum(counts[2:])+p*p+i) for i,p in enumerate(primes[5:11],1)]
    bowls = initial[:]
    traces = []
    for i,t in enumerate(visible,1):
        perm = ORDER[(t-1)%720]
        prior = [bowls[k-1] for k in perm]
        for j,k in enumerate(perm):
            p = j+1
            a,x,b = prior[j-1], prior[j], prior[p%6]
            aux = 2 if mutation == "old_aux" else 0
            if p<=3:
                aux = save(t*t+x*stones[i-1][j]+i*(2*p+1))
            if i == k == 1:
                traces.append([p,aux])
            bowls[k-1] = save(x*x+2*a+3*b+aux+t+stones[i-1][j%5]+5*a*b+i*p)
    order46, after46 = list(perm), bowls[:]
    for i in range(1,13):
        t = save(sum(bowls)+149*i+(6 if mutation == "old_offset" else 0))
        rank = 1+(t-1)%720
        if mutation == "old_rank":
            rank = 4+(t-4)%7
        if mutation == "truncated_rank":
            rank = 1+(rank-1)%512
        traces.append([t,rank])
        perm = ORDER[rank-1]
        prior = [bowls[k-1] for k in perm]
        for j,k in enumerate(perm):
            a,x,b = prior[j-1], prior[j], prior[(j+1)%6]
            bowls[k-1] = save(x*x + 3*a+5*b + t+i+(j+1)**2+7*a*b)
    return dict(counts=counts, hidden=[timeline[-i] for i in range(1,8)], visible=visible,
                initial=initial, after46=after46, order46=order46, finalBowls=bowls,
                returnOrder=list(perm) if mutation=="wrong_order" else order46,
                lastBatch=list(perm), traces=traces)


def normalize(obj):
    return [normalize(x) for x in obj] if isinstance(obj,list) else int(obj)


def first_difference(good,bad,measure):
    keys = [("counts","COUNTS"),("hidden","HIDDEN"),("visible","VISIBLE"),
            ("initial","INITIAL"),("after46","AFTER46"),("order46","ORDER46"),
            ("finalBowls","FINAL"),("returnOrder","ORDER")]
    for field,tag in keys:
        for i,(a,b) in enumerate(zip(good[field],bad[field],strict=True),1):
            if a == b:
                continue
            direct = field in ("order46","returnOrder") or (field=="counts" and i==5)
            marker = ("S23_" if field=="returnOrder" else "S23_DIFF_")+tag+"_"+str(i)
            actual, wrong = a,b
            if not direct:
                cells = zip(measure.limbs(a),measure.limbs(b))
                index, (a,b) = next((j,p) for j,p in enumerate(cells) if p[0]!=p[1])
                marker += "_CELL_"+str(index)
            return dict(marker=marker, expected=a, wrong=b, expected_value=actual, wrong_value=wrong)
    raise ValueError("لا يوجد اختلاف عددي")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    src,out=args.source.resolve(),args.output.resolve()
    if not __debug__:
        raise RuntimeError("لا يجوز تعطيل التحققات")
    assert subprocess.check_output(["git","-C",str(src),"rev-parse","HEAD"],timeout=10).decode().strip()==PIN
    for name,h in HASHES.items():
        data=(src/name).read_bytes()
        assert sha(data)==h and data==subprocess.check_output(["git","-C",str(src),"show",PIN+":"+name],timeout=10)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(src/"tools"))
    import stage23_differential as d
    assert Path(d.__file__).resolve()==src/"tools/stage23_differential.py"
    assert Path(d.measure.__file__).resolve()==src/"tools/stage23_measure.py"
    js=(src/"tools/preintegration_op57_design_oracle.mjs").read_text()
    ref,tests,trace_sha=javascript(js)
    st=d.stones()
    assert normalize(ref["stones"])==[list(x) for x in st]
    rows={}
    for name in ("",*MUTANTS):
        rows[name]=solve(name,st)
        assert rows[name]=={k:normalize(v) for k,v in tests[name].items()}
    baseline=d.solve(DAY,DAY,st)
    assert all(rows[""][k]==v for k,v in baseline.items() if k!="pair")
    records={}
    for name in MUTANTS:
        row=rows[name]
        witness=ref["mutants"][name]
        assert witness["case"]==0 and normalize(witness["pair"])==baseline["pair"]
        assert normalize(witness["expected"])==[baseline["finalBowls"],baseline["returnOrder"]]
        assert normalize(witness["wrong"])==[row["finalBowls"],row["returnOrder"]]
        records[name]=dict(first_checkpoint=first_difference(baseline,row,d.measure),
                           wrong_output=normalize(witness["wrong"]), wrong_counts=row["counts"],
                           wrong_traces=row["traces"])
        print(name,records[name]["first_checkpoint"])
    data=dict(project_id="PC-BRANCH-FALSE-ARABIC",source_pin=PIN,source_sha256=HASHES,
              traced_oracle_sha256=trace_sha, pair=baseline["pair"], canonical=rows[""],
              cases=records,native_executed=False,stage_acceptance=False)
    out.mkdir(parents=True,exist_ok=False)
    (out/"witnesses.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
