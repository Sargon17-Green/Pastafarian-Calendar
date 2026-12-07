"""Verify plugin source origins and locate runtime classes in distribution JARs. No class loading."""
import hashlib,io,json,os,pathlib,subprocess,sys,zipfile,collections
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
TAG="bcf27812cd28041e0b9ffa3bfe52fc58c397d0eb"
TREES={"androidExtensions":"c77708a3d652c066c53f422363f924c90b1ce5f0","parcelize":"b2fdd064b887347b40a6b9dd8de74a58419aca1d"}
ARTIFACTS={
 "androidExtensions":{"jar":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-android-extensions/1.9.0/kotlin-android-extensions-1.9.0.jar","sources":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-android-extensions/1.9.0/kotlin-android-extensions-1.9.0-sources.jar"},
 "parcelize":{"jar":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-parcelize-compiler/1.9.0/kotlin-parcelize-compiler-1.9.0.jar","sources":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-parcelize-compiler/1.9.0/kotlin-parcelize-compiler-1.9.0-sources.jar"}}
COMPILER_URL="https://github.com/JetBrains/kotlin/releases/download/v1.9.0/kotlin-compiler-1.9.0.zip"
COMPILER_SHA="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
PREFIXES=("kotlinx/parcelize/","kotlinx/android/extensions/","kotlinx/android/parcel/")
def ck(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,x):(out/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(url,path,cap,headers=None,seconds=120):
    cmd=["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time",str(seconds),"--max-filesize",str(cap)]
    for h in headers or []:cmd.extend(["-H",h])
    cmd.extend([url,"-o",str(path)])
    subprocess.run(cmd,check=True,timeout=seconds+10)
    ck(path.is_file() and path.stat().st_size<=cap,"download cap")
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()
r={"schema":"ISSUE29_KOTLIN_RUNTIME_PACKAGING/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"sourceTag":TAG,"sourceCommit":TAG,"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
try:
    gh=os.environ["GH_TOKEN"];source_reports=[]
    for key,tree in TREES.items():
        tp=root/(key+"-tree.json")
        fetch("https://api.github.com/repos/JetBrains/kotlin/git/trees/"+tree+"?recursive=1",tp,8*1024**2,["Authorization: Bearer "+gh,"Accept: application/vnd.github+json"])
        tj=json.loads(tp.read_bytes());ck(not tj.get("truncated"),"tree truncated")
        files=[]
        for x in tj["tree"]:
            path=x["path"]
            if x["type"]!="blob" or not path.endswith(".kt") or "/src/" not in path:continue
            if key=="androidExtensions" and not (path.startswith("android-extensions-compiler/src/") or path.startswith("android-extensions-runtime/src/")):continue
            if key=="parcelize" and not (path.startswith("parcelize-compiler/") or path.startswith("parcelize-runtime/")):continue
            files.append({"path":path,"blob":x["sha"]})
        byblob=collections.defaultdict(list)
        for x in files:byblob[x["blob"]].append(x["path"])
        sourcejar=root/(key+"-sources.jar");fetch(ARTIFACTS[key]["sources"],sourcejar,16*1024**2)
        with zipfile.ZipFile(sourcejar) as z:
            ck(z.testzip() is None,"source jar CRC")
            entries=[x for x in z.infolist() if not x.is_dir() and x.filename.endswith(".kt")]
            matched=[];unmatched=[]
            for x in entries:
                raw=z.read(x);h=gitblob(raw)
                if h in byblob:matched.append({"jarPath":x.filename,"sourcePaths":byblob[h],"gitBlob":h})
                else:unmatched.append({"jarPath":x.filename,"bytes":len(raw),"sha256":sha(raw),"gitBlob":h})
        source_reports.append({"name":key,"sourceJarBytes":sourcejar.stat().st_size,"sourceJarSha256":sha(sourcejar.read_bytes()),"jarKotlinFiles":len(entries),"exactSourceMatches":len(matched),"unmatchedJarFiles":unmatched,"sourceTreeFiles":len(files),"sourceTreeFilesMatched":len(set(x["gitBlob"] for x in matched)),"sourceTreeUnmatched":len(files)-len(set(x["gitBlob"] for x in matched)),"matched":matched})
    compiler=root/"compiler.zip";fetch(COMPILER_URL,compiler,80024303,seconds=180)
    ck(compiler.stat().st_size==80024303 and sha(compiler.read_bytes())==COMPILER_SHA,"compiler archive pin")
    dist={}
    with zipfile.ZipFile(compiler) as outer:
        jars=[x for x in outer.infolist() if not x.is_dir() and x.filename.endswith(".jar") and any(k in x.filename.lower() for k in ("android","parcelize","runtime"))]
        for info in jars:
            raw=outer.read(info)
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    found={}
                    for x in z.infolist():
                        if x.is_dir() or not x.filename.endswith(".class"):continue
                        if any(x.filename.startswith(p) for p in PREFIXES):
                            found[x.filename]=sha(z.read(x))
                    dist[info.filename]={"jarBytes":len(raw),"jarSha256":sha(raw),"targetClassCount":len(found),"classes":found}
            except zipfile.BadZipFile:
                continue
    candidate_reports=[]
    for key,urls in ARTIFACTS.items():
        jar=root/(key+".jar");fetch(urls["jar"],jar,16*1024**2)
        with zipfile.ZipFile(jar) as z:
            found={}
            for x in z.infolist():
                if x.is_dir() or not x.filename.endswith(".class"):continue
                if any(x.filename.startswith(p) for p in PREFIXES):found[x.filename]=sha(z.read(x))
        matches=[]
        for name,meta in dist.items():
            exact=[k for k,h in found.items() if meta["classes"].get(k)==h]
            if exact:matches.append({"distributionJar":name,"exactClasses":len(exact),"classNames":exact})
        candidate_reports.append({"name":key,"jarSha256":sha(jar.read_bytes()),"targetClassCount":len(found),"distributionMatches":matches,"candidateClasses":found})
    r["sourceCrosswalk"]=source_reports;r["distributionJars"]=dist;r["mavenCandidates"]=candidate_reports
    r["status"]="RUNTIME_PACKAGING_AND_SOURCE_BLOBS_CAPTURED_NOT_ADMITTED"
finally:
    put("runtime-packaging.json",r)
