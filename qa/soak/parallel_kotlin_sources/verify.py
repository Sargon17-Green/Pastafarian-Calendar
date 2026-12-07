"""Compare Maven source JAR bytes to exact JetBrains Kotlin v1.9.0 source-tree blobs."""
import hashlib,json,os,pathlib,subprocess,sys,zipfile,collections
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
TAG="bcf27812cd28041e0b9ffa3bfe52fc58c397d0eb"
TREES={"androidExtensions":"c77708a3d652c066c53f422363f924c90b1ce5f0","parcelize":"b2fdd064b887347b40a6b9dd8de74a58419aca1d"}
SOURCES={"androidExtensions":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-android-extensions/1.9.0/kotlin-android-extensions-1.9.0-sources.jar","parcelize":"https://repo.maven.apache.org/maven2/org/jetbrains/kotlin/kotlin-parcelize-compiler/1.9.0/kotlin-parcelize-compiler-1.9.0-sources.jar"}
def ck(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,x):(out/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(url,path,cap,headers=None):
    cmd=["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize",str(cap)]
    for h in headers or []:cmd.extend(["-H",h])
    cmd.extend([url,"-o",str(path)])
    subprocess.run(cmd,check=True,timeout=100)
    ck(path.is_file() and path.stat().st_size<=cap,"download cap")
def blob_sha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()
r={"schema":"ISSUE29_KOTLIN_PLUGIN_SOURCE_CROSSWALK/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"sourceTag":TAG,"sourceCommit":"bcf27812cd28041e0b9ffa3bfe52fc58c397d0eb","historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
try:
    gh=os.environ["GH_TOKEN"]
    reports=[]
    for key,tree in TREES.items():
        tp=root/(key+"-tree.json")
        url="https://api.github.com/repos/JetBrains/kotlin/git/trees/"+tree+"?recursive=1"
        fetch(url,tp,8*1024**2,["Authorization: Bearer "+gh,"Accept: application/vnd.github+json"])
        tj=json.loads(tp.read_bytes());ck(not tj.get("truncated"),"source tree truncated")
        source_rows=[]
        for x in tj["tree"]:
            path=x["path"]
            if x["type"]!="blob" or not path.endswith(".kt"):continue
            if key=="androidExtensions" and not path.startswith("android-extensions-compiler/src/"):continue
            if key=="parcelize" and not (path.startswith("parcelize-compiler/") or path.startswith("parcelize-runtime/")):continue
            if "/src/" not in path:continue
            source_rows.append({"path":path,"blob":x["sha"]})
        byblob=collections.defaultdict(list)
        for x in source_rows:byblob[x["blob"]].append(x["path"])
        jar=root/(key+"-sources.jar");fetch(SOURCES[key],jar,16*1024**2)
        with zipfile.ZipFile(jar) as z:
            ck(z.testzip() is None,"source jar CRC")
            entries=[x for x in z.infolist() if not x.is_dir() and x.filename.endswith(".kt")]
            matched=[];unmatched=[]
            for x in entries:
                raw=z.read(x);bh=blob_sha(raw)
                if bh in byblob:matched.append({"jarPath":x.filename,"sourcePaths":byblob[bh],"sha1":bh,"sha256":sha(raw)})
                else:unmatched.append({"jarPath":x.filename,"bytes":len(raw),"sha256":sha(raw),"gitBlobSha1":bh})
        matched_blobs={x["sha1"] for x in matched}
        reports.append({"name":key,"sourceJarBytes":jar.stat().st_size,"sourceJarSha256":sha(jar.read_bytes()),"jarKotlinFiles":len(entries),"exactSourceMatches":len(matched),"unmatchedJarFiles":unmatched,"sourceTreeFiles":len(source_rows),"sourceTreeFilesMatched":len(matched_blobs),"sourceTreeUnmatchedCount":len(source_rows)-len(matched_blobs),"matched":matched,"treeSha":tree,"treeTruncated":tj.get("truncated",False)})
    r["reports"]=reports;r["status"]="PLUGIN_SOURCE_BLOB_CROSSWALK_CAPTURED_NOT_ADMITTED"
finally:
    put("source-crosswalk.json",r)
