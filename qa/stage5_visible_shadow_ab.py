#!/usr/bin/env python3
"""Owner-approved isolated Visible lookup hoist A/B; never Stage5 acceptance."""
import argparse, hashlib, json, os, pathlib, re, shutil, sys, tempfile, threading, time, traceback
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"basic"/"qa"))
import stage3_native_ci as office
import stage5_calendar_semantic_ci as s5

M=170141183460469231731687303715884105727
MARK="]]></script:module>"
GLOBALS="\nPrivate QAVisibleProgressPath As String\n"
INIT="""    Dim a(1 To 11, 1 To 4) As Long, k(1 To 11) As Long
    a(1,1)=3: a(1,2)=5: a(1,3)=7: a(1,4)=11
    a(2,1)=5: a(2,2)=7: a(2,3)=11: a(2,4)=13
    a(3,1)=7: a(3,2)=11: a(3,3)=13: a(3,4)=17
    a(4,1)=11: a(4,2)=13: a(4,3)=17: a(4,4)=19
    a(5,1)=13: a(5,2)=17: a(5,3)=19: a(5,4)=23
    a(6,1)=17: a(6,2)=19: a(6,3)=23: a(6,4)=29
    a(7,1)=19: a(7,2)=23: a(7,3)=29: a(7,4)=31
    a(8,1)=23: a(8,2)=29: a(8,3)=31: a(8,4)=37
    a(9,1)=29: a(9,2)=31: a(9,3)=37: a(9,4)=41
    a(10,1)=31: a(10,2)=37: a(10,3)=41: a(10,4)=43
    a(11,1)=37: a(11,2)=41: a(11,3)=43: a(11,4)=47
    k(1)=WHEAT: k(2)=BARLEY: k(3)=SALT: k(4)=BITTER: k(5)=REDSTONE
    k(6)=WHEAT: k(7)=BARLEY: k(8)=SALT: k(9)=BITTER: k(10)=REDSTONE: k(11)=WHEAT
"""
ROW="        v(i) = x"
ROW_PROBE=ROW+"\n        QAVisibleProgress i"
PROBE='''
Private Sub QAVisibleProgress(ByVal i As Long)
    Dim h As Integer
    h=FreeFile
    Open QAVisibleProgressPath For Append As #h
    Print #h, Trim(Str(i))
    Close #h
End Sub
Private Function QAEncodeVisibleInput(ByRef counts As Variant, ByRef stones As Variant, ByRef hidden As Variant) As String
    Dim i As Long, j As Long, s As String
    For i=0 To 4: s=s & CStr(counts(i)) & Chr(9): Next i
    s=s & Chr(10)
    For i=1 To 7: s=s & CStr(hidden(i)) & Chr(9): Next i
    s=s & Chr(10)
    For i=1 To 46
        For j=1 To 5: s=s & CStr(stones(i,j)) & Chr(9): Next j
        s=s & Chr(10)
    Next i
    QAEncodeVisibleInput=s
End Function
Public Function QAPrepareVisible() As String
    Dim counts As Variant, stones As Variant, hidden As Variant
    If gateReady Or oracleStoneReady Then
        QAPrepareVisible="NOT_COLD"
        Exit Function
    End If
    counts=OracleWorkCounts("-15055671","-15055672")
    stones=OracleGetStoneTable()
    hidden=OracleBuildHidden(counts,stones)
    QAPrepareVisible=QAEncodeVisibleInput(counts,stones,hidden)
End Function
Private Sub QADecodeVisibleInput(ByVal raw As String, ByRef counts As Variant, ByRef stones As Variant, ByRef hidden As Variant)
    Dim rows As Variant, vals As Variant, i As Long, j As Long
    Dim cc(0 To 4) As String, hh(1 To 7) As String, ss(1 To 46,1 To 5) As String
    rows=Split(raw,Chr(10))
    vals=Split(rows(0),Chr(9))
    For i=0 To 4: cc(i)=vals(i): Next i
    vals=Split(rows(1),Chr(9))
    For i=1 To 7: hh(i)=vals(i-1): Next i
    For i=1 To 46
        vals=Split(rows(i+1),Chr(9))
        For j=1 To 5: ss(i,j)=vals(j-1): Next j
    Next i
    counts=cc: hidden=hh: stones=ss
End Sub
Public Function QARunVisible(ByVal raw As String, ByVal progressPath As String, ByVal useHoist As String) As String
    Dim counts As Variant, stones As Variant, hidden As Variant, result As Variant
    Dim i As Long, s As String
    QADecodeVisibleInput raw,counts,stones,hidden
    If QAEncodeVisibleInput(counts,stones,hidden) <> raw Then
        QARunVisible="INPUT_ROUNDTRIP_FAILED"
        Exit Function
    End If
    QAVisibleProgressPath=progressPath
    If useHoist="1" Then
        result=QAVisibleHoist(counts,stones,hidden)
    ElseIf useHoist="0" Then
        result=QAVisibleBaseline(counts,stones,hidden)
    Else
        QARunVisible="INVALID_MODE"
        Exit Function
    End If
    If QAEncodeVisibleInput(counts,stones,hidden) <> raw Then
        QARunVisible="INPUT_MUTATED"
        Exit Function
    End If
    For i=1 To 46: s=s & CStr(result(i)) & Chr(10): Next i
    QARunVisible=s
End Function
'''
def once(s,a,b):
    assert s.count(a)==1, ("ANCHOR",a)
    t=s.replace(a,b,1)
    assert t.count(b)==1 and t.replace(b,a,1)==s
    return t

