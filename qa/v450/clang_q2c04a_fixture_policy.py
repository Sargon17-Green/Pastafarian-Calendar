"""Q2C04a: closed, synthetic monitor-policy fixtures. No process creation API."""
import collections,hashlib,io,json,pathlib,struct,sys,zipfile

W=pathlib.PureWindowsPath
ROOT=r"C:\Program Files\LLVM\bin\clang-cl.exe"
SYS=r"C:\Windows\System32"
ROOT_PIN=(101879296,"57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c")
NORMAL_NAMES={"advapi32.dll","bcrypt.dll","combase.dll","kernel32.dll","kernelbase.dll","msvcp_win.dll","msvcrt.dll","ntdll.dll","oleaut32.dll","rpcrt4.dll","sechost.dll","ucrtbase.dll","version.dll"}
DELAY_NAMES={"ole32.dll","shell32.dll"}
FORBIDDEN_NEW={"shunimpl.dll","ieframe.dll","mswsock.dll","schedcli.dll"}
GATE="aa36a4524ae80ef17cd7c97982869bb55850adeb"
CAP=262144

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def load(b):return json.loads(b.decode("utf-8-sig"))
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
def archive(data,n,digest,members):
    need(len(data)==n and sha(data)==digest,"archive identity")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        need(len(z.namelist())==len(members) and set(z.namelist())==set(members),"member set")
        need(sum(x.file_size for x in z.infolist())<=16*1024*1024 and z.testzip() is None,"archive bounds or CRC")
        rows={k:z.read(k) for k in members}
    receipts=load(rows["hashes.json"])
    pins={W(r["Path"]).name:r["Hash"].lower() for r in receipts}
    need(len(pins)==len(receipts) and set(pins)==set(members)-{"hashes.json"},"hash manifest coverage")
    for name,h in pins.items():need(sha(rows[name])==h,"member pin "+name)
    return rows
def proposed_pins(closed_data,symbol_data):
    c=archive(closed_data,375841,"329f4aa7d4538ef73b7afa7c6735223ef3e14114b1f83d961a6bec80423bf6f0",["fixture-tests.json","hashes.json","closed-manifest.json","suite.json","upstream-inventory.zip"])
    s=archive(symbol_data,62290,"aff3e3fad3cbd778b629e969fa72e56a4858460995e27af0217d066504194a01",["candidate-name-map.json","forwarder-targets.json","hashes.json","file-observations.json","root-import-symbol-traces.json","suite.json","unresolved-delay-review.json"])
    n=archive(c["upstream-inventory.zip"],374032,"33e604daa5eec7891abfc515e5f16c78c90abe599d8ea5f115a332a1ddb84537",["candidate-manifest.json","header-namespaces.json","pe-candidates.json","suite.json","hashes.json"])
    need(sha(c["closed-manifest.json"])=="f932d3f5c8cc1c61293c7d68fbead0db7c3e299037f8575d56e04ef79ea1d233","closed manifest pin")
    closed=load(c["closed-manifest.json"])
    need(closed["execution_gate_open"] is False and closed["runtime_module_admission"]=="NOT_AUTHORIZED" and closed["image_version"]=="20261207.389.1","closed manifest scope")
    need(sha(n["pe-candidates.json"])=="3451f3a9aced66375a7434f2badccba1a190a8d49ba18525c9e457005100bd47","PE census pin")
    pe=load(n["pe-candidates.json"])
    files={r["path"].casefold():r for r in pe["files"]}
    need(len(files)==326 and len(pe["edges"])==12311 and len(pe["unresolved"])==91,"census dimensions")
    graph=collections.defaultdict(set)
    for r in pe["edges"]:
        a=r["from"].casefold();targets={v.casefold() for v in r["candidates"]}
        need(a in files and targets<=files.keys(),"unknown edge endpoint")
        if r["kind"]=="import":graph[a].update(targets)
    seen=set();todo=[ROOT.casefold()]
    while todo:
        a=todo.pop()
        if a in seen:continue
        seen.add(a);todo.extend(graph[a]-seen)
    need(seen=={ROOT.casefold()}|{(SYS+"\\"+v).casefold() for v in NORMAL_NAMES},"ordinary graph drift")
    traced=set();rows=load(s["root-import-symbol-traces.json"])
    need(len(rows)==189,"root trace count")
    for row in rows:
        leaves=row["trace"]["leaves"]
        need(len(leaves)==1 and leaves[0]["status"]=="DIRECT_CANDIDATE","root terminal trace")
        for path,symbol in leaves[0]["chain"]:
            key=path.casefold();need(key in files,"new trace path");traced.add(key)
    union=seen|traced
    need(union==seen|{(SYS+"\\"+v).casefold() for v in DELAY_NAMES} and len(union)==16,"proposal drift")
    need(not any(W(x).name.casefold() in FORBIDDEN_NEW for x in union),"new observation admission")
    pins={k:{"path":files[k]["path"],"size":files[k]["size"],"sha256":files[k]["sha256"],"reason":"ordinary graph candidate" if k in seen else "direct delay root trace candidate"} for k in sorted(union)}
    need((pins[ROOT.casefold()]["size"],pins[ROOT.casefold()]["sha256"])==ROOT_PIN,"compiler identity")
    return pins,closed

