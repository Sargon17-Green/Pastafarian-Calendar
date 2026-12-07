"""Compare five explicitly scoped archive pairs as data; never load classes."""
import hashlib, io, json, os, pathlib, re, subprocess, sys, zipfile
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
PIN="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
PRIOR="e63d8e6e548ebb09e03984bd1e99982f497a003d4778add4fadd228136c0ff76"
TAG="bcf27812cd28041e0b9ffa3bfe52fc58c397d0eb"
SOURCE_BLOB="db75ba2a0359e8d6c6594ab1ee8a9aa45042cb8b"
COROUTINES="kotlinx-coroutines-core-jvm.jar"
EXPECTED={"android-extensions-compiler.jar","kotlin-stdlib-js-sources.jar","kotlin-stdlib-sources.jar","parcelize-compiler.jar",COROUTINES}
def check(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def put(n,o):(out/n).write_text(json.dumps(o,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(url,path,cap,seconds=60):
    subprocess.run(["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time",str(seconds),"--max-filesize",str(cap),url,"-o",str(path)],check=True,timeout=seconds+10)
    check(path.stat().st_size<=cap,"download cap")
def safe(s):
    check(s and "\\" not in s and not s.startswith("/") and all(x not in ("",".","..") for x in s.rstrip("/").split("/")),"unsafe archive member")
def inv(raw):
    check(len(raw)<=16*1024**2,"nested compressed cap")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        ii=z.infolist()
        check(len(ii)<=40000 and sum(i.file_size for i in ii)<=96*1024**2,"nested expansion cap")
        check(len({i.filename for i in ii})==len(ii),"duplicate name")
        files={};dirs=[]
        for i in ii:
            safe(i.filename)
            if i.is_dir():dirs.append(i.filename);continue
            with z.open(i) as f:h=hashlib.file_digest(f,"sha256").hexdigest()
            files[i.filename]={"bytes":i.file_size,"sha256":h}
        return files, sorted(dirs)
def compare(a,b):
    both=set(a)&set(b); equal=sorted(k for k in both if a[k]==b[k]); changed=sorted(both-set(equal))
    return {"equalCount":len(equal),"changedCount":len(changed),"leftOnlyCount":len(set(a)-set(b)),"rightOnlyCount":len(set(b)-set(a)),
            "equal":equal,"changed":[{"name":k,"left":a[k],"right":b[k]} for k in changed],"leftOnly":[{"name":k,**a[k]} for k in sorted(set(a)-set(b))],"rightOnly":[{"name":k,**b[k]} for k in sorted(set(b)-set(a))],
            "classCounts":{"equal":sum(k.endswith(".class") for k in equal),"changed":sum(k.endswith(".class") for k in changed),"leftOnly":sum(k.endswith(".class") for k in set(a)-set(b)),"rightOnly":sum(k.endswith(".class") for k in set(b)-set(a))}}
r={"schema":"ISSUE29_KOTLIN_CONTENT_COMPARISON/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
rows=[]
try:
    prior=root/"prior.zip"
    check(prior.stat().st_size==2940 and digest(prior)==PRIOR,"prior ZIP pin")
    with zipfile.ZipFile(prior) as z:
        check(len(z.namelist())==2 and z.testzip() is None,"prior CRC")
        res=json.loads(z.read("result.json")); old=json.loads(z.read("residual-jars.json"))
    check(res["githubSha"]=="815f25e8aff1328b6b12b59f0bc7fb044d61b608" and res["runId"]=="47774757867" and res["residualCount"]==12 and res["newExactMatches"]==0,"prior identity")
    selected=[x for x in old if any(a["status"]=="DIFFERENT_BYTES" for a in x["candidates"]) or pathlib.PurePosixPath(x["path"]).name==COROUTINES]
    check(len(selected)==5 and {pathlib.PurePosixPath(x["path"]).name for x in selected}==EXPECTED,"exact comparison scope")
    props=out/"versions.properties"
    fetch("https://raw.githubusercontent.com/JetBrains/kotlin/"+TAG+"/gradle/versions.properties",props,262144)
    b=props.read_bytes(); check(hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==SOURCE_BLOB,"source blob")
    matches=re.findall(r"(?m)^versions\.kotlinx-coroutines-core-jvm=([^\r\n]+)$",b.decode("utf-8"))
    check(matches==["1.5.0"],"source version")
    r["coroutinesSource"]={"commit":TAG,"blob":SOURCE_BLOB,"sha256":sha(b),"declaredVersion":matches[0],"limitation":"Source-declared version, not a proof of build provenance."}
    target=root/"compiler.zip"
    fetch("https://github.com/JetBrains/kotlin/releases/download/v1.9.0/kotlin-compiler-1.9.0.zip",target,80024303,180)
    check(target.stat().st_size==80024303 and digest(target)==PIN,"compiler ZIP pin")
    with zipfile.ZipFile(target) as z:
        ii=[i for i in z.infolist() if not i.is_dir()]
        check(len(ii)==118 and len({i.filename for i in ii})==118 and len({i.filename.split("/")[0] for i in ii})==1,"compiler member set")
        mapping={i.filename.split("/",1)[1]:i for i in ii}
        for x in selected:
            name=pathlib.PurePosixPath(x["path"]).name; i=mapping[x["path"]]
            check(i.file_size==x["bytes"] and i.file_size<=8*1024**2,"member size")
            left=z.read(i);check(sha(left)==x["sha256"],"member pin")
            if name==COROUTINES:
                url="https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-core-jvm/1.5.0/kotlinx-coroutines-core-jvm-1.5.0.jar"; expected=None
            else:
                candidates=[v for v in x["candidates"] if v["status"]=="DIFFERENT_BYTES"]
                check(len(candidates)==1,"one observed candidate")
                url=candidates[0]["url"];expected=candidates[0]["sha256"]
            check(url.startswith("https://repo.maven.apache.org/maven2/") and url.endswith(".jar"),"candidate origin")
            candidate=root/"candidate.jar"
            fetch(url,candidate,16*1024**2)
            right=candidate.read_bytes();h=sha(right)
            check(expected is None or h==expected,"previous candidate changed")
            a,ad=inv(left);b,bd=inv(right);delta=compare(a,b)
            classification="EXACT_ARCHIVE" if sha(left)==h else ("FILE_PAYLOAD_EQUAL" if not any(delta[k] for k in ("changedCount","leftOnlyCount","rightOnlyCount")) else "FILE_PAYLOAD_DIFFERENT")
            row={"path":x["path"],"leftSha256":x["sha256"],"rightSha256":h,"rightBytes":len(right),"rightUrl":url,"classification":classification,"leftFileCount":len(a),"rightFileCount":len(b),"directoryListsEqual":ad==bd,"comparison":delta}
            rows.append(row)
            put("pair-"+str(len(rows))+".json",{"left":a,"right":b,"leftDirectories":ad,"rightDirectories":bd,"summary":row})
            candidate.unlink()
    check(digest(target)==PIN,"compiler archive unchanged")
    r["pairCount"]=len(rows);r["classifications"]={k:sum(x["classification"]==k for x in rows) for k in ("EXACT_ARCHIVE","FILE_PAYLOAD_EQUAL","FILE_PAYLOAD_DIFFERENT")}
    r["status"]="FIVE_SCOPED_COMPARISONS_CAPTURED_NOT_ADMITTED"
finally:
    put("comparison.json",rows);put("result.json",r)
