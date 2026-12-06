"""Static PE import / delay import / export-forwarder census of pinned archives.
No image mapping, execution, loader resolution or admission. Standard library only.
"""
import argparse,hashlib,io,json,re,struct,time,zipfile,os
from pathlib import Path,PurePosixPath
OUTER="f657b2ee55272ce649f1226925e7295fe0d22ffc2c66f8293df717f998ecfb92"
INNER="afa67fcbf1df957ce167d064b0a15fbfb5bfcabce67ddd78b3eb5d80205751ce"
CLOSURE="623ea24dffa311278b5bb834c506291bf8e4350c4206f9a1f931dc120698c7de"
BASE="f21f6cc64c12e232e64be3dc7a1a30832b9741c7316635e6493ec72d1f926a7f"
SPECS=[("jdk",204850009,"5dbb74a4edda94c2aae97a1e30f448db0ad9023a9466fe31a8c68377d9dfbac4","jdk-inventory.json","5f318e9f6c7af6cc40a0388fcfc95faf7b503e32cd9d2162bf1a85c2ba628362",490,343359377),
       ("compiler",80024303,"1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8","compiler-inventory.json","23578bd3af1b16285b6ed08f80c79d251a7b0da73811ee924673a60402dd7ea4",118,87753047)]
START=time.monotonic()
def check(ok,msg):
    if not ok:raise ValueError(msg)
def tick():check(time.monotonic()-START<360,"static census time limit")
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(1024*1024):tick();h.update(b)
    return h.hexdigest()
def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def put(out,name,obj):(out/name).write_bytes(canonical(obj)+b"\n")
def module_name(s):
    check(re.fullmatch(r"[A-Za-z0-9_.+-]{1,250}",s) and s not in (".",".."),"non-simple import name "+repr(s))
    return s.lower()
