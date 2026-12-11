"""Closed observational validator; deliberately contains no process launch API."""
import copy
import ctypes
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import stat
import sys
import time
import zipfile

W=pathlib.PureWindowsPath
START=time.monotonic()
DEADLINE=START+180
MAX_BYTES=1536*1024*1024
TOTAL=0
ROOT=r"C:\Program Files\LLVM"
VC=r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC\14.44.35207"
SDK=r"C:\Program Files (x86)\Windows Kits\10\Include\10.0.22621.0"
SYSTEM=r"C:\Windows\System32"
CLANG=ROOT+r"\bin\clang-cl.exe"
CL=VC+r"\bin\Hostx64\x64\cl.exe"
CLANG_PIN=(101879296,"57e32b1ea2456f12f97bf802453171bbff12d56b2c486b4eca0c75343c0cda2c")
CL_PIN=(677736,"e87e78b3ef6580b75aebda843f8a22e874612d9f766344046551399f898eb226")
SCHEMA={"path":SYSTEM+r"\apisetschema.dll","size":144800,"sha256":"fd45c0d71100c8d2bff924fc7650b1c2c869fbeea6f8d1f521315e6781de4aaa"}
ROOTS=[("llvm-resource",ROOT+r"\lib\clang\20\include",294,12),("msvc-include",VC+r"\include",361,14)]+[("sdk-"+n,SDK+"\\"+n,f,d) for n,f,d in [("ucrt",66,1),("shared",303,6),("um",2214,5),("winrt",795,2)]]
SOURCE_PINS={"diagnostic_sdk_abi_v417.c":"f9d90ff4c2fb0d44bd9ca86efedd6e0fc558ab492d9ed1504f0b1bfdc0d08448","diagnostic_launch_v410.c":"8bc2a67b40766be1fba06d3adb046cdb971cf5c420b83e3b60997ad707f9a92d","diagnostic_job_observe_v417.c":"ceaed43ace2a15685ed8de65074b13f08d7312e12ffb91fc91311aa9c159a1c7"}
ZIP_SHA="33e604daa5eec7891abfc515e5f16c78c90abe599d8ea5f115a332a1ddb84537"
MEMBER_PINS={"candidate-manifest.json":"3f9479761fbf77e4889cc70c014818009d1553abf14abead1922ec182fcab818","header-namespaces.json":"afa8a459ae08b3cafe2da0b449685d0b4a67d2d8302933271952cf5077cfe1a0","pe-candidates.json":"3451f3a9aced66375a7434f2badccba1a190a8d49ba18525c9e457005100bd47","suite.json":"e1d796c6f04af19195b7d32272647e054ff8fbc478a8e68bc27ccd6a1c3e3abe"}
GATE_BLOB="aa36a4524ae80ef17cd7c97982869bb55850adeb"
COMMAND_BLOB="cdf22748d5266d46c79e483a2cfaa1714db73a0f"
LEGACY_BLOB="44b2e1ad68c265ba65b6fcefe0c87d611d549a68"
HEX=re.compile(r"[0-9a-f]{64}\Z")
RESERVED=re.compile(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)")

def need(ok,msg):
    if not ok:raise ValueError(msg)
def guard():
    if time.monotonic()>=DEADLINE:raise TimeoutError("validator deadline")
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode("ascii")+b"\0"+b).hexdigest()
def pairs(items):
    out={}
    for k,v in items:
        need(k not in out,"duplicate JSON key")
        out[k]=v
    return out
def load(b):return json.loads(b.decode("utf-8-sig"),object_pairs_hook=pairs)
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
def component(s):
    need(isinstance(s,str) and s not in ("",".","..") and not s.endswith((" ",".")) and not RESERVED.match(s) and not any(ord(c)<32 or c in '<>:"/\\|?*' for c in s),"unsafe component: "+str(s))
def relative(s):
    need(isinstance(s,str) and "\\" not in s,"relative spelling")
    for part in s.split("/"):component(part)
    return s.casefold()
def pin(row):
    need(type(row.get("size")) is int and 0<=row["size"]<=128*1024*1024 and isinstance(row.get("sha256"),str) and HEX.fullmatch(row["sha256"]),"invalid pin")
def gate_closed(m):
    need(m.get("execution_gate_open") is False and m.get("status")=="CLANG_CANDIDATE_INVENTORY_ONLY_NOT_AUTHORIZED_TO_EXECUTE" and m.get("runtime_module_admission")=="NOT_AUTHORIZED","candidate gate drift")