def fn(s,name):
    a=re.findall(r"(?ms)^(?:Public|Private) Function "+name+r"\(.*?^End Function$",s)
    assert len(a)==1
    return a[0]

def clones(original):
    f=fn(original,"OracleBuildVisible")
    c=fn(original,"VisibleGrindCoeff")
    k=fn(original,"VisibleGrindKind")
    table="\n".join(x for x in c.splitlines() if re.match(r"\s+a\(\d",x))+"\n"+"\n".join(x for x in k.splitlines() if re.match(r"\s+k\(\d",x))+"\n"
    assert INIT=="    Dim a(1 To 11, 1 To 4) As Long, k(1 To 11) As Long\n"+table
    base=once(f,"Public Function OracleBuildVisible(","Private Function QAVisibleBaseline(")
    base=once(base,"    OracleBuildVisible = v","    QAVisibleBaseline = v")
    base=once(base,ROW,ROW_PROBE)
    cand=once(base,"Private Function QAVisibleBaseline(","Private Function QAVisibleHoist(")
    cand=once(cand,"    QAVisibleBaseline = v","    QAVisibleHoist = v")
    decl="    Dim p1 As String, p3 As String, p7 As String, x As String, oldX As String\n"
    cand=once(cand,decl,decl+INIT)
    for j in range(1,5): cand=once(cand,f"VisibleGrindCoeff(g,{j})",f"a(g,{j})")
    cand=once(cand,"VisibleGrindKind(g)","k(g)")
    back=cand
    for j in range(1,5): back=once(back,f"a(g,{j})",f"VisibleGrindCoeff(g,{j})")
    back=once(back,"k(g)","VisibleGrindKind(g)")
    back=once(back,decl+INIT,decl)
    back=once(back,"Private Function QAVisibleHoist(","Private Function QAVisibleBaseline(")
    back=once(back,"    QAVisibleHoist = v","    QAVisibleBaseline = v")
    assert back==base
    return base,cand

def inject(target,out):
    p=target/"Standard/Oracle.xba"
    original=p.read_bytes().decode("utf-8")
    base,cand=clones(original)
    s=once(original,"Option Explicit","Option Explicit"+GLOBALS)
    added="\n"+base+"\n"+cand+"\n"+PROBE
    s=once(s,MARK,added+MARK)
    restored=s.replace(added+MARK,MARK,1).replace("Option Explicit"+GLOBALS,"Option Explicit",1)
    assert restored==original
    p.write_bytes(s.encode("utf-8"))
    (out/"baseline-clone.bas").write_text(base)
    (out/"hoist-clone.bas").write_text(cand)
    (out/"injection.json").write_text(json.dumps(dict(original_blob=s5.sha(original.encode()),temporary_blob=s5.sha(s.encode()),reverse_diff_exact=True,clone_reverse_diff_exact=True,profile_only=True,baseline_assignments=94622,candidate_assignments=55),indent=2))

def fields(line,n):
    x=line.rstrip("\t").split("\t")
    assert len(x)==n and all(re.fullmatch(r"0|[1-9][0-9]*",v) for v in x)
    return list(map(int,x))

def decode(raw):
    rows=raw.splitlines()
    assert len(rows)==48
    counts=fields(rows[0],5); hidden=fields(rows[1],7)
    stones=[fields(r,5) for r in rows[2:]]
    assert counts==s5.work(-15055671,-15055672)
    assert all(1<=v<=M for v in hidden+[v for r in stones for v in r])
    return counts,hidden,stones

def expected(raw):
    counts,hidden,stones=decode(raw)
    # Independent integer recurrence, independently listed prime sequence.
    primes=[3,5,7,11,13,17,19,23,29,31,37,41,43,47]
    v=[]
    def t(slot): return v[slot-1] if slot>=1 else hidden[-slot]
    def save(x): return 1+(x-1)%M
    for i,row in enumerate(stones,1):
        p1,p3,p7=t(i-1),t(i-3),t(i-7)
        x=save(sum(a*b for a,b in zip(row,counts))+p1+3*p3+5*p7+i)
        for g in range(11):
            a,b,c,d=primes[g:g+4]
            x=save(x*x+a*x+b*p1+c*p3+d*p7+row[g%5])
        v.append(x)
    return v

