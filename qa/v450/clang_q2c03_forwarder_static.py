"""Q2C03 static symbol census; no compiler or target module loading."""
import collections,hashlib,io,json,os,pathlib,re,stat,sys,time,zipfile

START=time.monotonic()
LIMIT=180
MAX_BYTES=768*1024*1024
MAX_FILES=400
TOTAL=0
W=pathlib.PureWindowsPath
SYS=pathlib.Path(r"C:\Windows\System32")
BIN=pathlib.Path(r"C:\Program Files\LLVM\bin")
CLANG=BIN/"clang-cl.exe"
OUTER_SHA="329f4aa7d4538ef73b7afa7c6735223ef3e14114b1f83d961a6bec80423bf6f0"
NESTED_SHA="33e604daa5eec7891abfc515e5f16c78c90abe599d8ea5f115a332a1ddb84537"
PE_SHA="3451f3a9aced66375a7434f2badccba1a190a8d49ba18525c9e457005100bd47"
PARSERS={"pe_inventory.py":"305d668d5cf9c8ffba016523399b5bf7b7a1c858","pe_symbols_v431.py":"bc29aae029b79f1b348bcedbcea8f7437c43bf40"}

def need(ok,msg):
    if not ok:raise ValueError(msg)
def guard():
    if time.monotonic()-START>=LIMIT:raise TimeoutError("static probe deadline")
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode("ascii")+b"\0"+b).hexdigest()
def save(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
def read(p):
    global TOTAL
    guard()
    p=pathlib.Path(p)
    for q in (p,*p.parents):
        st=q.lstat()
        need(not stat.S_ISLNK(st.st_mode) and not(getattr(st,"st_file_attributes",0)&0x400),"reparse/symlink "+str(q))
    before=p.stat()
    ident=lambda st:(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
    need(stat.S_ISREG(before.st_mode) and 0<before.st_size<=128*1024*1024 and TOTAL+before.st_size<=MAX_BYTES,"file/read budget "+str(p))
    with p.open("rb") as f:
        need(ident(os.fstat(f.fileno()))==ident(before),"opened identity drift")
        b=f.read(before.st_size+1)
        need(ident(os.fstat(f.fileno()))==ident(before),"handle identity drift")
    need(len(b)==before.st_size and ident(p.stat())==ident(before),"read identity drift")
    TOTAL+=len(b);guard()
    return b
def archive(data,expected,n,members):
    need(len(data)==n and sha(data)==expected,"archive pin")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        need(len(z.namelist())==len(members) and set(z.namelist())==set(members),"archive names")
        need(sum(x.file_size for x in z.infolist())<=16*1024*1024,"archive expansion budget")
        need(z.testzip() is None,"archive CRC")
        result={k:z.read(k) for k in members}
    rows=json.loads(result["hashes.json"].decode("utf-8-sig"))
    check={W(x["Path"]).name:x["Hash"].lower() for x in rows}
    need(len(check)==len(rows) and set(check)==set(members)-{"hashes.json"},"manifest coverage")
    for k,h in check.items():need(sha(result[k])==h,"member hash "+k)
    return result
def safe_name(n):
    need(isinstance(n,str) and re.fullmatch(r"[a-z0-9_-][a-z0-9_.-]{0,240}\.(dll|drv)",n) is not None and ".." not in n and (n.endswith(".dll") or n=="winspool.drv"),"unsafe imported target name "+str(n))
def main():
    repo,inp,out=map(pathlib.Path,sys.argv[1:])
    suite={"status":"FAIL","run_id":os.environ.get("GITHUB_RUN_ID"),"commit":os.environ.get("GITHUB_SHA"),"image":os.environ.get("ImageVersion"),"compiler_executed":False,"link_executed":False,"native_executed":False,"target_modules_loaded_by_probe":False,"compile_authority_used":False,"execution_gate_open":False,"runtime_module_admission":"NOT_AUTHORIZED"}
    files={}
    try:
        need(os.name=="nt" and os.environ.get("ImageOS")=="win22" and suite["image"]=="20261207.389.1" and os.environ.get("RUNNER_ARCH")=="X64","image drift")
        need(blob((repo/"qa/v450/compile_approval_gate.json").read_bytes())=="aa36a4524ae80ef17cd7c97982869bb55850adeb","gate pin")
        parser=repo/"qa/v428"
        for name,h in PARSERS.items():need(blob((parser/name).read_bytes())==h,"parser pin "+name)
        sys.path.insert(0,str(parser))
        from pe_inventory import PE,api_map,contract_candidates
        from pe_symbols_v431 import Symbols,split_forwarder,trace_symbol
        outer=archive(read(inp),OUTER_SHA,375841,["fixture-tests.json","hashes.json","closed-manifest.json","suite.json","upstream-inventory.zip"])
        nested=archive(outer["upstream-inventory.zip"],NESTED_SHA,374032,["candidate-manifest.json","header-namespaces.json","pe-candidates.json","suite.json","hashes.json"])
        need(sha(nested["pe-candidates.json"])==PE_SHA,"PE census pin")
        old=json.loads(nested["pe-candidates.json"])
        prior={r["path"].casefold():r for r in old["files"]}
        need(len(prior)==326 and len(old["edges"])==12311 and len(old["unresolved"])==91,"census dimensions")
        schema=read(SYS/"apisetschema.dll")
        need(len(schema)==old["schema"]["size"] and sha(schema)==old["schema"]["sha256"],"schema pin")
        mapping,prefix=api_map(PE(schema))
        need(len(mapping)==936,"schema count")
        candidate_cache={}
        exports_cache={}
        def candidates(name,origin):
            guard();safe_name(name)
            if name not in candidate_cache:
                mode,keys,vals=contract_candidates(name,mapping,prefix)
                hosts=sorted({v["host"] for v in vals if v["host"]}) if vals is not None else [name]
                found=[]
                for h in hosts:
                    safe_name(h)
                    for base in (BIN,SYS):
                        q=base/h
                        if q.is_file():found.append(str(q))
                candidate_cache[name]={"mode":mode,"schema_keys":keys,"values":vals,"candidates":sorted(set(found)),"selection":"UNION_NOT_LOADER_SELECTION"}
            return candidate_cache[name]["candidates"]
        def parse(path):
            key=path.casefold()
            if key in exports_cache:return exports_cache[key]
            need(len(files)<MAX_FILES,"file budget")
            p=pathlib.Path(path)
            need(p==CLANG or p.parent in (SYS,BIN),"target path outside fixed roots")
            raw=read(p);digest=sha(raw);pin=prior.get(key)
            if pin:need((len(raw),digest)==(pin["size"],pin["sha256"]),"prior PE drift "+path)
            obj=Symbols(raw)
            if pin:need(obj.forwarders()==pin["forwarders"],"forwarder inventory drift "+path)
            result=obj.export_index()
            files[key]={"path":path,"size":len(raw),"sha256":digest,"kind":"REHASHED_PRIOR_CANDIDATE" if pin else "NEW_STATIC_OBSERVATION_NOT_ADMITTED","export_index_entries":len(result)}
            exports_cache[key]=result
            return result
        unresolved=[]
        for e in old["unresolved"]:
            name=e["name"];candidates(name,e["from"])
            unresolved.append({"from":e["from"],"kind":e["kind"],"name":name,**candidate_cache[name]})
        save(out/"unresolved-delay-review.json",unresolved)
        rows=[];counts=collections.Counter()
        for r in old["files"]:
            for value in r["forwarders"]:
                guard()
                name,sym=split_forwarder(value)
                targets=candidates(name,r["path"])
                hits=[]
                for path in targets:
                    entry=parse(path).get(sym)
                    hits.append({"path":path,"export_kind":entry[0] if entry else "NO_EXPORT","value":entry[1] if entry else None})
                state="NO_CANDIDATE" if not hits else "NO_EXPORT_IN_CANDIDATES" if not any(x["export_kind"]!="NO_EXPORT" for x in hits) else "STATIC_EXPORT_CANDIDATE"
                counts[state]+=1
                rows.append({"from":r["path"],"forwarder":value,"target_module":name,"symbol":sym,"schema_mode":candidate_cache[name]["mode"],"candidates":hits,"status":state})
        need(len(rows)==2620,"forwarder row count")
        save(out/"forwarder-targets.json",rows)
        raw=read(CLANG);root=prior[str(CLANG).casefold()]
        need(len(raw)==root["size"] and sha(raw)==root["sha256"],"Clang root drift")
        imports=Symbols(raw).symbol_imports()
        traces=[];root_counts=collections.Counter();leaf_counts=collections.Counter()
        for kind,mod,syms in imports:
            for sym in syms:
                guard()
                trace=trace_symbol(mod,sym,str(CLANG),candidates,parse,max_depth=16,max_nodes=128)
                leaves=trace["leaves"]
                lc=collections.Counter(x["status"] for x in leaves)
                leaf_counts.update(lc)
                state="DIRECT_TERMINAL_CANDIDATE_PRESENT" if lc["DIRECT_CANDIDATE"] else "NO_DIRECT_TERMINAL_CANDIDATE"
                root_counts[(kind,state)]+=1
                traces.append({"kind":kind,"module":mod,"symbol":sym,"status":state,"trace":trace})
        need(len(traces)==189,"root symbol count")
        save(out/"root-import-symbol-traces.json",traces)
        save(out/"candidate-name-map.json",candidate_cache)
        suite.update({"status":"Q2C03_STATIC_SYMBOL_OBSERVATIONS_COMPLETE_NOT_RUNTIME_PROOF","unresolved_delay_edges":len(unresolved),"unresolved_delay_still_without_candidates":sum(not e["candidates"] for e in unresolved),"forwarder_target_counts":dict(counts),"root_symbol_counts":[{"kind":k[0],"status":k[1],"count":v} for k,v in sorted(root_counts.items())],"root_trace_leaf_counts":dict(leaf_counts),"names_checked":len(candidate_cache),"limitations":["Conservative union of API-set hosts and two fixed roots; no alias selection or actual Windows loader resolution.","Recorded export strings do not prove use; terminal candidates do not prove actual selection.","New file observations are not admission; dynamic imports and children remain unproved."]})
    except Exception as e:suite["error"]=repr(e);raise
    finally:
        save(out/"file-observations.json",list(files.values()))
        suite.update({"files_read_for_export_tables":len(files),"prior_pinned_files":sum(r["kind"]=="REHASHED_PRIOR_CANDIDATE" for r in files.values()),"new_observations":sum(r["kind"]=="NEW_STATIC_OBSERVATION_NOT_ADMITTED" for r in files.values()),"bytes_read":TOTAL,"elapsed_ms":round((time.monotonic()-START)*1000)})
        save(out/"suite.json",suite)
if __name__=="__main__":main()
