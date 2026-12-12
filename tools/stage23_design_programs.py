#!/usr/bin/env python3
"""توليد سبعة برامج اختبار مؤقتة من القفل الجديد دون تنفيذها أو تعديل المصدر."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
import stage23_design_witnesses as w

WITNESS_HASH = "145e2f9ab9683ef6273475558dcf937131b032f777c01115ea4231c9275a216e"
RANK = """z;b:1a;!b;0h;!!v:
  z;b:t;a;!v;a;!b;10h;!!n:
  z;b:720a;!b;0h;!!v:
  z;b:n;a;!v;a;!b;16h;!!n:
  z;b:n;a;!0a;!b;3h;!!r:
  z;b:n;a;!1a;!b;3h;!!v:
  r;v;512*+1+r:"""
AUX = "p;3>[z;b:0a;!b;0h;!!f:]?"
OFFSET = "z;b:v;a;!149a;!b;23h;!!v:"
BOWLS = "z;r:6a;!"+''.join(f"y;{i}+g;!a;!" for i in range(1,7))
RETURN = "z;r:2a;!n;a;!o;a;!"
MUTATIONS = {
    "old_epoch": [("z;b:15055671_a;!b;0h;!!s:", "z;b:15055671a;!b;0h;!!s:")],
    "old_direction": [("2t:r;0>[3t:]?r;0<[1t:]?", "1t:r;0>[2t:]?r;0<[3t:]?")],
    "old_aux": [(AUX,AUX.replace("0a;!", "2a;!"))],
    "old_offset": [(OFFSET,OFFSET+"z;b:v;a;!6a;!b;22h;!!v:")],
    "old_rank": [(RANK,RANK.replace("z;b:1a;!", "z;b:4a;!").replace("720a;!", "7a;!").replace("+1+r:", "+4+r:"))],
    "truncated_rank": [(RANK,RANK.replace("r;v;512*+1+r:", "r;1+r:"))],
    # نحتفظ بمقبض ترتيب الدفعة الأخيرة في خلية مستقلة بعد جدول الكرات.
    # يُعيد الفرع المتحوّر هذا المقبض الفعلي بدل ترتيب القطرة 46 دون تثبيت قيمه.
    "wrong_order": [(BOWLS,BOWLS+"o;a;!"), (RETURN,"n;7+g;!o:"+RETURN)],
}


def eq(expr,number):
    return expr+str(number)+'=~["S23_BAD_WITNESS"0 0/]?'


def big(expr,number,measure):
    return ''.join(eq(f"{expr}{j}+g;!",v) for j,v in enumerate(measure.limbs(number)))


def direct(expr,values):
    return ''.join(eq(f"{expr}{j}+g;!",v) for j,v in enumerate([len(values),*values]))


def observation(name,case,measure):
    # لا تُضاف خلايا للرصد. تُستهلك كل قيمة مؤقتة قبل قراءة الخلية التالية.
    item=case["first_checkpoint"]
    if name in ("old_epoch","old_direction"):
        c=case["wrong_counts"]
        return eq("y;g;!",5)+''.join(big(f"y;{i}+g;!",v,measure) for i,v in enumerate(c[:4],1))+eq("y;5+g;!",c[4])
    if name=="wrong_order":
        return direct("u;",case["wrong_output"][1])
    return big("p;1+g;!" if name=="old_aux" else "n;1+g;!",item["wrong_value"],measure)


def early(name,case,measure):
    log='"S23_TRACE_'+name+';"'
    traces=case["wrong_traces"]
    if name=="old_aux":
        pos,aux=traces[0]
        assert (pos,aux)==(4,2)
        return MUTATIONS[name][0][1],"i;1=[u;1=["+eq("p;",pos)+big("f;",aux,measure)+log+"]?]?"
    if name in ("old_offset","old_rank","truncated_rank"):
        end=4 if name=="truncated_rank" else 1
        lines=[]
        for i in range(1,end+1):
            t,r=traces[i]
            lines.append(f"i;{i}=["+big("t;",t,measure)+eq("r;",r)+(log if i==end else "")+"]?")
        return "z;b:r;a;!b;34h;!!o:","\n".join(lines)
    if name=="wrong_order":
        return BOWLS+"o;a;!",direct("o;",case["wrong_output"][1])+log
    return None


def make(name,baseline,case,measure):
    changes=[]
    program=baseline
    def change(old,new):
        nonlocal program
        program=w.replace_once(program,old,new)
        changes.append((old,new))
    for old,new in MUTATIONS[name]:
        change(old,new)
    mutant_hash=w.sha(program.encode())
    trace=early(name,case,measure)
    if trace:
        anchor,checks=trace
        change(anchor,anchor+'\n'+checks)
    item=case["first_checkpoint"]
    marker=item["marker"]
    literal='"'+marker+'"0 0/]?'
    assert program.count(literal)==1
    line,=[l for l in program.splitlines() if literal in l]
    assert line.endswith(str(item["expected"])+'-0=~['+literal)
    witness='S23_WITNESS_'+name+';'
    change(line+'\n',observation(name,case,measure)+'\n"'+witness+'"\n'+line+'\n')
    number=program.splitlines().index(line)+1
    column=line.index('/')+1
    undo=program
    for old,new in reversed(changes):
        assert undo.count(new)==1
        undo=undo.replace(new,old)
    assert undo==baseline
    stdout=("S23_TRACE_"+name+";" if trace else "")+witness+marker
    suffix=f":{number}:{column}: error: divide by zero\n{line}\n"+' '*(column-1)+'^\n'
    return program.encode(),dict(first_checkpoint=item, exit_code_expected=1, stdout_expected=stdout,
        stderr_after_program_path=suffix, line=number,column=column, mutation_only_sha256=mutant_hash,
        program_sha256=w.sha(program.encode()), native_executed=False)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    ap.add_argument("witnesses",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    if not __debug__:
        raise RuntimeError("لا يجوز تعطيل التحققات")
    src=args.source.resolve()
    assert subprocess.check_output(["git","-C",str(src),"rev-parse","HEAD"],timeout=10).decode().strip()==w.PIN
    for name,digest in w.HASHES.items():
        data=(src/name).read_bytes()
        assert w.sha(data)==digest and data==subprocess.check_output(["git","-C",str(src),"show",w.PIN+":"+name],timeout=10)
    raw=args.witnesses.read_bytes()
    assert w.sha(raw)==WITNESS_HASH
    receipt=json.loads(raw)
    assert receipt["source_pin"]==w.PIN and receipt["pair"]==[w.DAY,w.DAY]
    sys.path.insert(0,str(src/"tools"))
    import stage23_differential as d
    assert Path(d.__file__).resolve()==src/"tools/stage23_differential.py"
    assert Path(d.measure.__file__).resolve()==src/"tools/stage23_measure.py"
    st=d.stones()
    row=d.solve(w.DAY,w.DAY,st)
    bootstrap=(src/"src/monster_bootstrap.false").read_text()
    inst,inner,scalars=d.instrument(bootstrap,st,row)
    body,outer=d.measure.fixture(row)
    assert (scalars,inner,outer)==(318,4703,139)
    # مطابقة الضابط مع البرنامج المقيس رقم صفر من المصفوفة الجديدة، بما في ذلك التنظيف والحارس.
    anchor="o;1+g;!v:o;2+g;!u:\n"
    checks=['v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?', 'u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
            'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?', 'u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?']
    assert body.count(anchor)==1
    body=body.replace(anchor,anchor+'\n'.join(checks)+'\n')
    drain='[z;0>][%z;1-z:]#'
    assert body.count(drain)==1
    body=body.replace(drain,'[z;31>]['+'%'*32+'z;32-z:]#'+drain)+'§0=~["S23_NONEMPTY"0 0/]?\n'
    baseline=(src/"src/bigint.false").read_text()+'\n'+inst+'\n'+body
    assert w.sha(baseline.encode())=="244a7cffdbc34ed49a9e1a487c500dc316a670aca8df44533f69eadbcb9d6aca"
    out=args.output
    out.mkdir(parents=True,exist_ok=False)
    (out/"control.false").write_bytes(baseline.encode())
    entries={}
    for name in w.MUTANTS:
        program,entry=make(name,baseline,receipt["cases"][name],d.measure)
        (out/(name+".false")).write_bytes(program)
        entries[name]=entry
        print(name,entry["stdout_expected"],entry["line"],entry["column"])
    assert len({r["program_sha256"] for r in entries.values()})==7
    summary=dict(project_id=receipt["project_id"],source_pin=w.PIN, witness_sha256=WITNESS_HASH,
                 control_sha256=w.sha(baseline.encode()), cases=entries, runtime_pin=d.measure.RT,
                 native_executed=False,stage_acceptance=False)
    (out/"preparation.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
