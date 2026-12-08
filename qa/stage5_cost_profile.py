#!/usr/bin/env python3
"""ਇੱਕ ਸੀਮਾਬੱਧ ਦਿਖਣਯੋਗ ਲਾਗਤ ਜਾਂਚ; ਉਤਪਾਦਨ ਜਾਂ Stage5 ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।"""
import argparse, collections, hashlib, json, os, pathlib, re, shutil, tempfile, threading, time, traceback, zipfile
import stage5_visible_shadow_ab as v
from stage5_first_sauce_trace import calibrate

s5, office = v.s5, v.office
ARCHIVE_SHA = "fdcbf8ff362dfec6fba6e369db7d9f3c15383a31a9ac9adca1cef9afe1112555"
INPUT_SHA = "548b21667c1c2cd8e312854d28db50748b5d571d066e81a0f404dc560611dc43"
RESULT_SHA = "812984608fb236bbb6258522ae9c1aa545373f40405a47bf0453ac03fbcbd1fb"

def sha(b): return hashlib.sha256(b).hexdigest()
def frozen(path, out):
    raw=path.read_bytes()
    assert len(raw)==12393 and sha(raw)==ARCHIVE_SHA
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(names)==len(set(names))==17 and z.testzip() is None
        entries=[x.split("  ",1) for x in z.read("SHA256SUMS").decode("ascii").splitlines()]
        assert len(entries)==16 and len({n for h,n in entries})==16
        assert {n for h,n in entries}==set(names)-{"SHA256SUMS"}
        assert all(sha(z.read(n))==h for h,n in entries)
        assert json.loads(z.read("source-locks.json"))==s5.LOCKS
        data=z.read("prepare.tsv")
        assert len(data)==8703 and sha(data)==INPUT_SHA
        want=v.expected(data.decode("ascii"))
        assert all(v.outputs(z.read(n).decode("ascii"))==want for n in ("baseline.tsv","hoist.tsv","python-expected.tsv"))
        assert sha(z.read("python-expected.tsv"))==RESULT_SHA
        assert json.loads(z.read("report.json"))["all_exact"] is True
    (out/"frozen-input.tsv").write_bytes(data)
    (out/"python-expected.tsv").write_text("\n".join(map(str,want))+"\n")
    return data.decode("ascii"),want

HELPERS = r'''
Public Sub QACostEvent(ByVal evt As String, ByVal detail As String)
    Dim h As Integer
    h=FreeFile
    Open "__COST_PATH__" For Append As #h
    Print #h, evt & Chr(9) & detail
    Close #h
End Sub
Public Function QACostClock() As String
    QACostEvent "CLOCK_0", "0"
    Wait 300
    QACostEvent "CLOCK_1", "300"
    Wait 600
    QACostEvent "CLOCK_2", "600"
    QACostClock="CLOCK_OK"
End Function
Private Function QACostSquare(ByVal x As String) As String
    QACostEvent "SQUARE+", CStr(Len(x))
    QACostSquare=OracleSquare(x)
    QACostEvent "SQUARE-", ""
End Function
Private Function QACostMul(ByVal x As String, ByVal y As String) As String
    QACostEvent "MUL+", CStr(Len(x)) & "," & CStr(Len(y))
    QACostMul=BI_Mul(x,y)
    QACostEvent "MUL-", ""
End Function
Private Function QACostMulSmall(ByVal x As String, ByVal y As Long) As String
    QACostEvent "MUL+", CStr(Len(x)) & "," & CStr(Len(CStr(y)))
    QACostMulSmall=BI_MulSmall(x,y)
    QACostEvent "MUL-", ""
End Function
Private Function QACostSave(ByVal x As String) As String
    QACostEvent "SAVE+", CStr(Len(x))
    QACostSave=BI_Save(x)
    QACostEvent "SAVE-", ""
End Function
'''
def inject(target,out):
    v.inject(target,out)
    p=target/"Standard/Oracle.xba"
    original=p.read_text()
    base=v.fn(original,"QAVisibleBaseline")
    prof=base
    for a,b in (("OracleSquare","QACostSquare"),("BI_MulSmall","QACostMulSmall"),("BI_Mul","QACostMul"),("BI_Save","QACostSave")):
        prof=re.sub(r"\b"+a+r"\(",b+"(",prof)
    recovered=prof
    for a,b in (("QACostSquare","OracleSquare"),("QACostMulSmall","BI_MulSmall"),("QACostMul","BI_Mul"),("QACostSave","BI_Save")):
        recovered=re.sub(r"\b"+a+r"\(",b+"(",recovered)
    assert recovered==base
    assert prof.count("QACostSquare(")==1 and prof.count("QACostSave(")==2
    path=str((out/"cost-events.tsv").resolve())
    assert not any(x in path for x in ('"','\n','\r'))
    helper=HELPERS.replace("__COST_PATH__",path)
    square_before='    OracleSquare = BI_Mul(x, x)'
    square_after='    QACostEvent "SQUARE_MUL+", CStr(Len(x)) & "," & CStr(Len(x))\n'+square_before+'\n    QACostEvent "SQUARE_MUL-", ""'
    modified=v.once(original,base,prof)
    modified=v.once(modified,square_before,square_after)
    modified=v.once(modified,v.MARK,helper+v.MARK)
    assert modified.replace(helper+v.MARK,v.MARK,1).replace(square_after,square_before,1).replace(prof,base,1)==original
    p.write_text(modified)
    q=target/"Standard/BigInt.xba"
    original_bi=q.read_text()
    before='    BI_Save = BI_Add(BI_RegularMod(BI_Sub(x, "1"), BI_M), "1")'
    after='''    Dim qaX As String, qaR As String
    qaX = BI_Sub(x, "1")
    Oracle.QACostEvent "REGMOD+", CStr(Len(qaX)) & "," & CStr(Len(BI_M))
    qaR = BI_RegularMod(qaX, BI_M)
    Oracle.QACostEvent "REGMOD-", ""
    BI_Save = BI_Add(qaR, "1")'''
    modified_bi=v.once(original_bi,before,after)
    assert modified_bi.replace(after,before,1)==original_bi
    q.write_text(modified_bi)
    (out/"cost-injection.json").write_text(json.dumps({"profile_only":True,"reverse_exact":True,"oracle_before":sha(original.encode()),"oracle_after":sha(modified.encode()),"bigint_before":sha(original_bi.encode()),"bigint_after":sha(modified_bi.encode())},indent=2))