class FixtureMonitor:
    """Synthetic policy only. Does not monitor, launch, resume, or terminate real processes."""
    def __init__(self,pins,mode="SYNTHETIC_FIXTURE_ONLY",execution_gate_open=False):
        need(mode=="SYNTHETIC_FIXTURE_ONLY" and execution_gate_open is False,"closed fixture scope")
        need(len(pins)==16 and set(pins)=={ROOT.casefold()}|{(SYS+"\\"+n).casefold() for n in NORMAL_NAMES|DELAY_NAMES},"proposal key set")
        self.pins=pins;self.phase="NEW";self.failed=False;self.bytes=0;self.modules={};self.worker=None;self.compiler=None;self.last=-1
    def _event(self,event,**d):
        need(not self.failed and self.phase!="DONE","terminal monitor")
        t=d.pop("ms")
        need(type(t) is int and self.last<=t<=30000,"clock or compile deadline")
        self.last=t
        if event=="preflight":
            need(self.phase=="NEW" and all(d.get(k) is True for k in ("source","namespace","pins","acl","clean_environment","exact_argv","closed_gate")),"preflight evidence")
            self.phase="PREFLIGHT"
        elif event=="worker":
            need(self.phase=="PREFLIGHT" and type(d["pid"]) is int and d["pid"]>0 and d["outer_active"]==[d["pid"]] and d["outer_total"]==1,"worker accounting")
            self.worker=d["pid"];self.phase="WORKER"
        elif event=="create":
            need(self.phase=="WORKER" and type(d["pid"]) is int and d["pid"]>0 and d["pid"]!=self.worker and d["suspended"] is True,"suspended compiler")
            self.compiler=d["pid"]
            need(d["outer_active"]==[self.worker,self.compiler] and d["outer_total"]==2 and d["inner_active"]==[self.compiler] and d["inner_total"]==1,"create accounting")
            self._image(d,root=True)
            self.phase="CREATED"
        elif event=="resume":
            need(self.phase=="CREATED" and d["outer_ack"] is True and d["pid"]==self.compiler,"resume handshake")
            self.phase="RUNNING"
        elif event=="sample":
            need(self.phase=="RUNNING" and set(d["outer_active"])=={self.worker,self.compiler} and len(d["outer_active"])==2 and d["outer_total"]==2 and d["inner_active"]==[self.compiler] and d["inner_total"]==1,"unexpected process/accounting")
        elif event=="load":
            need(self.phase=="RUNNING","load phase")
            self._image(d,root=False)
        elif event=="unload":
            need(self.phase=="RUNNING" and d["pid"]==self.compiler and d["base"] in self.modules and self.modules[d["base"]]!=ROOT.casefold(),"unload identity")
            del self.modules[d["base"]]
        elif event=="output":
            need(self.phase=="RUNNING" and type(d["bytes"]) is int and d["bytes"]>=0,"output event")
            self.bytes+=d["bytes"];need(self.bytes<=CAP,"combined output cap")
        elif event=="exit":
            need(self.phase=="RUNNING" and d["pid"]==self.compiler and type(d["code"]) is int and d["code"]==0,"compiler exit")
            need(d["inner_active"]==[] and d["inner_total"]==1,"inner final accounting")
            need(d["diagnostic_rejected"] is False and d["ordinary_amd64_coff_verified"] is True and d["object_count"]==1,"compile receipt/COFF")
            self.phase="EXITED"
        elif event=="cleanup":
            need(self.phase=="EXITED" and d["outer_active"]==[] and d["outer_total"]==2 and d["worker_exit"]==0 and d["pipe_eof"] is True and d["owned_handles"]==0 and d["residual_handles_ok"] is True,"cleanup evidence")
            self.phase="DONE"
        else:raise ValueError("unknown event")
    def _image(self,d,root):
        need(d["pid"]==self.compiler and d["file_handle_evidence"] is True and d["file_identity_stable"] is True,"image identity evidence")
        path=d["path"];key=path.casefold()
        need(key in self.pins and path==self.pins[key]["path"],"exact candidate image path")
        need((key==ROOT.casefold())==root,"root image role")
        pin=self.pins[key]
        need(type(d["size"]) is int and d["size"]==pin["size"] and d["sha256"]==pin["sha256"],"image pin")
        need(type(d["base"]) is int and d["base"]>0 and d["base"]%65536==0 and d["base"] not in self.modules and key not in self.modules.values(),"image base/duplicate")
        self.modules[d["base"]]=key
    def event(self,event,**d):
        try:self._event(event,**d)
        except Exception:self.failed=True;self.phase="REJECTED";raise