def parse_pe(data):
    def read(fmt,off):
        n=struct.calcsize(fmt);check(0<=off<=len(data)-n,"PE bounds")
        return struct.unpack_from(fmt,data,off)
    def u16(off):return read("<H",off)[0]
    def u32(off):return read("<I",off)[0]
    check(data[:2]==b"MZ","DOS signature")
    p=u32(60)
    if data[p:p+4]!=b"PE\0\0":return None
    machine,nsec,_,_,_,optlen,flags=read("<HHIIIHH",p+4)
    check(0<nsec<=96,"section count")
    opt=p+24;check(opt+optlen<=len(data),"optional header length")
    magic=u16(opt)
    check(magic in (0x10b,0x20b),"unsupported optional header")
    plus=magic==0x20b;dd=112 if plus else 96
    check(optlen>=dd,"optional header truncated")
    image_base=read("<Q" if plus else "<I",opt+(24 if plus else 28))[0]
    header_size=u32(opt+60);count=u32(opt+dd-4)
    check(count<=128 and count*8<=optlen-dd,"directory table bounds")
    sections=[]
    for i in range(nsec):
        s=opt+optlen+40*i
        vs,va,rawsize,rawptr=read("<IIII",s+8)
        check(rawsize==0 or rawptr+rawsize<=len(data),"section raw bounds")
        sections.append((va,vs,rawptr,rawsize))
    def off(rva,n=1):
        check(rva>0 and n>=1,"null RVA")
        hits=[]
        if rva+n<=min(header_size,len(data)):hits.append(rva)
        for va,vs,rp,rs in sections:
            if va<=rva and rva-va+n<=rs and rva-va+n<=max(vs,rs):hits.append(rp+rva-va)
        check(len(hits)==1 and hits[0]+n<=len(data),"unmapped/ambiguous RVA "+hex(rva))
        return hits[0]
    def string(rva,limit=512):
        out=bytearray()
        for j in range(limit):
            c=data[off(rva+j)]
            if c==0:
                check(bool(out),"empty PE string")
                return out.decode("ascii")
            out.append(c)
        raise ValueError("unterminated PE string")
    def directory(idx):
        if idx>=count:return 0,0
        r,n=read("<II",opt+dd+idx*8)
        check(bool(r)==bool(n),"partial directory")
        return r,n
    def imports(idx,step,nameindex):
        r,n=directory(idx)
        if not r:return []
        check(n>=step and n<=16*1024*1024,"descriptor directory size")
        values=[]
        for pos in range(0,n-step+1,step):
            check(len(values)<4096,"descriptor cap")
            v=read("<"+"I"*(step//4),off(r+pos,step))
            if not any(v):return values
            name=v[nameindex]
            if idx==13:
                check(v[0] in (0,1),"delay attributes")
                if v[0]==0:
                    check(name>=image_base,"delay VA below image base")
                    name-=image_base
            values.append(module_name(string(name)))
        raise ValueError("missing descriptor terminator")
    r,n=directory(0);forward=[]
    if r:
        check(n>=40,"export directory length")
        v=read("<IIHHIIIIIII",off(r,40))
        nf,table=v[6],v[8]
        check(nf<=100000,"export function count")
        for i in range(nf):
            f=u32(off(table+4*i,4))
            if r<=f<r+n:
                s=string(f,min(512,r+n-f))
                mod,sep,symbol=s.rpartition(".")
                check(sep and mod and symbol,"invalid export forwarder")
                mod=module_name(mod)
                if not mod.endswith(".dll"):mod+=".dll"
                forward.append({"module":mod,"target":s})
    return {"machine":f"0x{machine:04x}","pe32Plus":plus,"dll":bool(flags&0x2000),"normal":imports(1,20,3),"delay":imports(13,32,1),"forwarders":forward}
def selftest():
    # Two synthetic image layouts (PE32 and PE32+), normal and delay descriptor,
    # forwarder, absent table and broken RVA. Never execute these bytes.
    for plus in (False,True):
        b=bytearray(0x800)
        def w(fmt,at,*v):struct.pack_into(fmt,b,at,*v)
        b[:2]=b"MZ";w("<I",60,0x80);b[0x80:0x84]=b"PE\0\0"
        ol=240 if plus else 224
        w("<HHIIIHH",0x84,0x8664 if plus else 0x14c,1,0,0,0,ol,0x2000)
        o=0x98;d=112 if plus else 96
        w("<H",o,0x20b if plus else 0x10b)
        w("<Q" if plus else "<I",o+(24 if plus else 28),0x400000)
        w("<I",o+60,0x200);w("<I",o+d-4,16)
        s=o+ol;w("<IIII",s+8,0x600,0x1000,0x600,0x200)
        def addr(r):return 0x200+r-0x1000
        w("<II",o+d+8,0x1000,40);w("<II",o+d+13*8,0x1040,64)
        w("<II",o+d,0x1100,0x100)
        w("<IIIII",addr(0x1000),0,0,0,0x1080,0)
        w("<IIIIIIII",addr(0x1040),1,0x1090,0,0,0,0,0,0)
        b[addr(0x1080):addr(0x1080)+13]=b"kernel32.dll\0"
        b[addr(0x1090):addr(0x1090)+11]=b"user32.dll\0"
        w("<IIHHIIIIIII",addr(0x1100),0,0,0,0,0,1,1,0,0x1140,0,0)
        w("<I",addr(0x1140),0x1150);b[addr(0x1150):addr(0x1150)+13]=b"NTDLL.RtlFoo\0"
        x=parse_pe(bytes(b));check(x["normal"]==["kernel32.dll"] and x["delay"]==["user32.dll"] and x["forwarders"]==[{"module":"ntdll.dll","target":"NTDLL.RtlFoo"}],"positive fixture")
        w("<II",o+d+13*8,0,0);check(parse_pe(bytes(b))["delay"]==[],"absent directory fixture")
        w("<I",addr(0x1000)+12,0x900000)
        try:parse_pe(bytes(b))
        except ValueError:pass
        else:raise ValueError("invalid RVA accepted")
    return {"positive":2,"absent":2,"negative":2}
def scan(z,rows,kind,strip_root,images,nonpe,errors):
    expected={r["path"]:(r["bytes"],r["sha256"]) for r in rows}
    check(len(expected)==len(rows),"duplicate manifest "+kind)
    files=[i for i in z.infolist() if not i.is_dir()]
    check(len(files)==len(rows),"archive file count "+kind)
    roots={i.filename.split("/")[0] for i in files}
    if strip_root:check(len(roots)==1,"single archive root")
    seen=set()
    for i in files:
        tick();rel=i.filename.split("/",1)[1] if strip_root else i.filename
        check(rel in expected and rel not in seen,"unexpected member "+rel);seen.add(rel)
        size,h=expected[rel];check(i.file_size==size and size<=512*1024**2,"member bound "+rel)
        hh=hashlib.sha256();n=0
        with z.open(i) as f:
            head=f.read(2);hh.update(head);n=len(head);mz=head==b"MZ";buf=bytearray(head) if mz else None
            check(not mz or size<=128*1024**2,"PE byte cap")
            while b:=f.read(1024*1024):
                tick();n+=len(b);check(n<=size,"member length");hh.update(b)
                if mz:buf.extend(b)
        check(n==size and hh.hexdigest()==h,"member hash "+rel)
        if mz:
            try:
                info=parse_pe(buf)
                if info is None:nonpe.append({"distribution":kind,"path":rel,"sha256":h,"reason":"MZ_WITHOUT_PE_SIGNATURE"})
                else:images.append({"distribution":kind,"path":rel,"sha256":h,"bytes":size,**info})
            except (ValueError,UnicodeError,struct.error) as e:
                errors.append({"distribution":kind,"path":rel,"sha256":h,"error":str(e)})
    check(seen==set(expected),"manifest closure "+kind)
def main():
    p=argparse.ArgumentParser()
    for n in ("python-artifact","baseline","jdk","compiler","evidence"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();out=a.evidence;out.mkdir(parents=True,exist_ok=True)
    result={"schema":"V382R20_STATIC_PE/1","status":"NOT_ACCEPTED","qualification":False,"targetExecutions":0,"native_date_calls":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"githubSha":os.environ.get("GITHUB_SHA"),"runId":os.environ.get("GITHUB_RUN_ID")}
    images=[];nonpe=[];errors=[]
    try:
        result["selftest"]=selftest()
        check(a.python_artifact.stat().st_size==48033437 and digest(a.python_artifact)==OUTER,"Python artifact")
        with zipfile.ZipFile(a.python_artifact) as z:
            check(len(z.namelist())==29 and len(set(z.namelist()))==29,"outer member set")
            inv=json.loads(z.read("inventory-before.json"))
            check(inv==json.loads(z.read("inventory-after.json")) and sha(canonical(inv["files"]))==CLOSURE,"Python inventory")
            rows=inv["files"];check(len(rows)==5525 and sum(r["bytes"] for r in rows)==150105923,"Python counts")
            raw=z.read("candidate-tree.zip");check(len(raw)==46732870 and sha(raw)==INNER,"Python tree")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:scan(z,rows,"python",False,images,nonpe,errors)
        del raw
        check(digest(a.baseline)==BASE,"V320 baseline")
        with zipfile.ZipFile(a.baseline) as base:
            for kind,size,pin,member,mhash,count,total in SPECS:
                path=getattr(a,kind);check(path.stat().st_size==size and digest(path)==pin,"archive pin "+kind)
                raw=base.read(member);check(sha(raw)==mhash,"inventory pin "+kind)
                rows=json.loads(raw);check(len(rows)==count and sum(r["bytes"] for r in rows)==total,"baseline counts")
                with zipfile.ZipFile(path) as z:scan(z,rows,kind,True,images,nonpe,errors)
        # Candidate relation only; no DLL loader search-order or API-set mapping assertion.
        byname={}
        for i in images:
            n=PurePosixPath(i["path"]).name.lower();byname.setdefault(n,[]).append({"distribution":i["distribution"],"path":i["path"],"sha256":i["sha256"]})
        names={}
        for i in images:
            for relation,entries in (("normal",i["normal"]),("delay",i["delay"]),("forwarder",[f["module"] for f in i["forwarders"]])):
                for name in entries:
                    names.setdefault(name,[]).append({"distribution":i["distribution"],"path":i["path"],"relation":relation})
        graph=[{"name":n,"apiSetContract":n.startswith(("api-ms-","ext-ms-")),"candidateImages":byname.get(n,[]),"references":names[n]} for n in sorted(names)]
        put(out,"module-graph.json",graph)
        put(out,"system-query.json",[n for n in sorted(names) if not n.startswith(("api-ms-","ext-ms-"))])
        result["imagesByDistribution"]={k:sum(i["distribution"]==k for i in images) for k in ("python","jdk","compiler")}
        result["uniqueModuleNames"]=len(names);result["apiSetNames"]=sum(n.startswith(("api-ms-","ext-ms-")) for n in names)
        result["normalDescriptors"]=sum(len(i["normal"]) for i in images);result["delayDescriptors"]=sum(len(i["delay"]) for i in images);result["forwardedExports"]=sum(len(i["forwarders"]) for i in images)
        check(not errors,"PE parsing errors; review retained")
        check(result["imagesByDistribution"]["python"]>0 and result["imagesByDistribution"]["jdk"]>0,"missing expected images")
        result["status"]="STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED"
    except Exception as e:result["error"]=repr(e);raise
    finally:
        put(out,"images.json",images);put(out,"mz-non-pe.json",nonpe);put(out,"parse-errors.json",errors)
        result["wallSeconds"]=time.monotonic()-START;put(out,"result.json",result)
if __name__=="__main__":main()