class Observer:
    def __init__(self,path):
        self.path=path; self.offset=0; self.pending=b""; self.records=[]; self.previous=time.monotonic_ns()
        self.stop=threading.Event(); self.lock=threading.Lock(); self.error=None
        self.thread=threading.Thread(target=self.loop,daemon=True)
    def poll(self):
        with self.lock:
            before=time.monotonic_ns()
            if self.path.exists():
                with self.path.open("rb") as f:
                    f.seek(self.offset); raw=f.read(524289-self.offset)
                self.offset+=len(raw)
                assert self.offset<=524288
                self.pending+=raw
            after=time.monotonic_ns()
            parts=self.pending.split(b"\n"); self.pending=parts.pop()
            for line in parts:
                self.records.append({"seq":len(self.records)+1,"raw":line.rstrip(b"\r").decode("ascii"),"lower_ns":self.previous,"upper_ns":after,"poll_batch_size":len(parts)})
            # ਭਾਗਵਾਰ ਪੜ੍ਹੀ ਲਾਈਨ ਦੀ ਹੇਠਲੀ ਹੱਦ ਨਾ ਗੁਆਓ।
            if not self.pending: self.previous=before
    def loop(self):
        try:
            while not self.stop.is_set():
                self.poll(); self.stop.wait(.002)
        except Exception as e: self.error=repr(e)
    def finish(self):
        self.stop.set(); self.thread.join(3)
        assert not self.thread.is_alive()
        self.poll()
        assert self.error is None and not self.pending
        return self.records

def summarize(records):
    clock=calibrate(records[:3])
    stack=[]; groups=collections.defaultdict(list)
    parents={"SQUARE":None,"MUL":None,"SAVE":None,"SQUARE_MUL":"SQUARE","REGMOD":"SAVE"}
    for r in records[3:]:
        event,detail=r["raw"].split("\t",1)
        name,sign=event[:-1],event[-1:]
        assert name in parents
        if sign=="+":
            assert (stack[-1][0] if stack else None)==parents[name]
            dims=tuple(map(int,detail.split(",")))
            assert len(dims)==(1 if name in ("SQUARE","SAVE") else 2) and all(1<=d<=100 for d in dims)
            stack.append((name,r,dims))
        else:
            assert sign=="-" and not detail and stack and stack[-1][0]==name
            _,a,dims=stack.pop()
            lo=max(0,r["lower_ns"]-a["upper_ns"]); hi=r["upper_ns"]-a["lower_ns"]
            assert hi>=lo
            groups[name].append((lo,hi,dims))
    assert not stack
    expected={"SQUARE":506,"SQUARE_MUL":506,"SAVE":552,"REGMOD":552,"MUL":2346}
    assert {k:len(a) for k,a in groups.items()}==expected, {k:len(a) for k,a in groups.items()}
    metrics={}
    for k,rows in groups.items():
        hist=collections.Counter("x".join(map(str,t[2])) for t in rows)
        metrics[k]={"calls":len(rows),"inclusive_lower_s":sum(x[0] for x in rows)/1e9,"inclusive_upper_s":sum(x[1] for x in rows)/1e9,"operand_string_lengths":dict(sorted(hist.items()))}
    for outer,inner in (("SQUARE","SQUARE_MUL"),("SAVE","REGMOD")):
        a,b=metrics[outer],metrics[inner]
        a["exclusive_lower_s"]=max(0,a["inclusive_lower_s"]-b["inclusive_upper_s"])
        a["exclusive_upper_s"]=max(0,a["inclusive_upper_s"]-b["inclusive_lower_s"])
    return clock,metrics

