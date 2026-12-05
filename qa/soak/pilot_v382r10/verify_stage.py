"""V382R10 exact JDK/compiler archive-to-stage verification only; no target execution."""
import argparse, hashlib, json, os, re, shutil, stat, tempfile, time, zipfile
from pathlib import Path, PurePosixPath

PIN="f21f6cc64c12e232e64be3dc7a1a30832b9741c7316635e6493ec72d1f926a7f"
SPECS=[
 ("jdk","5dbb74a4edda94c2aae97a1e30f448db0ad9023a9466fe31a8c68377d9dfbac4",204850009,"jdk-inventory.json","5f318e9f6c7af6cc40a0388fcfc95faf7b503e32cd9d2162bf1a85c2ba628362",490,343359377),
 ("compiler","1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8",None,"compiler-inventory.json","23578bd3af1b16285b6ed08f80c79d251a7b0da73811ee924673a60402dd7ea4",118,87753047)]
MAX_FILES=50000
MAX_BYTES=3*1024**3
MAX_DEPTH=64
START=time.monotonic()
def check(ok,why):
    if not ok: raise ValueError(why)
def tick():
    check(time.monotonic()-START<480,"cooperative elapsed budget")
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(1024*1024):
            tick(); h.update(b)
    return h.hexdigest()