def verify_image(os_name,arch,image):
    need((os_name,arch,image)==("win22","X64","20261207.389.1"),"exact evidence image required")
def read_archive(data):
    need(len(data)==374032 and sha(data)==ZIP_SHA,"artifact pin mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        need(len(names)==5 and set(names)==set(MEMBER_PINS)|{"hashes.json"},"artifact member mismatch")
        need(sum(x.file_size for x in z.infolist())<=16*1024*1024,"artifact expansion budget")
        need(z.testzip() is None,"artifact CRC")
        members={n:z.read(n) for n in names}
    for n,h in MEMBER_PINS.items():need(sha(members[n])==h,"member hash "+n)
    receipts=load(members["hashes.json"])
    verified={}
    for row in receipts:
        n=W(row["Path"]).name
        need(n in MEMBER_PINS and n not in verified and row["Hash"].lower()==MEMBER_PINS[n],"receipt hash mismatch")
        verified[n]=True
    need(set(verified)==set(MEMBER_PINS),"receipt coverage")
    return tuple(load(members[n]) for n in ("candidate-manifest.json","header-namespaces.json","pe-candidates.json","suite.json"))
def validate_structure(m,headers,pe,suite):
    gate_closed(m)
    verify_image(m["image_os"],m["runner_arch"],m["image_version"])
    need((m["compiler"],m["compiler_size"],m["compiler_sha256"])==(CLANG,*CLANG_PIN),"compiler identity")
    need(m["schema"]==SCHEMA and pe["schema"]==SCHEMA,"schema identity")
    need(m["header_inventory_sha256"]==MEMBER_PINS["header-namespaces.json"] and m["pe_inventory_sha256"]==MEMBER_PINS["pe-candidates.json"],"embedded inventory pin")
    need(suite["status"]=="Q2B_STATIC_INVENTORY_COMPLETE_NOT_QUALIFIED" and suite["run_id"]=="48812557406" and suite["commit"]=="1e5dbc9dae513028334403053d0d10d6016e1234" and suite["image"]==m["image_version"],"suite binding")
    for key in ("compiler_executed","helper_executed","link_executed","native_executed","compile_authority_used","execution_gate_open","acl_policy_changed","installation_performed"):
        need(suite.get(key) is False,"suite scope "+key)
    need(len(headers)==len(m["header_roots"])==6,"header root count")
    for root,summary,(kind,path,n,d) in zip(headers,m["header_roots"],ROOTS):
        need(root["kind"]==kind and root["path"]==path and summary=={"kind":kind,"path":path,"file_count":n,"directory_count":d},"header root identity")
        need(len(root["files"])==n and len(root["directories"])==d,"header membership count")
        ds=[relative(x) for x in root["directories"]]
        fs=[]
        for row in root["files"]:
            pin(row);fs.append(relative(row["relative"]))
        need(len(set(ds+fs))==len(ds)+len(fs),"duplicate or alias header path")
        for x in ds+fs:
            if "/" in x:need(x.rsplit("/",1)[0] in ds,"missing directory parent")
    need(m["pe_candidate_files"]==326 and len(pe["files"])==326 and len(pe["edges"])==12311 and len(pe["unresolved"])==m["unresolved_import_edges"]==91,"PE counts")
    names=set()
    for row in pe["files"]:
        pin(row);p=W(row["path"])
        need(str(p)==row["path"] and row["machine"]==0x8664,"PE path spelling or architecture")
        component(p.name)
        if row["path"]==CLANG:
            need(row["kind"]=="clang-root" and (row["size"],row["sha256"])==CLANG_PIN,"root PE pin")
        else:
            need(str(p.parent)==SYSTEM and row["kind"]=="static-pe-candidate" and (p.suffix.lower()==".dll" or p.name.lower()=="winspool.drv"),"unexpected candidate PE path")
        k=str(p).casefold();need(k not in names,"duplicate PE path");names.add(k)
    need(CLANG.casefold() in names,"missing clang")
    return True

def ordinary(path):
    guard()
    p=pathlib.Path(path)
    for q in (p,*p.parents):
        st=q.lstat()
        need(not stat.S_ISLNK(st.st_mode) and not(getattr(st,"st_file_attributes",0)&0x400),"reparse/symlink: "+str(q))
    need(str(p.resolve(strict=True)).casefold()==str(p).casefold(),"resolved path alias: "+str(p))
    return p.lstat()

def check_file(path,row):
    global TOTAL
    guard()
    before=ordinary(path)
    need(stat.S_ISREG(before.st_mode) and before.st_size==row["size"],"file size/type: "+str(path))
    need(TOTAL+before.st_size<=MAX_BYTES,"total byte budget")
    h=hashlib.sha256();n=0
    with pathlib.Path(path).open("rb") as f:
        opened=os.fstat(f.fileno())
        def ident(st):return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
        need(ident(opened)==ident(before),"opened identity drift")
        while True:
            guard();b=f.read(1024*1024)
            if not b:break
            h.update(b);n+=len(b);need(n<=before.st_size,"file grew")
        need(ident(os.fstat(f.fileno()))==ident(before),"handle identity drift")
    after=ordinary(path)
    need(ident(after)==ident(before) and n==row["size"] and h.hexdigest()==row["sha256"],"file pin drift: "+str(path))
    TOTAL+=n
    return (before.st_dev,before.st_ino)

def verify_tree(root,dirs,rows):
    root=pathlib.Path(root)
    need(stat.S_ISDIR(ordinary(root).st_mode),"root type")
    expect_dirs={relative(x):x for x in dirs}
    expect_files={relative(r["relative"]):r for r in rows}
    need(len(expect_dirs)==len(dirs) and len(expect_files)==len(rows) and not(set(expect_dirs)&set(expect_files)),"tree alias")
    actual_dirs=set();actual_files=set();ids=set()
    def err(e):raise e
    for directory,ds,fs in os.walk(root,followlinks=False,onerror=err):
        guard()
        for name in ds:
            p=pathlib.Path(directory)/name;k=relative(p.relative_to(root).as_posix())
            need(k in expect_dirs and k not in actual_dirs,"unexpected directory: "+str(p))
            need(p.relative_to(root).as_posix()==expect_dirs[k],"directory spelling drift")
            need(stat.S_ISDIR(ordinary(p).st_mode),"directory type")
            actual_dirs.add(k)
        for name in fs:
            p=pathlib.Path(directory)/name;rel=p.relative_to(root).as_posix();k=relative(rel)
            need(k in expect_files and k not in actual_files,"unexpected file: "+str(p))
            row=expect_files[k];need(rel==row["relative"],"file spelling drift")
            fid=check_file(p,row)
            need(fid not in ids,"duplicate file identity within header root")
            ids.add(fid);actual_files.add(k)
    need(actual_dirs==set(expect_dirs) and actual_files==set(expect_files),"missing tree members")
    return len(actual_files),len(actual_dirs)

def verify_sources(raw):
    need(len(raw)==36296 and blob(raw)==LEGACY_BLOB,"legacy bundle identity")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(len(z.namelist())==12 and len(set(z.namelist()))==12 and z.testzip() is None,"legacy archive integrity")
        actual={}
        for n,h in SOURCE_PINS.items():
            b=z.read("source/"+n);need(sha(b)==h,"source pin "+n)
            actual[n]={"size":len(b),"sha256":h}
    return actual

def file_version(path):
    # Reads the fixed version resource, not executable code of the target.
    v=ctypes.WinDLL(SYSTEM+r"\version.dll",winmode=0x800)
    DWORD=ctypes.c_uint32;UINT=ctypes.c_uint
    size=v.GetFileVersionInfoSizeW;size.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(DWORD)];size.restype=DWORD
    get=v.GetFileVersionInfoW;get.argtypes=[ctypes.c_wchar_p,DWORD,DWORD,ctypes.c_void_p];get.restype=ctypes.c_int
    query=v.VerQueryValueW;query.argtypes=[ctypes.c_void_p,ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_void_p),ctypes.POINTER(UINT)];query.restype=ctypes.c_int
    unused=DWORD();n=size(path,ctypes.byref(unused))
    need(52<=n<=1024*1024,"version resource size")
    buf=ctypes.create_string_buffer(n)
    need(get(path,0,n,buf)!=0,"version resource read")
    p=ctypes.c_void_p();length=UINT()
    need(query(buf,"\\",ctypes.byref(p),ctypes.byref(length))!=0 and p.value and length.value>=52,"fixed version resource")
    need(ctypes.addressof(buf)<=p.value<=ctypes.addressof(buf)+n-52,"version pointer bounds")
    words=(DWORD*13).from_address(p.value)
    need(words[0]==0xFEEF04BD,"VS_FIXEDFILEINFO signature")
    major,minor,micro,build=words[2]>>16,words[2]&65535,words[3]>>16,words[3]&65535
    need(major==19 and minor>0 and micro>0,"MSVC version unexpected")
    return {"major":major,"minor":minor,"micro":micro,"build":build,"compatibility_triple":f"{major}.{minor}.{micro}"}