def fixtures(pins):
    passed=[]
    pre={k:True for k in ("source","namespace","pins","acl","clean_environment","exact_argv","closed_gate")}
    def image(name,base):
        p=pins[name.casefold()]
        return {"pid":102,"path":p["path"],"size":p["size"],"sha256":p["sha256"],"base":base,"file_handle_evidence":True,"file_identity_stable":True}
    def start(resume=True):
        m=FixtureMonitor(pins)
        m.event("preflight",ms=0,**pre)
        m.event("worker",ms=1,pid=101,outer_active=[101],outer_total=1)
        m.event("create",ms=2,suspended=True,outer_active=[101,102],outer_total=2,inner_active=[102],inner_total=1,**image(ROOT,65536))
        if resume:m.event("resume",ms=3,outer_ack=True,pid=102)
        return m
    def good_exit(m):
        m.event("exit",ms=10,pid=102,code=0,inner_active=[],inner_total=1,diagnostic_rejected=False,ordinary_amd64_coff_verified=True,object_count=1)
    def good_cleanup(m):
        m.event("cleanup",ms=11,outer_active=[],outer_total=2,worker_exit=0,pipe_eof=True,owned_handles=0,residual_handles_ok=True)
    def bad(name,fn,m=None):
        try:fn()
        except (ValueError,KeyError,TypeError):
            if m is not None:need(m.failed and m.phase=="REJECTED","failure not latched")
            passed.append(name);return
        raise AssertionError("negative fixture accepted: "+name)
    m=start();m.event("load",ms=4,**image(SYS+r"\kernel32.dll",131072));m.event("unload",ms=5,pid=102,base=131072)
    m.event("output",ms=6,bytes=CAP);good_exit(m);good_cleanup(m)
    need(m.phase=="DONE" and not m.failed,"positive fixture");passed.append("positive_bounded_lifecycle")
    bad("execution_gate_open",lambda:FixtureMonitor(pins,execution_gate_open=True))
    bad("live_mode",lambda:FixtureMonitor(pins,mode="LIVE"))
    m=FixtureMonitor(pins);bad("acl_missing",lambda:m.event("preflight",ms=0,**{**pre,"acl":False}),m)
    m=start(False);bad("resume_without_ack",lambda:m.event("resume",ms=3,outer_ack=False,pid=102),m)
    for name,changes in [("third_outer_process",{"outer_active":[101,102,103],"outer_total":3}),("hidden_exited_child",{"outer_total":3}),("inner_child",{"inner_active":[102,103],"inner_total":2}),("inner_lifetime_child",{"inner_total":2}),("wrong_worker",{"outer_active":[999,102]})]:
        m=start();row={"outer_active":[101,102],"outer_total":2,"inner_active":[102],"inner_total":1};row.update(changes)
        bad(name,lambda:m.event("sample",ms=4,**row),m)
    for name,changes in [("wrong_hash",{"sha256":"0"*64}),("wrong_size",{"size":1}),("untrusted_handle",{"file_handle_evidence":False}),("unstable_identity",{"file_identity_stable":False}),("wrong_pid",{"pid":999}),("alternate_path",{"path":r"C:\Other\kernel32.dll"}),("unlisted_module",{"path":SYS+r"\ieframe.dll"}),("root_reloaded",{"path":ROOT}),("duplicate_base",{"base":65536})]:
        m=start();row=image(SYS+r"\kernel32.dll",131072);row.update(changes)
        bad(name,lambda:m.event("load",ms=4,**row),m)
    m=start();m.event("load",ms=4,**image(SYS+r"\kernel32.dll",131072));bad("duplicate_module",lambda:m.event("load",ms=5,**image(SYS+r"\kernel32.dll",196608)),m)
    m=start();bad("unknown_unload",lambda:m.event("unload",ms=4,pid=102,base=196608),m)
    m=start();bad("output_overflow",lambda:m.event("output",ms=4,bytes=CAP+1),m)
    m=start();bad("deadline",lambda:m.event("output",ms=30001,bytes=0),m)
    m=start();bad("clock_regression",lambda:m.event("output",ms=2,bytes=0),m)
    for name,changes in [("nonzero_exit",{"code":1}),("not_coff",{"ordinary_amd64_coff_verified":False}),("extra_object",{"object_count":2}),("diagnostic_reject",{"diagnostic_rejected":True}),("inner_final_child",{"inner_total":2})]:
        m=start();row={"pid":102,"code":0,"inner_active":[],"inner_total":1,"diagnostic_rejected":False,"ordinary_amd64_coff_verified":True,"object_count":1};row.update(changes)
        bad(name,lambda:m.event("exit",ms=10,**row),m)
    for name,changes in [("cleanup_handle_leak",{"owned_handles":1}),("cleanup_pipe_open",{"pipe_eof":False}),("cleanup_active_child",{"outer_active":[103]}),("cleanup_lifetime_child",{"outer_total":3}),("cleanup_residual_bad",{"residual_handles_ok":False}),("worker_exit_bad",{"worker_exit":1})]:
        m=start();good_exit(m);row={"outer_active":[],"outer_total":2,"worker_exit":0,"pipe_eof":True,"owned_handles":0,"residual_handles_ok":True};row.update(changes)
        bad(name,lambda:m.event("cleanup",ms=11,**row),m)
    m=start();bad("unknown_event",lambda:m.event("other",ms=4),m);bad("failure_latched",lambda:m.event("output",ms=5,bytes=0),m)
    return passed