def shab(b):return hashlib.sha256(b).hexdigest()
def parts(name):
    check(name and "\\" not in name and not name.startswith("/") and not name.endswith("//"),"unsafe ZIP path")
    p=name.rstrip("/").split("/")
    check(len(p)<=MAX_DEPTH and all(x and x not in (".","..") and not x.endswith((" ",".")) and not re.search(r'[\x00-\x1f<>:"|?*]',x) and not re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?',x) for x in p),"unsafe path component "+repr(name))
    return p
def inventory(rows,count,size):
    check(isinstance(rows,list) and len(rows)==count and sum(x["bytes"] for x in rows)==size,"baseline size/count")
    out={}
    folded=set()
    for x in rows:
        p=x["path"];parts(p)
        check(p.casefold() not in folded and type(x["bytes"]) is int and x["bytes"]>=0 and re.fullmatch("[a-f0-9]{64}",x["sha256"]),"baseline invalid")
        folded.add(p.casefold());out[p]=(x["bytes"],x["sha256"])
    return out
def stage(zpath,dest,expected,pin,size):
    check(zpath.stat().st_size<=250*1024**2,"archive compressed cap")
    check(size is None or zpath.stat().st_size==size,"archive length mismatch")
    check(digest(zpath)==pin,"archive digest mismatch")
    with zipfile.ZipFile(zpath) as z:
        infos=z.infolist()
        check(len(infos)<=MAX_FILES and sum(i.file_size for i in infos)<=MAX_BYTES,"archive expansion cap")
        allparts=[parts(i.filename) for i in infos]
        roots={p[0] for p in allparts};check(len(roots)==1,"archive must have one root")
        entries={}; spellings={}; dirs=set()
        for i,p in zip(infos,allparts):
            tick()
            mode=(i.external_attr>>16)&0xffff
            check(stat.S_IFMT(mode) in (0,stat.S_IFREG,stat.S_IFDIR) and not (i.external_attr&0x400),"link/reparse/special ZIP member")
            check(not i.flag_bits&1,"encrypted ZIP member")
            full="/".join(p);key=full.casefold()
            check(key not in entries,"duplicate/casefold ZIP member")
            entries[key]=(i,p)
            for k in range(1,len(p)+1):
                sub="/".join(p[:k]); fold=sub.casefold()
                check(spellings.setdefault(fold,sub)==sub,"case-conflicting path component")
                if k<len(p) or i.is_dir(): dirs.add(sub)
        files={ "/".join(p[1:]):i for i,p in entries.values() if not i.is_dir() }
        check(set(files)==set(expected),"archive file set differs from V320")
        check(not any("/".join(p) in dirs for i,p in entries.values() if not i.is_dir()),"file-directory conflict")
        dest.mkdir()
        for d in sorted(dirs,key=lambda x:(x.count("/"),x)):
            rel=d.split("/")[1:]
            if rel: dest.joinpath(*rel).mkdir(exist_ok=True)
        observed=[]
        for rel,i in sorted(files.items()):
            tick()
            n,h=expected[rel];check(i.file_size==n,"archive member length "+rel)
            target=dest.joinpath(*rel.split("/"))
            check(target.parent.is_dir(),"unprepared directory")
            hh=hashlib.sha256();total=0
            with z.open(i) as src,target.open("xb") as dst:
                while b:=src.read(1024*1024):
                    tick();total+=len(b);check(total<=n,"expanded member exceeds pin");hh.update(b);dst.write(b)
            check(total==n and hh.hexdigest()==h and digest(target)==h,"source or copy hash mismatch "+rel)
            observed.append({"path":rel,"bytes":n,"sha256":h})
        # All entries observed; no target process, and no links followed.
        seen=set();seen_dirs=set()
        def fail(e):raise e
        for root,dd,ff in os.walk(dest,followlinks=False,onerror=fail):
            for n in dd+ff:
                tick();p=Path(root)/n;s=p.lstat()
                check(not (getattr(s,"st_file_attributes",0)&0x400) and not stat.S_ISLNK(s.st_mode),"reparse in stage")
                rel=p.relative_to(dest).as_posix()
                if stat.S_ISDIR(s.st_mode):seen_dirs.add(rel)
                else:
                    check(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"special/hardlinked file")
                    check(rel in expected and (s.st_size,digest(p))==expected[rel],"post-stage mismatch "+rel);seen.add(rel)
        check(seen==set(expected),"post-stage file set")
        expected_dirs={"/".join(d.split("/")[1:]) for d in dirs if "/" in d}
        check(seen_dirs==expected_dirs,"post-stage directory set")
    check(digest(zpath)==pin,"archive changed during staging")
    return {"archive_sha256":pin,"archive_bytes":zpath.stat().st_size,"files":len(observed),"bytes":sum(x["bytes"] for x in observed),"directories":sorted(seen_dirs),"inventory":observed}
def selftest():
    import io
    bad=["../x","a/../x","C:/x","/x","a\\b","a/NUL.txt","a/x.","a/x ","a//b","a/x:y"]
    for n in bad:
        try:parts(n)
        except ValueError:continue
        raise ValueError("accepted bad path "+n)
    check(parts("jdk/bin/java.exe")==["jdk","bin","java.exe"],"valid path rejected")
    # Positive complete staging and negative wrong digest, unexpected member,
    # case collision, and file/directory conflict on small fixtures.
    with tempfile.TemporaryDirectory() as t:
        p=Path(t); expected={"bin/test.bin":(3,shab(b"abc"))}
        def make(name,rows):
            q=p/name
            with zipfile.ZipFile(q,"w") as z:
                for n,b in rows:z.writestr(n,b)
            return q
        a=make("ok.zip",[("root/bin/test.bin",b"abc")])
        check(stage(a,p/"ok",expected,digest(a),a.stat().st_size)["files"]==1,"positive stage")
        variants=[
          (a,"0"*64),
          (make("extra.zip",[("root/bin/test.bin",b"abc"),("root/extra",b"x")]),None),
          (make("case.zip",[("root/bin/test.bin",b"abc"),("root/BIN/test.bin",b"abc")]),None),
          (make("conflict.zip",[("root/bin/test.bin",b"abc"),("root/bin",b"x")]),None)]
        for j,(q,pin) in enumerate(variants):
            try:stage(q,p/("bad"+str(j)),expected,pin or digest(q),q.stat().st_size)
            except ValueError:continue
            raise ValueError("accepted invalid archive "+str(j))
    return {"path_negative":len(bad),"archive_negative":4,"positive":1}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--evidence",type=Path,required=True);parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--jdk",type=Path,required=True);parser.add_argument("--compiler",type=Path,required=True)
    a=parser.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
    result={"schema":"V382R10_PINNED_DISTRIBUTION_STAGING/1","status":"NOT_ACCEPTED","qualification":False,"acl_isolation":"NOT_RUN","python_production_closure":"UNRESOLVED","runtime_executions":0,"native_date_calls":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"github_sha":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"stages":{}}
    root=None
    try:
        result["selftest"]=selftest()
        check(digest(a.baseline)==PIN,"V320 evidence digest")
        with zipfile.ZipFile(a.baseline) as z:
            check(z.testzip() is None,"V320 CRC")
            check(shab(z.read("fresh-compile-only.jar"))=="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6","historical JAR pin")
            check(shab(z.read("source-inventory.json"))=="492a0e09d8a38d0ac5aa5e82d84a550b9b2a4074dc9f04b14b1fefcb519534fe","source inventory pin")
            root=Path(tempfile.mkdtemp(prefix="v382r10-stage-",dir=os.environ.get("RUNNER_TEMP")))
            for name,pin,size,member,baselinehash,count,total in SPECS:
                raw=z.read(member);check(shab(raw)==baselinehash,"inventory pin")
                expected=inventory(json.loads(raw),count,total)
                result["stages"][name]=stage(getattr(a,name),root/name,expected,pin,size)
                print(name,count,total,"exact archive and stage bytes",flush=True)
        result["status"]="JDK_COMPILER_EXACT_STAGING_PASS_NOT_ADMITTED"
    except Exception as e:
        result["error"]={"type":type(e).__name__,"message":str(e)}
        raise
    finally:
        try:
            if root is not None:shutil.rmtree(root)
            result["cleanup"]="PASS" if root is None or not root.exists() else "FAILED"
        except Exception as e:
            result["cleanup"]="FAILED";result["cleanup_error"]=str(e);result["status"]="NOT_ACCEPTED"
        result["wall_seconds"]=round(time.monotonic()-START,3)
        (a.evidence/"result.json").write_text(json.dumps(result,indent=2,sort_keys=True),encoding="utf-8")
    check(result["cleanup"]=="PASS" and result["status"].endswith("PASS_NOT_ADMITTED"),"stage failed")
if __name__=="__main__":main()