def run(basic,out,archive):
    out.mkdir(parents=True,exist_ok=False); s5.preflight(basic)
    raw,want=frozen(archive,out)
    (out/"source-locks.json").write_text(json.dumps(s5.LOCKS,indent=2))
    with tempfile.TemporaryDirectory(prefix="pc-basic-cost-") as temp:
        profile=pathlib.Path(temp)/"profile"
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        s5.close_managed_office(office,proc,ctx)
        target=profile/"user/basic"
        if target.exists(): shutil.rmtree(target)
        shutil.copytree(basic,target); inject(target,out)
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        observer=Observer(out/"cost-events.tsv"); observer.thread.start()
        tainted=False
        try:
            provider=ctx.ServiceManager.createInstanceWithContext("com.sun.star.script.provider.MasterScriptProviderFactory",ctx).createScriptProvider("")
            def call(name,limit,args):
                nonlocal tainted
                expired=threading.Event(); start=time.monotonic_ns()
                def watchdog():
                    expired.set(); s5.kill_owned_office_group(proc)
                timer=threading.Timer(limit,watchdog); timer.daemon=True
                receipt=out/(name+".call.json")
                receipt.write_text(json.dumps({"status":"STARTED","limit_s":limit}))
                timer.start()
                try:
                    value=provider.getScript("vnd.sun.star.script:Standard.Oracle."+name+"?language=Basic&location=application").invoke(args,(),())[0]
                    assert not expired.is_set()
                except BaseException as e:
                    tainted=True
                    receipt.write_text(json.dumps({"status":"ERROR","watchdog":expired.is_set(),"error":repr(e),"elapsed_s":(time.monotonic_ns()-start)/1e9}))
                    raise
                finally:
                    timer.cancel(); timer.join()
                receipt.write_text(json.dumps({"status":"RETURNED","watchdog":False,"elapsed_s":(time.monotonic_ns()-start)/1e9}))
                return value
            assert call("QACostClock",15,())=="CLOCK_OK"
            progress=out/"rows.txt"
            result=call("QARunVisible",180,(raw,str(progress.resolve()),"0"))
            assert isinstance(result,str) and v.outputs(result)==want
            assert progress.read_text().splitlines()==[str(i) for i in range(1,47)]
            (out/"actual.tsv").write_text(result)
        finally:
            try:
                records=observer.finish()
                (out/"observed.json").write_text(json.dumps(records,separators=(",",":")))
            finally:
                s5.close_managed_office(office,proc,ctx,tainted=tainted)
    clock,metrics=summarize(records); s5.preflight(basic)
    (out/"report.json").write_text(json.dumps({"rows":46,"exact":True,"clock":clock,"metrics":metrics,"input_sha256":INPUT_SHA,"head":os.environ.get("GITHUB_SHA"),"scope":"ਫਲੱਸ਼ ਕੀਤੀਆਂ ਲਾਈਨਾਂ ਦੀਆਂ ਹੱਦਾਂ; ਲਿਖਤ ਦੀ ਲਾਗਤ ਸ਼ਾਮਲ; REGMOD ਅੰਦਰਲੇ ਗੁਣਨ ਵੱਖਰੇ ਨਹੀਂ ਮਾਪੇ; ਤੇਜ਼ੀ ਦਾ ਦਾਅਵਾ ਨਹੀਂ।","production_changed":False,"stage5_accepted":False},ensure_ascii=False,indent=2))
    (out/"status.txt").write_text("COST_DIAGNOSTIC_PASS_NOT_STAGE5_ACCEPTANCE\n")

def main():
    p=argparse.ArgumentParser()
    for name in ("basic-dir","output-dir","archive"): p.add_argument("--"+name,type=pathlib.Path,required=True)
    a=p.parse_args(); out=a.output_dir.resolve()
    try: run(a.basic_dir.resolve(),out,a.archive.resolve())
    except BaseException:
        out.mkdir(parents=True,exist_ok=True); (out/"error.txt").write_text(traceback.format_exc()); raise
    finally:
        with (out/"SHA256SUMS").open("w") as f:
            for x in sorted(out.iterdir()):
                if x.is_file() and x.name!="SHA256SUMS": f.write(sha(x.read_bytes())+"  "+x.name+"\n")
if __name__=="__main__": main()
