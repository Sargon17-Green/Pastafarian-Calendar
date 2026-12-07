"""Inspect 12 previously unmatched JARs; compare explicit Maven candidates.
No extraction into executable paths, class loading, Java or compiler execution.
"""
import hashlib,io,json,os,pathlib,re,stat,subprocess,sys,time,zipfile
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
PRIOR="27bafb7ff7ed1b93ffdff81c28712184dd7fd1525c22e8b638a620f2265ec37d"
PIN="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
NAME="kotlin-compiler-1.9.0.zip"
# Explicit candidate coordinates, not assertions of identity.
# Names come from the package names in the release SPDX or source JAR filenames.
CANDIDATES={
"android-extensions-compiler.jar":[("org.jetbrains.kotlin","kotlin-android-extensions", "1.9.0"),("org.jetbrains.kotlin","kotlin-android-extensions-compiler","1.9.0")],
"js.engines.jar":[("org.jetbrains.kotlin","js.engines","1.9.0")],
"kotlin-annotation-processing-cli.jar":[("org.jetbrains.kotlin","kotlin-annotation-processing-cli","1.9.0")],
"kotlin-ant.jar":[("org.jetbrains.kotlin","kotlin-ant","1.9.0")],
"kotlin-imports-dumper-compiler-plugin.jar":[("org.jetbrains.kotlin","kotlin-imports-dumper-compiler-plugin","1.9.0")],
"kotlin-preloader.jar":[("org.jetbrains.kotlin","kotlin-preloader","1.9.0")],
"kotlin-runner.jar":[("org.jetbrains.kotlin","kotlin-runner","1.9.0")],
"kotlin-stdlib-js-sources.jar":[("org.jetbrains.kotlin","kotlin-stdlib-js","1.9.0","sources")],
"kotlin-stdlib-sources.jar":[("org.jetbrains.kotlin","kotlin-stdlib","1.9.0","sources")],
"kotlinx-coroutines-core-jvm.jar":[],
"mutability-annotations-compat.jar":[("org.jetbrains.kotlin","mutability-annotations-compat","1.9.0")],
"parcelize-compiler.jar":[("org.jetbrains.kotlin","kotlin-parcelize-compiler","1.9.0")]}
def check(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def put(n,o):(out/n).write_text(json.dumps(o,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def safe_part(s):return bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",s)) and ".." not in s
def candidate(coord,expected):
    check(len(coord) in (3,4) and all(safe_part(x) for x in coord),"coordinate syntax")
    g,a,v=coord[:3]; classifier="-"+coord[3] if len(coord)==4 else ""
    uri="https://repo.maven.apache.org/maven2/"+g.replace(".","/")+"/"+a+"/"+v+"/"+a+"-"+v+classifier+".jar"
    path=root/"candidate.jar";path.unlink(missing_ok=True)
    t=subprocess.run(["curl","-sSL","--proto","=https","--proto-redir","=https","--max-time","20","--max-filesize","16777216","--output",str(path),"--write-out","%{http_code}",uri],capture_output=True,timeout=25)
    code=t.stdout.decode("ascii",errors="replace")
    r={"coordinate":list(coord),"url":uri,"curlExit":t.returncode,"httpStatus":code}
    if t.returncode==0 and code=="200" and path.is_file():
        h=digest(path);r.update({"bytes":path.stat().st_size,"sha256":h,"status":"EXACT_BYTES" if h==expected else "DIFFERENT_BYTES"})
    elif t.returncode==0 and code=="404":r["status"]="NOT_FOUND"
    else:r.update({"status":"FETCH_ERROR","stderr":t.stderr.decode("utf-8",errors="replace")[:1000]})
    path.unlink(missing_ok=True)
    return r
def inspect_jar(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos=z.infolist();check(len(infos)<=20000 and sum(i.file_size for i in infos)<=64*1024**2,"nested bounds")
        check(len({i.filename for i in infos})==len(infos),"duplicate nested names")
        check(z.testzip() is None,"nested CRC")
        meta={}
        for i in infos:
            n=i.filename
            if n.upper()=="META-INF/MANIFEST.MF" or (n.startswith("META-INF/maven/") and n.endswith("/pom.properties")) or (n.startswith("META-INF/") and n.endswith(".version")):
                check(i.file_size<=65536 and len(meta)<128,"metadata bounds")
                raw=z.read(i);meta[n]={"text":raw.decode("utf-8",errors="replace"),"sha256":sha(raw)}
        signatures=[i.filename for i in infos if re.fullmatch(r"(?i)META-INF/[^/]+\.(SF|RSA|DSA|EC)",i.filename)]
        return {"members":len(infos),"expandedBytes":sum(i.file_size for i in infos),"classes":sum(i.filename.endswith(".class") for i in infos),"metadata":meta,"signatureMembers":signatures}
r={"schema":"ISSUE29_KOTLIN_RESIDUAL_JARS/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
rows=[]
try:
    prior=root/"prior.zip"
    check(prior.stat().st_size==65217 and digest(prior)==PRIOR,"previous artifact pin")
    with zipfile.ZipFile(prior) as z:
        check(len(z.namelist())==7 and z.testzip() is None,"prior CRC")
        res=json.loads(z.read("result.json"))
        check(res["githubSha"]=="f01d6a883a99c8b30be47eb81a6af2c833bd5990" and res["runId"]=="47774118711" and res["archiveSha256"]==PIN,"prior identity")
        old=json.loads(z.read("member-crosswalk.json"))
        missing=[x for x in old if x["path"].endswith(".jar") and not(x["mavenMatches"] or x["spdxMatches"])]
        sbom=json.loads(z.read("kotlin-compiler-1.9.0.spdx.json"))
    check(len(missing)==12 and sum(x["bytes"] for x in missing)==4070300 and {pathlib.PurePosixPath(x["path"]).name for x in missing}==set(CANDIDATES),"exact residual scope")
    target=root/NAME
    subprocess.run(["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time","120","--max-filesize","80024303","https://github.com/JetBrains/kotlin/releases/download/v1.9.0/"+NAME,"-o",str(target)],check=True,timeout=130)
    check(target.stat().st_size==80024303 and digest(target)==PIN,"original archive pin")
    with zipfile.ZipFile(target) as z:
        members=[i for i in z.infolist() if not i.is_dir()]
        check(len(members)==118 and len({i.filename for i in members})==118,"outer member count")
        roots={i.filename.split("/")[0] for i in members};check(len(roots)==1,"outer root")
        bypath={i.filename.split("/",1)[1]:i for i in members}
        for x in missing:
            rel=x["path"];name=pathlib.PurePosixPath(rel).name;i=bypath[rel]
            check(i.file_size==x["bytes"] and i.file_size<=8*1024**2,"member size")
            raw=z.read(i);check(sha(raw)==x["sha256"],"residual member SHA256")
            row={"path":rel,"bytes":len(raw),"sha256":x["sha256"],"inspection":inspect_jar(raw),"candidates":[]}
            rows.append(row)
            coords=list(CANDIDATES[name])
            # Only infer coroutines version from literal embedded version metadata.
            if name=="kotlinx-coroutines-core-jvm.jar":
                versions=set()
                for key,v in row["inspection"]["metadata"].items():
                    if "coroutines" in key and key.endswith(".version"):
                        value=v["text"].strip()
                        if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?",value):versions.add(value)
                if len(versions)==1:coords.append(("org.jetbrains.kotlinx","kotlinx-coroutines-core-jvm",next(iter(versions))))
                row["embeddedVersionCandidates"]=sorted(versions)
            row["candidates"]=[candidate(coord,x["sha256"]) for coord in coords]
            row["status"]="ADDITIONAL_EXACT_MAVEN_MATCH" if any(a["status"]=="EXACT_BYTES" for a in row["candidates"]) else "NO_ADDITIONAL_EXACT_MATCH_ESTABLISHED"
    check(digest(target)==PIN,"original unchanged")
    r.update({"residualCount":len(rows),"residualBytes":sum(x["bytes"] for x in rows),"newExactMatches":sum(x["status"]=="ADDITIONAL_EXACT_MAVEN_MATCH" for x in rows),"candidateRequests":sum(len(x["candidates"]) for x in rows),"candidateFetchErrors":sum(a["status"]=="FETCH_ERROR" for x in rows for a in x["candidates"]),"signatureMemberJars":sum(bool(x["inspection"]["signatureMembers"]) for x in rows)})
    r["status"]="RESIDUAL_COMPONENT_EVIDENCE_CAPTURED_NOT_ADMITTED"
finally:
    put("residual-jars.json",rows);put("result.json",r)
