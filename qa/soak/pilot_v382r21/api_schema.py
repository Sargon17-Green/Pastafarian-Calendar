"""Read the on-disk API-set v6 namespace and one-hop System32 PE relationships.
Static candidates, not active PEB schema, loader resolution, or admission.
"""
import argparse,hashlib,json,os,stat,struct,sys,time,zipfile,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"pilot_v382r20"))
import static_pe as pe
PIN="7e35f98fbdab0c40bac0e0727aa4c7797237e4525b280974f40a7d4329f28346"
SOURCE="fa17bc6d642ce7ba7136d04c0aa8306ec0bebd01"
def check(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def put(out,n,o):(out/n).write_text(json.dumps(o,sort_keys=True,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def unpack(data,fmt,offset):
    n=struct.calcsize(fmt);check(0<=offset<=len(data)-n,"schema bounds")
    return struct.unpack_from(fmt,data,offset)
def section(data):
    check(data[:2]==b"MZ","schema DOS header")
    p=unpack(data,"<I",60)[0];check(data[p:p+4]==b"PE\0\0","schema PE header")
    machine,n,_,_,_,opt,_=unpack(data,"<HHIIIHH",p+4)
    check(machine==0x8664 and 0<n<=96,"schema architecture")
    found=[]
    for i in range(n):
        s=p+24+opt+i*40
        name=data[s:s+8].rstrip(b"\0")
        _,_,size,ptr=unpack(data,"<IIII",s+8)
        if name==b".apiset":
            check(28<=size<=16*1024*1024 and ptr+size<=len(data),"section bounds")
            found.append(data[ptr:ptr+size])
    check(len(found)==1,"unique .apiset section")
    return found[0]
def schema(raw):
    version,size,flags,n,eo,ho,hf=unpack(raw,"<7I",0)
    check(version==6 and 28<=size<=len(raw) and 0<n<=10000,"namespace header")
    raw=raw[:size]
    check(eo>=28 and eo+24*n<=size and ho>=28 and ho+8*n<=size,"namespace table bounds")
    def string(off,length):
        check(length%2==0 and length<=2048 and 0<=off<=size-length,"UTF16 bounds")
        s=raw[off:off+length].decode("utf-16-le")
        check(not s or re.fullmatch(r"[A-Za-z0-9_.+-]+",s),"invalid schema string")
        return s.lower()
    entries={}
    for i in range(n):
        ef,no,nl,hl,vo,vc=unpack(raw,"<6I",eo+24*i)
        name=string(no,nl)
        check(name and hl%2==0 and hl<=nl and name not in entries and 0<=vc<=256 and vo+20*vc<=size,"namespace entry")
        vals=[]
        for j in range(vc):
            vf,ao,al,to,tl=unpack(raw,"<5I",vo+20*j)
            alias=string(ao,al);host=string(to,tl)
            extension=host.rsplit(".",1)[-1] if "." in host else ""
            check(not host or extension in ("dll","sys","drv"),"unsupported API-set host extension "+host)
            host_kind="user-mode-dll" if extension=="dll" else "sys-driver-candidate" if extension=="sys" else "user-mode-driver" if extension=="drv" else "empty"
            vals.append({"flags":vf,"alias":alias,"host":host,"hostKind":host_kind})
        entries[name]={"flags":ef,"hashedLength":hl,"values":vals}
    indices=[]
    for i in range(n):
        h,idx=unpack(raw,"<II",ho+8*i)
        check(idx<n,"hash index");indices.append(idx)
    check(len(set(indices))==n,"hash index coverage")
    return {"version":version,"size":size,"flags":flags,"count":n,"hashFactor":hf,"entries":entries}
def selftest():
    b=bytearray(512)
    def w(fmt,p,*v):struct.pack_into(fmt,b,p,*v)
    def s(p,v):
        x=v.encode("utf-16-le");b[p:p+len(x)]=x;return len(x)
    n=s(128,"api-ms-test-l1-1-0");a=s(180,"example.dll");h=s(220,"winaccel.sys");q=s(260,"kernel32.dll");d=s(300,"winspool.drv")
    w("<7I",0,6,len(b),0,1,28,52,31)
    w("<6I",28,0,128,n,n,60,3);w("<II",52,123,0)
    w("<5I",60,0,0,0,220,h);w("<5I",80,0,180,a,260,q);w("<5I",100,0,0,0,300,d)
    x=schema(bytes(b));check(x["entries"]["api-ms-test-l1-1-0"]["values"]==[{"flags":0,"alias":"","host":"winaccel.sys","hostKind":"sys-driver-candidate"},{"flags":0,"alias":"example.dll","host":"kernel32.dll","hostKind":"user-mode-dll"},{"flags":0,"alias":"","host":"winspool.drv","hostKind":"user-mode-driver"}],"positive fixture")
    for p,value in [(0,5),(4,20),(16,500),(56,1),(60+16,9999)]:
        bad=bytearray(b);struct.pack_into("<I",bad,p,value)
        try:schema(bytes(bad))
        except ValueError:pass
        else:raise ValueError("invalid schema fixture accepted")
    bad=bytearray(b);bad[220:246]="kernelbase.exe".encode("utf-16-le");struct.pack_into("<I",bad,76,26)
    try:schema(bytes(bad))
    except ValueError:pass
    else:raise ValueError("unsupported host extension accepted")
    return {"positive":1,"negative":6}
def file_read(p):
    st=p.lstat();check(stat.S_ISREG(st.st_mode) and not getattr(st,"st_file_attributes",0)&0x400 and 0<st.st_size<=128*1024**2,"system file bounds")
    b=p.read_bytes();check(len(b)==st.st_size,"size changed")
    return b
def main():
    p=argparse.ArgumentParser();p.add_argument("--prior",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    out=a.out;out.mkdir(parents=True,exist_ok=True)
    result={"schema":"V382R21_STATIC_API_SET/1","status":"NOT_ACCEPTED","qualification":False,"native_date_calls":0,"targetExecutions":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"githubSha":os.environ.get("GITHUB_SHA"),"runId":os.environ.get("GITHUB_RUN_ID")}
    rows=[];missing=[];errors=[];mappings=[]
    try:
        check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true" and struct.calcsize("P")==8,"64-bit CI only")
        result["selftest"]=selftest()
        check(a.prior.stat().st_size==47295 and sha(a.prior.read_bytes())==PIN,"prior artifact pin")
        with zipfile.ZipFile(a.prior) as z:
            check(len(z.namelist())==8 and len(set(z.namelist()))==8 and z.testzip() is None,"prior archive CRC")
            j=lambda n:json.loads(z.read(n))
            r=j("result.json");check(r["githubSha"]==SOURCE and r["runId"]=="47710459844" and r["uniqueModuleNames"]==98 and not j("parse-errors.json"),"prior receipt")
            graph=j("module-graph.json");obs=j("system32-observations.json");osref=j("system32-result.json")
        system=Path(os.environ["SystemRoot"])/"System32";p=system/"apisetschema.dll"
        data=file_read(p);digest=sha(data);ns=schema(section(data));check(sha(file_read(p))==digest,"schema changed")
        put(out,"namespace.json",ns)
        result["schemaFile"]={"path":str(p),"bytes":len(data),"sha256":digest}
        result["priorOs"]={"build":osref["build"],"ubr":osref["ubr"]}
        contracts=[g["name"] for g in graph if g["apiSetContract"]];check(len(contracts)==43,"contract count")
        hosts=set();host_kinds={}
        for name in sorted(contracts):
            e=ns["entries"].get(name.removesuffix(".dll"))
            vals=e["values"] if e else []
            mappings.append({"contract":name,"status":"EXACT_NAMESPACE_ENTRY" if e else "NO_EXACT_ENTRY","values":vals})
            for value in vals:
                if value["host"]:
                    hosts.add(value["host"]);host_kinds[value["host"]]=value["hostKind"]
        prior={x["name"]:x for x in obs if x["status"]=="OBSERVED_NOT_QUALIFIED"};check(len(prior)==40,"prior system count")
        names=sorted(set(prior)|hosts);check(len(names)<=128,"system scope cap")
        for name in names:
            check(re.fullmatch(r"[a-z0-9_.+-]{1,250}",name) and name not in (".","..") and not name.endswith("."),"invalid module")
            candidates=[system/name]
            if name.endswith(".sys"):candidates=[system/"drivers"/name,system/name]
            p=next((candidate for candidate in candidates if candidate.is_file()),candidates[0])
            if not p.is_file():
                missing.append({"name":name,"hostKind":host_kinds.get(name,"prior-system32"),"checkedPaths":[str(candidate) for candidate in candidates]})
                continue
            try:
                b=file_read(p);h=sha(b);v=pe.parse_pe(b)
                check(v is not None,"not PE")
                check(sha(file_read(p))==h,"system bytes changed")
                rows.append({"name":name,"path":str(p),"hostKind":host_kinds.get(name,"prior-system32"),"bytes":len(b),"sha256":h,"priorSha256":prior.get(name,{}).get("sha256Before"),"priorHashEqual":h==prior[name]["sha256Before"] if name in prior else None,**v})
            except (ValueError,OSError,UnicodeError,struct.error) as e:errors.append({"name":name,"error":str(e)})
        relations={}
        for row in rows:
            for rel,ls in (("normal",row["normal"]),("delay",row["delay"]),("forwarder",[x["module"] for x in row["forwarders"]])):
                for n in set(ls):
                    relations.setdefault(n,[]).append({"from":row["name"],"relation":rel})
        put(out,"one-hop-graph.json",[{"name":n,"references":relations[n],"apiSet":n.startswith(("api-ms-","ext-ms-"))} for n in sorted(relations)])
        put(out,"signature-query.json",[result["schemaFile"]]+[{"path":r["path"],"sha256":r["sha256"],"bytes":r["bytes"]} for r in rows])
        result.update({"contractCount":len(contracts),"exactEntries":sum(m["status"]=="EXACT_NAMESPACE_ENTRY" for m in mappings),"namespaceCount":ns["count"],"hostCandidates":len(hosts),"userModeDllHostCandidates":sum(k=="user-mode-dll" for k in host_kinds.values()),"sysHostCandidates":sum(k=="sys-driver-candidate" for k in host_kinds.values()),"drvHostCandidates":sum(k=="user-mode-driver" for k in host_kinds.values()),"systemFilesParsed":len(rows),"systemFilesMissing":len(missing),"priorEqual":sum(r["priorHashEqual"] is True for r in rows),"priorDifferent":sum(r["priorHashEqual"] is False for r in rows),"oneHopNames":len(relations)})
        check(not errors,"system parse failures; retained")
        result["status"]="STATIC_NAMESPACE_AND_ONE_HOP_CAPTURED_NOT_ADMITTED"
    except Exception as e:result["error"]=repr(e);raise
    finally:
        put(out,"contract-mappings.json",mappings);put(out,"system-images.json",rows);put(out,"missing-system-images.json",missing);put(out,"parse-errors.json",errors);put(out,"result.json",result)
if __name__=="__main__":main()