def outputs(raw):
    rows=raw.splitlines()
    assert len(rows)==46
    v=[fields(r,1)[0] for r in rows]
    assert all(1<=x<=M for x in v)
    return v

def run(basic,out):
    out.mkdir(parents=True,exist_ok=False)
    s5.preflight(basic)
    (out/"source-locks.json").write_text(json.dumps(s5.LOCKS,indent=2))
    with tempfile.TemporaryDirectory(prefix="pc-basic-visible-ab-") as root:
        profile=pathlib.Path(root)/"profile"
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        s5.close_managed_office(office,proc,ctx)
        target=profile/"user/basic"
        if target.exists(): shutil.rmtree(target)
        shutil.copytree(basic,target)
        inject(target,out)
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        tainted=False
        times={}
        try:
            provider=ctx.ServiceManager.createInstanceWithContext("com.sun.star.script.provider.MasterScriptProviderFactory",ctx).createScriptProvider("")
            def call(label,name,limit,args,check,progress=None):
                nonlocal tainted
                receipt=out/(label+".call.json")
                expired=threading.Event()
                start=time.monotonic_ns()
                def watchdog():
                    expired.set(); s5.kill_owned_office_group(proc)
                def record(status,error=None):
                    receipt.write_text(json.dumps(dict(status=status,name=name,limit_s=limit,elapsed_s=(time.monotonic_ns()-start)/1e9,watchdog=expired.is_set(),error=error,rows=progress.read_text().splitlines() if progress and progress.exists() else []),indent=2))
                timer=threading.Timer(limit,watchdog); timer.daemon=True
                record("STARTED"); timer.start()
                try:
                    value=provider.getScript("vnd.sun.star.script:Standard.Oracle."+name+"?language=Basic&location=application").invoke(args,(),())[0]
                except Exception as e:
                    tainted=True; record("NATIVE_ERROR",repr(e)); raise
                finally:
                    timer.cancel(); timer.join()
                elapsed=(time.monotonic_ns()-start)/1e9
                if expired.is_set():
                    tainted=True; record("WATCHDOG_TIMEOUT"); raise TimeoutError(label)
                assert isinstance(value,str) and 0<len(value)<65536
                (out/(label+".tsv")).write_text(value)
                try:
                    check(value)
                    if progress: assert progress.read_text().splitlines()==[str(i) for i in range(1,47)]
                except Exception as e:
                    record("INVALID_RETURN",repr(e)); raise
                times[label]=elapsed; record("RETURNED")
                return value
            raw=call("prepare","QAPrepareVisible",120,(),decode)
            want=expected(raw)
            (out/"python-expected.tsv").write_text("\n".join(map(str,want))+"\n")
            pa=out/"baseline.rows.txt"; pb=out/"hoist.rows.txt"
            a=call("baseline","QARunVisible",180,(raw,str(pa.resolve()),"0"),outputs,pa)
            b=call("hoist","QARunVisible",180,(raw,str(pb.resolve()),"1"),outputs,pb)
            assert outputs(a)==outputs(b)==want,"VISIBLE_DIFFERENTIAL"
            (out/"report.json").write_text(json.dumps(dict(rows=46,all_exact=True,independent_python=True,input_immutable=True,input_sha256=hashlib.sha256(raw.encode()).hexdigest(),timings=times,baseline_assignments_static=94622,candidate_assignments_static=55,timing_scope="single sequential pair including identical serialization, UNO and progress writes; not controlled benchmark",source_locks=s5.LOCKS,head=os.environ.get("GITHUB_SHA","LOCAL"),stage5_accepted=False,production_changed=False),indent=2))
        finally:
            s5.close_managed_office(office,proc,ctx,tainted=tainted)
    s5.preflight(basic)
    (out/"status.txt").write_text("VISIBLE_SHADOW_EQUIVALENCE_PASS_NOT_STAGE5_ACCEPTANCE\n")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--basic-dir",type=pathlib.Path,required=True)
    p.add_argument("--output-dir",type=pathlib.Path,required=True)
    a=p.parse_args(); out=a.output_dir.resolve()
    try: run(a.basic_dir.resolve(),out)
    except Exception:
        out.mkdir(parents=True,exist_ok=True); (out/"error.txt").write_text(traceback.format_exc()); raise
    finally:
        with (out/"SHA256SUMS").open("w") as f:
            for x in sorted(out.iterdir()):
                if x.is_file() and x.name!="SHA256SUMS": f.write(hashlib.sha256(x.read_bytes()).hexdigest()+"  "+x.name+"\n")
if __name__=="__main__": main()