def tests(data,models,source_raw,out):
    passed=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,TypeError,FileNotFoundError,zipfile.BadZipFile):
            passed.append(name);return
        raise AssertionError("negative test accepted: "+name)
    def edit(name,fn):
        x=copy.deepcopy(models);fn(*x)
        reject(name,lambda:validate_structure(*x))
    need(validate_structure(*models),"positive structure");passed.append("positive_pinned_structure")
    reject("tampered_archive",lambda:read_archive(data[:-1]+bytes([data[-1]^1])))
    reject("duplicate_json_key",lambda:load(b'{"x":1,"x":2}'))
    edit("gate_open",lambda m,h,p,s:m.__setitem__("execution_gate_open",True))
    edit("module_admission_open",lambda m,h,p,s:m.__setitem__("runtime_module_admission","AUTHORIZED"))
    edit("wrong_image",lambda m,h,p,s:m.__setitem__("image_version","20261129.381.1"))
    edit("missing_header",lambda m,h,p,s:h[0]["files"].pop())
    edit("duplicate_header_case_alias",lambda m,h,p,s:h[0]["files"][1].__setitem__("relative",h[0]["files"][0]["relative"].upper()))
    edit("traversal",lambda m,h,p,s:h[0]["files"][0].__setitem__("relative","../escape.h"))
    edit("alternate_data_stream",lambda m,h,p,s:h[0]["files"][0].__setitem__("relative","x.h:stream"))
    edit("trailing_dot",lambda m,h,p,s:h[0]["files"][0].__setitem__("relative","x.h."))
    edit("invalid_digest",lambda m,h,p,s:h[0]["files"][0].__setitem__("sha256","bad"))
    edit("unexpected_pe_path",lambda m,h,p,s:p["files"][1].__setitem__("path",r"C:\Other\kernel32.dll"))
    edit("duplicate_pe",lambda m,h,p,s:p["files"].__setitem__(1,copy.deepcopy(p["files"][0])))
    reject("legacy_source_bundle_tamper",lambda:verify_sources(source_raw[:-1]+bytes([source_raw[-1]^1])))
    fixture=out/"fixture"
    need(not fixture.exists(),"fixture already exists")
    fixture.mkdir()
    try:
        f=fixture/"x.h";f.write_bytes(b"test")
        rows=[{"relative":"x.h","size":4,"sha256":sha(b"test")}]
        need(verify_tree(fixture,[],rows)==(1,0),"fixture positive");passed.append("positive_exact_tree")
        f.write_bytes(b"TEST");reject("changed_file_bytes",lambda:verify_tree(fixture,[],rows))
        f.write_bytes(b"test");(fixture/"extra.h").write_bytes(b"extra")
        reject("added_file",lambda:verify_tree(fixture,[],rows));(fixture/"extra.h").unlink()
        f.unlink();reject("missing_file",lambda:verify_tree(fixture,[],rows))
        f.write_bytes(b"test");(fixture/"extra-dir").mkdir()
        reject("added_directory",lambda:verify_tree(fixture,[],rows))
    finally:shutil.rmtree(fixture)
    save(out/"fixture-tests.json",{"status":"PASS","count":len(passed),"passed":passed,"scope":"Static fixture tests only; no executable launched by validator."})
    return len(passed)

