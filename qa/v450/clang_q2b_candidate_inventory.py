"""Static PE import candidate census. No compiler or target execution."""
import hashlib
import json
import os
import pathlib
import struct
import sys
import time

MAX_FILES = 512
MAX_BYTES = 1024 * 1024 * 1024
MAX_FILE = 128 * 1024 * 1024
MAX_EDGES = 20000


def sha(data):
    return hashlib.sha256(data).hexdigest()


class PE:
    def __init__(self, data):
        self.data = data
        if data[:2] != b'MZ':
            raise ValueError('MZ signature')
        p = self.u32(60)
        if data[p:p+4] != b'PE\0\0':
            raise ValueError('PE signature')
        self.machine, count, _, _, _, size, _ = self.unpack('<HHIIIHH', p+4)
        o = p+24
        magic = self.u16(o)
        if magic == 0x20b:
            self.image_base = self.unpack('<Q', o+24)[0]
            no, di = o+108, o+112
        elif magic == 0x10b:
            self.image_base = self.u32(o+28)
            no, di = o+92, o+96
        else:
            raise ValueError('optional header magic')
        self.headers = self.u32(o+60)
        if not 1 <= count <= 96 or di > o+size:
            raise ValueError('header bounds')
        self.dirs = [self.unpack('<II', di+8*i) for i in range(min(self.u32(no), (o+size-di)//8, 16))]
        self.sections = []
        for i in range(count):
            q = o+size+40*i
            name = data[q:q+8].split(b'\0', 1)[0].decode('ascii')
            vs, va, rs, raw = self.unpack('<IIII', q+8)
            if rs and raw+rs > len(data):
                raise ValueError('section file bounds')
            self.sections.append((name, va, vs, raw, rs))

    def unpack(self, fmt, at):
        if at < 0 or at+struct.calcsize(fmt) > len(self.data):
            raise ValueError('read bounds')
        return struct.unpack_from(fmt, self.data, at)

    def u16(self, at):
        return self.unpack('<H', at)[0]

    def u32(self, at):
        return self.unpack('<I', at)[0]

    def offset(self, rva, size=1):
        if 0 <= rva < self.headers and rva+size <= min(self.headers, len(self.data)):
            return rva
        for _, va, _, raw, rs in self.sections:
            if va <= rva and rva-va+size <= rs:
                return raw+rva-va
        raise ValueError('unmapped RVA')

    def string(self, rva):
        at = self.offset(rva)
        end = self.data.find(b'\0', at, min(at+1024, len(self.data)))
        if end < 0:
            raise ValueError('unterminated string')
        self.offset(rva, end-at+1)
        return self.data[at:end].decode('ascii')

    def directory(self, i):
        return self.dirs[i] if i < len(self.dirs) else (0, 0)

    def imports(self):
        out = []
        for idx, width, kind in ((1,20,'import'),(13,32,'delay')):
            rva, size = self.directory(idx)
            if not rva and not size:
                continue
            if not rva or size < width or size//width > 4096:
                raise ValueError('import directory bounds')
            for i in range(size//width):
                off = self.offset(rva+i*width, width)
                words = self.unpack('<'+'I'*(width//4),off)
                if not any(words):
                    break
                name = words[3] if idx == 1 else words[1]
                if idx == 13 and not words[0]&1:
                    name -= self.image_base
                out.append((kind,self.string(name).lower()))
            else:
                raise ValueError('missing import terminator')
        return sorted(set(out))

    def forwarders(self):
        rva,size = self.directory(0)
        if not rva and not size:
            return []
        if size < 40:
            raise ValueError('export directory bounds')
        p = self.offset(rva,40)
        count = self.u32(p+20)
        addr = self.u32(p+28)
        if count > 200000:
            raise ValueError('export count')
        if not count:
            return []
        at = self.offset(addr,count*4)
        out = set()
        for i in range(count):
            f = self.u32(at+4*i)
            if rva <= f < rva+size:
                out.add(self.string(f))
        return sorted(out)


def api_map(pe):
    sec = [s for s in pe.sections if s[0] == '.apiset']
    if len(sec) != 1:
        raise ValueError('API set section count')
    _,_,_,raw,rs = sec[0]
    data = pe.data[raw:raw+rs]
    version, size, _, count, entries, _, _ = struct.unpack_from('<7I',data)
    if version != 6 or not 28 <= size <= len(data) or count > 10000 or entries+24*count > size:
        raise ValueError('API set header')
    def u(fmt,at):
        if at < 0 or at+struct.calcsize(fmt) > size:
            raise ValueError('API set bounds')
        return struct.unpack_from(fmt,data,at)
    def st(at,n):
        if n%2 or at+n>size or at<0:
            raise ValueError('API set string bounds')
        return data[at:at+n].decode('utf-16-le').lower()
    out={}
    prefixes={}
    for i in range(count):
        _,no,nl,hl,vo,vc=u('<6I',entries+i*24)
        key=st(no,nl)+'.dll'
        if not 0 < hl <= nl or hl%2:
            raise ValueError('API set hashed length')
        prefix=st(no,hl)
        prefixes.setdefault(prefix,[]).append(key)
        if key in out or vc>128 or vo+vc*20>size:
            raise ValueError('API set duplicate or bounds')
        vals=[]
        for j in range(vc):
            _,ao,al,ho,hl=u('<5I',vo+20*j)
            vals.append({'alias':st(ao,al),'host':st(ho,hl)})
        out[key]=vals
    return out,prefixes


def contract_candidates(name,mapping,prefixes):
    if name in mapping:
        return 'EXACT_SCHEMA_NAME',[name],mapping[name]
    if name.startswith(('api-','ext-')) and name.endswith('.dll'):
        stem=name[:-4]
        prefix,sep,revision=stem.rpartition('-')
        if sep and revision.isascii() and revision.isdecimal():
            keys=sorted(prefixes.get(prefix,[]))
            if keys:
                vals=[v for key in keys for v in mapping[key]]
                return 'HASHED_PREFIX_CANDIDATES_ONLY',keys,vals
    return 'NO_SCHEMA_MATCH',[],None



# Separate observational candidate; the legacy manifest and runtime gates are not changed.
ROOT=pathlib.Path(r"C:\Program Files\LLVM")
SYSTEM=pathlib.Path(r"C:\Windows\System32")
MSVC=pathlib.Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207\include")
SDK=pathlib.Path(r"C:\Program Files (x86)\Windows Kits\10\Include\10.0.22621.0")
RESOURCE=ROOT/"lib"/"clang"/"20"/"include"
COMPILER=ROOT/"bin"/"clang-cl.exe"
PIN=(101879296,"57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c")
MAX_TOTAL=1536*1024*1024
MAX_HEADERS=16000
MAX_HEADER=16*1024*1024
MAX_TIME=210
START=time.monotonic()

def need(ok,msg):
    if not ok:raise ValueError(msg)

def save(p,obj):
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")

def main():
    out=pathlib.Path(sys.argv[1])
    total=0
    files={}
    header_roots=[]
    edges=[]
    unresolved=[]
    suite={"status":"FAIL","commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"attempt":os.environ.get("GITHUB_RUN_ATTEMPT"),"image":os.environ.get("ImageVersion"),"compiler_executed":False,"helper_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"execution_gate_open":False,"acl_policy_changed":False,"installation_performed":False}
    def guard():
        if time.monotonic()-START>MAX_TIME:raise TimeoutError("inventory deadline")
    def plain(p):
        for a in (p,*p.parents):
            st=a.lstat()
            need(not(getattr(st,"st_file_attributes",0)&0x400) and not a.is_symlink(),"reparse point: "+str(a))
        return p.lstat()
    def read(p,limit):
        nonlocal total
        guard()
        st=plain(p)
        n=st.st_size
        need(p.is_file() and 0<=n<=limit and total+n<=MAX_TOTAL,"file/byte budget: "+str(p))
        data=p.read_bytes()
        after=plain(p)
        need(len(data)==n and (st.st_size,st.st_mtime_ns,st.st_ino)==(after.st_size,after.st_mtime_ns,after.st_ino),"file identity changed: "+str(p))
        total+=n
        guard()
        return data
    def safe_name(name):
        need(name and pathlib.PureWindowsPath(name).name==name and not any(c in name for c in ":/\\") and (name.lower().endswith(".dll") or name.lower()=="winspool.drv"),"unsafe imported module name: "+name)
    try:
        need(os.name=="nt" and os.environ.get("ImageOS")=="win22" and os.environ.get("ImageVersion") in ("20261129.381.1","20261207.389.1") and os.environ.get("RUNNER_ARCH")=="X64","image/arch drift")
        candidate=read(COMPILER,MAX_FILE)
        need((len(candidate),sha(candidate))==PIN,"candidate release-member identity drift")
        schema=SYSTEM/"apisetschema.dll"
        raw=read(schema,MAX_FILE)
        mapping,prefixes=api_map(PE(raw))
        suite["schema"]={"path":str(schema),"size":len(raw),"sha256":sha(raw)}
        suite["api_set_contract_count"]=len(mapping)
        queue=[COMPILER]
        queued={str(COMPILER).casefold()}
        while queue:
            guard()
            p=queue.pop(0)
            key=str(p).casefold()
            need(len(files)<MAX_FILES,"PE file budget")
            data=candidate if p==COMPILER else read(p,MAX_FILE)
            pe=PE(data)
            need(pe.machine==0x8664,"unexpected PE architecture: "+str(p))
            imports=pe.imports()
            fw=pe.forwarders()
            files[key]={"path":str(p),"size":len(data),"sha256":sha(data),"machine":pe.machine,"forwarders":fw,"kind":"clang-root" if p==COMPILER else "static-pe-candidate"}
            for kind,name in imports:
                guard()
                need(len(edges)<MAX_EDGES,"PE edge budget")
                safe_name(name)
                mode,keys,variants=contract_candidates(name,mapping,prefixes)
                names=sorted({v["host"] for v in variants if v["host"]}) if variants is not None else [name]
                candidates=[]
                for host in names:
                    safe_name(host)
                    for root in (ROOT/"bin",SYSTEM):
                        q=root/host
                        if q.is_file():
                            candidates.append(str(q))
                            k=str(q).casefold()
                            if k not in queued:
                                need(len(queued)<MAX_FILES,"PE queue budget")
                                queued.add(k)
                                queue.append(q)
                row={"from":str(p),"kind":kind,"name":name,"api_set_match":mode,"schema_keys":keys,"api_set_values":variants,"candidates":sorted(set(candidates))}
                edges.append(row)
                if not candidates:unresolved.append(row)
        save(out/"pe-candidates.json",{"status":"STATIC_CANDIDATE_CENSUS_WITH_UNRESOLVED" if unresolved else "STATIC_CANDIDATE_CENSUS","schema":suite["schema"],"files":list(files.values()),"edges":edges,"unresolved":unresolved,"forwarders":"Recorded, not resolved. Dynamic imports, loader order, KnownDLLs, API-set alias selection, and actual image admission remain unproved."})
        # Six exact candidate include roots, not a claim about compiler search order.
        roots=[("llvm-resource",RESOURCE),("msvc-include",MSVC)]+[(f"sdk-{n}",SDK/n) for n in ("ucrt","shared","um","winrt")]
        count=0
        for kind,root in roots:
            guard()
            plain(root)
            need(root.is_dir(),"include root missing: "+str(root))
            rows=[]
            dirs=[]
            def walk_error(e):raise e
            for directory,ds,fs in os.walk(root,topdown=True,onerror=walk_error,followlinks=False):
                guard()
                ds.sort(key=str.casefold);fs.sort(key=str.casefold)
                for d in ds:
                    p=pathlib.Path(directory)/d
                    plain(p)
                    dirs.append(p.relative_to(root).as_posix())
                    need(len(dirs)<=MAX_HEADERS,"directory budget")
                for n in fs:
                    p=pathlib.Path(directory)/n
                    need(count<MAX_HEADERS,"header file budget")
                    data=read(p,MAX_HEADER)
                    rows.append({"relative":p.relative_to(root).as_posix(),"size":len(data),"sha256":sha(data)})
                    count+=1
            need(len(rows)>0,"empty include root")
            names=[r["relative"].casefold() for r in rows]
            need(len(names)==len(set(names)),"duplicate case-folded header path")
            header_roots.append({"kind":kind,"path":str(root),"directories":sorted(dirs,key=str.casefold),"files":sorted(rows,key=lambda r:r["relative"].casefold())})
            save(out/"header-namespaces.json",header_roots)
        manifest={"status":"CLANG_CANDIDATE_INVENTORY_ONLY_NOT_AUTHORIZED_TO_EXECUTE","execution_gate_open":False,"compiler":str(COMPILER),"compiler_size":PIN[0],"compiler_sha256":PIN[1],"image_os":"win22","image_version":suite["image"],"runner_arch":"X64","schema":suite["schema"],"header_roots":[{"kind":r["kind"],"path":r["path"],"file_count":len(r["files"]),"directory_count":len(r["directories"])} for r in header_roots],"pe_candidate_files":len(files),"unresolved_import_edges":len(unresolved),"header_inventory_sha256":sha((out/"header-namespaces.json").read_bytes()),"pe_inventory_sha256":sha((out/"pe-candidates.json").read_bytes()),"source_and_flags":"Not a qualified command plan; use separate Q2 contract and preserve legacy source pins.","runtime_module_admission":"NOT_AUTHORIZED","limitations":["No loader resolution or runtime dependency closure claim.","All forwarders recorded but not resolved.","Candidate header namespace is an exact observed membership snapshot, not proof of actual header search or no implicit config.","No ACL preflight for compiler execution yet.","Source pins and command/monitor implementation remain separate prerequisites."]}
        save(out/"candidate-manifest.json",manifest)
        suite.update({"status":"Q2B_STATIC_INVENTORY_COMPLETE_NOT_QUALIFIED","compiler_sha256":PIN[1],"pe_files":len(files),"pe_edges":len(edges),"unresolved_edges":len(unresolved),"header_roots":len(header_roots),"header_files":count,"header_directories":sum(len(r["directories"]) for r in header_roots),"manifest_sha256":sha((out/"candidate-manifest.json").read_bytes())})
    except Exception as exc:
        suite["error"]=repr(exc)
        raise
    finally:
        suite["bytes_read"]=total
        suite["elapsed_ms"]=round((time.monotonic()-START)*1000)
        save(out/"suite.json",suite)

if __name__=="__main__":
    main()