def main():
    repo,closed,symbol,out=map(pathlib.Path,sys.argv[1:])
    suite={"status":"FAIL","compiler_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"execution_gate_open":False,"runtime_module_admission":"NOT_AUTHORIZED","live_monitor_tested":False}
    try:
        need(blob((repo/"qa/v450/compile_approval_gate.json").read_bytes())==GATE,"legacy gate pin")
        pins,manifest=proposed_pins(closed.read_bytes(),symbol.read_bytes())
        save(out/"proposed-module-pins.json",{"status":"FIXTURE_ONLY_PROPOSAL_NOT_RUNTIME_ADMISSION","execution_gate_open":False,"pins":list(pins.values()),"ordinary_count":14,"additional_direct_delay_count":2,"unresolved_delay_edges":91,"unresolved_forwarders":4,"new_observations_admitted":0})
        passed=fixtures(pins)
        save(out/"fixture-tests.json",{"status":"PASS","count":len(passed),"passed":passed,"scope":"Synthetic event records; asserted ACL, COFF, handle and process evidence flags are fixture inputs, not live measurements."})
        suite.update({"status":"Q2C04A_FIXTURE_POLICY_PASS_NOT_LIVE_MONITOR_QUALIFICATION","fixture_count":len(passed),"candidate_pins":len(pins),"limits":manifest["limits"]})
    except Exception as e:suite["error"]=repr(e);raise
    finally:save(out/"suite.json",suite)
if __name__=="__main__":main()