def main():
    repo,archive,out=map(pathlib.Path,sys.argv[1:])
    suite={"status":"FAIL","commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"image":os.environ.get("ImageVersion"),"compiler_executed":False,"link_executed":False,"native_executed":False,"compile_authority_used":False,"execution_gate_open":False,"acl_policy_changed":False}
    try:
        need(os.name=="nt","Windows only")
        verify_image(os.environ.get("ImageOS"),os.environ.get("RUNNER_ARCH"),os.environ.get("ImageVersion"))
        gate=(repo/"qa/v450/compile_approval_gate.json").read_bytes()
        cmd=(repo/"qa/v450/clang_q2c01_command_contract.json").read_bytes()
        suite["control_file_observations"]={"gate":{"git_blob":blob(gate),"bytes":len(gate),"crlf":gate.count(b"\r\n"),"lf":gate.count(b"\n")},"command":{"git_blob":blob(cmd),"bytes":len(cmd),"crlf":cmd.count(b"\r\n"),"lf":cmd.count(b"\n")}}
        need(blob(gate)==GATE_BLOB and load(gate)["approval_consumed"] is True and blob(cmd)==COMMAND_BLOB,"historical gate/command pin")
        contract=load(cmd);need(contract["template"]["include_order"]==[r[1] for r in ROOTS],"command include order")
        data=archive.read_bytes();models=read_archive(data)
        validate_structure(*models)
        m,headers,pe,prior=models
        source_raw=(repo/"qa/v448/compile_v448.zip").read_bytes()
        sources=verify_sources(source_raw)
        suite["fixture_tests"]=tests(data,models,source_raw,out)
        counts=[]
        for r in headers:
            n,d=verify_tree(r["path"],r["directories"],r["files"])
            counts.append({"path":r["path"],"files":n,"directories":d})
        suite["header_roots_verified"]=len(counts);suite["header_files_verified"]=sum(x["files"] for x in counts)
        suite["header_directories_verified"]=sum(x["directories"] for x in counts)
        ids=set()
        for row in pe["files"]:
            fid=check_file(row["path"],row);need(fid not in ids,"duplicate PE file identity");ids.add(fid)
        suite["pe_files_verified"]=len(ids)
        check_file(SCHEMA["path"],SCHEMA)
        cl_pin={"size":CL_PIN[0],"sha256":CL_PIN[1]}
        before=check_file(CL,cl_pin);version=file_version(CL);need(check_file(CL,cl_pin)==before,"MSVC identity changed around metadata read")
        suite["msvc_version"]=version
        marker="\${VERIFIED_MSVC_FILE_VERSION_TRIPLE}".replace("\\","")
        argv=list(contract["template"]["argv"])
        need(sum(x.count(marker) for x in argv)==1,"version marker")
        argv=[x.replace(marker,version["compatibility_triple"]) for x in argv]
        need(len(argv)==27 and argv[0]==CLANG and "/c" in argv and argv[-1].endswith("diagnostic_sdk_abi_v417.c") and sum(x.startswith("/Fo") for x in argv)==1,"command template")
        # Private-directory placeholders remain deliberately inert.
        result={"status":"CLOSED_CANDIDATE_MANIFEST_METADATA_BOUND_NOT_EXECUTION_AUTHORITY","execution_gate_open":False,"runtime_module_admission":"NOT_AUTHORIZED","image_os":"win22","image_version":m["image_version"],"runner_arch":"X64","inventory_archive_sha256":ZIP_SHA,"inventory_member_pins":MEMBER_PINS,"compiler":m["compiler"],"compiler_size":m["compiler_size"],"compiler_sha256":m["compiler_sha256"],"schema":SCHEMA,"source_pins":sources,"header_roots":counts,"pe_candidate_files_verified":len(ids),"msvc_compatibility":version,"argv_template":argv,"environment_template":contract["template"]["environment_rules"],"limits":contract["template"]["limits"],"limitations":["No execution authorization; private paths remain unbound.","Static candidates are not a runtime module allowlist.","Full ACL admission and monitor adaptation are not performed.","Snapshot and stable handle checks do not prove global hardlink/TOCTOU freedom.","Actual compiler arguments and behavior remain NOT_RUN."]}
        save(out/"closed-manifest.json",result)
        suite.update({"status":"Q2C02_READ_ONLY_VALIDATION_PASS_NOT_EXECUTION_AUTHORITY","source_pins_verified":len(sources),"manifest_sha256":sha((out/"closed-manifest.json").read_bytes()),"schema_verified":True})
        # Preserve exact upstream inventory bytes in the new evidence artifact.
        (out/"upstream-inventory.zip").write_bytes(data)
    except Exception as e:
        suite["error"]=repr(e)
        raise
    finally:
        suite["bytes_read"]=TOTAL;suite["elapsed_ms"]=round((time.monotonic()-START)*1000)
        save(out/"suite.json",suite)

if __name__=="__main__":main()
