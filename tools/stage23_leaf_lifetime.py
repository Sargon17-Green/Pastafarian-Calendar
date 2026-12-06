#!/usr/bin/env python3
"""Stage23 QA-only leaf lifetime probe. No matrix run or source acceptance."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import time

SOURCE = "422874de123623dc262eecc80e3624fc9f02c281"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
LIMIT = 2 * 1024**3
ROOT = Path.cwd()
E = ROOT / "evidence/stage23_leaf_lifetime"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def blob(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args]).decode().strip()

def dump(name, obj):
    (E / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

def locked(path, expected):
    data = (ROOT / "source_lock" / path).read_bytes()
    assert blob(data) == expected, path
    return data

def transform(original):
    # Exact locked source: four scalar leaf operations. No nested calls,
    # allocations, pointer-valued outputs or caller-visible heap writes in bodies.
    rows = original.decode().splitlines(keepends=True)
    changes = []
    for op, start, end in [(1,38,42),(2,45,49),(3,52,58),(4,61,78)]:
        old = "".join(rows[start-1:end])
        assert rows[start-1].strip() == "[" and rows[end-1].strip() == "]a;!"
        body = "".join(rows[start+1:end-2])
        assert "a;!" not in body and "h;!" not in body
        assert "z;22-k:" in rows[start] and "k;g;!k:z;1-g;!" in rows[end-2]
        if op in (1,2):
            # Argument handle -> bigint handle -> scalar; no scratch register.
            replacement = ("[g;!g;!]a;!\n" if op == 1 else "[g;!1+g;!]a;!\n")
        else:
            # Existing epilogue restores all registers and copies scalar onto
            # stack. Swap/drop 23 tail cells underneath it, then adjust z.
            replacement = "".join(rows[start-1:end-1]) + " " + r"\%"*23 + "z;23-z:\n" + rows[end-1]
        changes.append({"op":op,"start_line":start,"end_line":end,
                        "old":old,"new":replacement,"retained_cells_saved":23})
    candidate = original.decode()
    for c in changes:
        assert candidate.count(c["old"]) == 1
        candidate = candidate.replace(c["old"],c["new"],1)
    reverse = candidate
    for c in reversed(changes):
        assert reverse.count(c["new"]) == 1
        reverse = reverse.replace(c["new"],c["old"],1)
    assert reverse.encode() == original
    return candidate.encode(), changes

def lifetime_map(bootstrap, generator, bigint):
    rows = bootstrap.decode().splitlines()
    # Last-use means last syntactic read in op40, not transitive reachability.
    # Keep all tables intact; intermediate checkpoints consume them too.
    phases = [
        (670,"x;f;!y:","y",675,"counts; input for 29,31,37; keep"),
        (671,"z;b:0a;!b;24h;!!w:","w",675,"stones; keep through 38"),
        (672,"z;b:y;a;!w;a;!b;29h;!!v:","v",673,"hidden; may alias nested records; keep"),
        (673,"z;b:y;a;!w;a;!v;a;!b;31h;!!u:","u",675,"visible; keep through 38"),
        (674,"z;b:y;a;!b;37h;!!t:","t",675,"initial bowls; keep"),
        (675,"z;b:t;a;!u;a;!w;a;!b;38h;!!s:","s",677,"after46/order46 pair; keep children"),
        (677,"s;1+g;!p:s;2+g;!o:","p,o",679,"order46 escapes; after46 passed to 39"),
        (678,"z;b:1a;!p;a;!b;39h;!!n:","n",679,"final bowls escape"),
        (679,"z;r:2a;!n;a;!o;a;!","r",680,"returned record escapes")]
    gen = generator.decode()
    result=[]
    for line,anchor,reg,last,note in phases:
        assert rows[line-1].strip()==anchor
        result.append(dict(line=line,anchor=anchor,register=reg,last_local_use=last,
                           classification=note,generator_anchor_present=anchor in gen))
    calls={}
    for name,data in (("bigint",bigint),("bootstrap",bootstrap)):
        calls[name]=[{"line":i,"op":int(m.group(1)),"text":line.strip()}
          for i,line in enumerate(data.decode().splitlines(),1)
          for m in re.finditer(r"(?<![0-9])([1-4])h;!!",line)]
    return {"op40":result,"scalar_leaf_call_sites":calls,
            "generator_sha256":sha(generator),"transitive_liveness_proven":False,
            "release_scope":"only fixed scalar leaf frames; no table release"}

def lit(n):
    return str(n) if n>=0 else str(-n)+"_"

def rec(n):
    sign=(n>0)-(n<0)
    d=[]
    x=abs(n)
    while x:
        d.append(x%512)
        x//=512
    return [sign,len(d or [0]),*(d or [0])]

def fixture(candidate, stale=False):
    # Independent Python integer oracle, not a translated FALSE implementation.
    values=[0,262655,-512,262144,512]
    regs="defijlmnopqrstuvwx"
    lines=['z;41=~["LIFE_LAYOUT"0 0/]?']
    cells=[]
    ptrs=[]
    for value in values:
        ptrs.append(41+len(cells))
        cells.extend(rec(value))
    lines.extend(lit(v)+"a;!" for v in cells)
    for i,r in enumerate(regs):
        lines.append(str(1000+i)+r+":")
    lines+=["98765c:","1_k:"]
    z=41+len(cells)
    cases=[]
    for i,v in enumerate(values):
        cases += [(1,[ptrs[i]],(v>0)-(v<0)),(2,[ptrs[i]],len(rec(v))-2)]
        for digit in (-1,0,1,2,3,9):
            want=(abs(v)//512**digit)%512 if digit>=0 else 0
            cases.append((3,[ptrs[i],digit],want))
    for i,j in [(0,1),(1,3),(3,1),(2,4),(1,1),(4,2)]:
        a,b=abs(values[i]),abs(values[j])
        cases.append((4,[ptrs[i],ptrs[j]],(a>b)-(a<b)))
    # Nested actual op5 invokes op4 for same nonzero signs.
    for i,j in [(1,3),(3,1),(1,1)]:
        a,b=values[i],values[j]
        cases.append((5,[ptrs[i],ptrs[j]],(a>b)-(a<b)))
    for index,(op,args,want) in enumerate(cases):
        arg=z
        lines.extend(lit(v)+"a;!" for v in args)
        z+=len(args)
        lines+=["z;y:",str(arg)+"b:",f"b;{op}h;!!{lit(want)}=~[\"LIFE_VALUE_{index}\"0 0/]?"]
        delta=(25 if candidate else 48) if op==5 else (0 if candidate else 23)
        lines += [f"z;y;{delta}+=~[\"LIFE_HEAP_{index}\"0 0/]?",
                  '§z;=~["LIFE_DEPTH"0 0/]?',
                  'k;1_=~["LIFE_PARENT"0 0/]?',
                  'c;98765=~["LIFE_C"0 0/]?',
                  f'b;{arg}=~["LIFE_ARG"0 0/]?']
        for i,r in enumerate(regs):
            lines.append(f'{r};{1000+i}=~["LIFE_REG_{r}"0 0/]?')
        for i,v in enumerate(cells):
            lines.append(f'{41+i}g;!{lit(v)}=~["LIFE_INPUT"0 0/]?')
        if stale and index==2:
            # Inject a retained pointer to the reclaimed frame start. The
            # explicit boundary guard MUST refuse before any stale dereference.
            lines.append('y;z;<~["LIFE_STALE_REFERENCE"0 0/]?')
            break
        z+=delta
    lines+=['[z;0>][%z;1-z:]#','§0=~["LIFE_NONEMPTY"0 0/]?','"LIFE_OK"']
    return ("\n".join(lines)+"\n").encode(),len(cases),z

def limits():
    resource.setrlimit(resource.RLIMIT_AS,(LIMIT,LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def run(name,program,expected,code):
    target=E/(name+".false")
    target.write_bytes(program)
    t=time.monotonic()
    with subprocess.Popen([str(ROOT/"upstream/false_int"),"-e",str(target)],
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True,preexec_fn=limits) as p:
        try:
            out,err=p.communicate(timeout=15)
            rc=p.returncode
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL)
            out,err=p.communicate()
            rc=124
    (E/(name+".stdout")).write_bytes(out)
    (E/(name+".stderr")).write_bytes(err)
    result=dict(name=name,exit_code=rc,seconds=time.monotonic()-t,
                program_sha256=sha(program),stdout_sha256=sha(out),stderr_sha256=sha(err),
                expected_exit=code,expected_stdout=expected.decode(),
                pass_control=(rc==code and out==expected and (not err if code==0 else True)))
    dump(name+".json",result)
    return result

def main():
    E.mkdir(parents=True,exist_ok=False)
    assert git(ROOT,"rev-parse","HEAD")==os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REF"]=="refs/heads/FALSE+العربية"
    assert git(ROOT/"source_lock","rev-parse","HEAD")==SOURCE
    assert git(ROOT/"upstream_src","rev-parse","HEAD")==RUNTIME
    big=locked("src/bigint.false","1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    boot=locked("src/monster_bootstrap.false","f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    generator=locked("tools/stage23_differential.py","06a13e205d0f03844f4ddbe7c02d79905696fc00")
    candidate,changes=transform(big)
    dump("lifetime_map.json",lifetime_map(boot,generator,big))
    dump("reverse_diff.json",changes)
    (E/"original_bigint.false").write_bytes(big)
    (E/"candidate_bigint.false").write_bytes(candidate)
    results=[]
    for name,source,mode,stale,expected,code in [
        ("original_positive",big,False,False,b"LIFE_OK",0),
        ("candidate_positive",candidate,True,False,b"LIFE_OK",0),
        ("candidate_stale_negative",candidate,True,True,b"LIFE_STALE_REFERENCE",1)]:
        body,count,heap=fixture(mode,stale)
        result=run(name,source+b"\n"+boot+b"\n"+body,expected,code)
        result.update(planned_cases=count,expected_retained_cells=heap)
        results.append(result)
        dump(name+".json",result)
    report=dict(project_id="PC-BRANCH-FALSE-ARABIC",source_lock=SOURCE,runtime_pin=RUNTIME,
                workflow_head=os.environ["GITHUB_SHA"],runtime_sha256=sha((ROOT/"upstream/false_int").read_bytes()),
                candidate_sha256=sha(candidate),reverse_diff_exact=True,results=results,
                stage_acceptance=False,production_promotion=False,full_matrix_executed=False,
                material_full_path_reduction_proven=False)
    dump("receipt.json",report)
    print(json.dumps(report))
    assert all(r["pass_control"] for r in results)

if __name__=="__main__":
    main()
