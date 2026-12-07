"""Compare Java class-file structural metadata for exact Kotlin distribution/Maven pairs. No loading."""
import hashlib,io,json,os,pathlib,subprocess,sys,zipfile,collections
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
COMPILER_URL="https://github.com/JetBrains/kotlin/releases/download/v1.9.0/kotlin-compiler-1.9.0.zip"
COMPILER_SHA="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
MAVEN_MIRRORS=("https://maven-central.storage-download.googleapis.com/maven2/","https://repo.maven.apache.org/maven2/")
CANDIDATES={
 "androidExtensions":{"path":"org/jetbrains/kotlin/kotlin-android-extensions/1.9.0/kotlin-android-extensions-1.9.0.jar","sha256":"20675bbb2a7b6982a7144518a518b9a8965f90ae89b8c9878898012244a1ea33"},
 "parcelize":{"path":"org/jetbrains/kotlin/kotlin-parcelize-compiler/1.9.0/kotlin-parcelize-compiler-1.9.0.jar","sha256":"937f568ed9b27049955b6c2829823e0ea539acfcfc2956ee6d3b69e61a9ec148"}}
PAIRS=[
 ("androidCompiler","kotlinc/lib/android-extensions-compiler.jar","androidExtensions",None),
 ("androidRuntime","kotlinc/lib/android-extensions-runtime.jar","androidExtensions","kotlinx/android/"),
 ("parcelizeCompiler","kotlinc/lib/parcelize-compiler.jar","parcelize",None),
 ("parcelizeRuntime","kotlinc/lib/parcelize-runtime.jar","parcelize","kotlinx/parcelize/")]
def ck(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,x):(out/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(urls,path,cap,expected_sha,secs=60,retry_max=30):
    failures=[]
    part=path.with_name(path.name+".part")
    for url in urls:
        try:
            if part.exists():part.unlink()
            cmd=["curl","-fsSL","--proto","=https","--proto-redir","=https","--connect-timeout","20","--max-time",str(secs),"--retry","3","--retry-all-errors","--retry-delay","2","--retry-max-time",str(retry_max),"--max-filesize",str(cap),url,"-o",str(part)]
            subprocess.run(cmd,check=True,timeout=secs+retry_max+15)
            ck(part.is_file() and 0<part.stat().st_size<=cap,"download cap")
            actual=sha(part.read_bytes())
            ck(actual==expected_sha,"SHA-256 mismatch from {}: expected {}, got {}".format(url,expected_sha,actual))
            part.replace(path)
            return {"url":url,"bytes":path.stat().st_size,"sha256":actual}
        except Exception as exc:
            failures.append({"url":url,"error":"{}: {}".format(type(exc).__name__,str(exc)[:500])})
            try:part.unlink()
            except FileNotFoundError:pass
    raise RuntimeError("all pinned download sources failed: "+json.dumps(failures,sort_keys=True))
class Reader:
    def __init__(self,b):self.b=b;self.i=0
    def take(self,n):
        ck(0<=n<=len(self.b)-self.i,"truncated class")
        v=self.b[self.i:self.i+n];self.i+=n;return v
    def u1(self):return self.take(1)[0]
    def u2(self):return int.from_bytes(self.take(2),"big")
    def u4(self):return int.from_bytes(self.take(4),"big")
def parse(b):
    q=Reader(b);ck(q.take(4)==bytes.fromhex("cafebabe"),"class magic")
    minor=q.u2();major=q.u2();count=q.u2();cp=[None]*count;i=1;tags=[]
    while i<count:
        t=q.u1();tags.append(t)
        if t==1:cp[i]=(t,q.take(q.u2()).decode("utf-8","replace"))
        elif t in (3,4):cp[i]=(t,q.take(4))
        elif t in (5,6):cp[i]=(t,q.take(8));i+=1
        elif t in (7,8,16,19,20):cp[i]=(t,q.u2())
        elif t in (9,10,11,12,17,18):cp[i]=(t,q.u2(),q.u2())
        elif t==15:cp[i]=(t,q.u1(),q.u2())
        else:raise ValueError("constant pool tag")
        i+=1
    def utf(n):
        ck(0<n<len(cp) and cp[n] and cp[n][0]==1,"utf index")
        return cp[n][1]
    def cn(n):
        ck(0<n<len(cp) and cp[n] and cp[n][0]==7,"class index")
        return utf(cp[n][1])
    def attrs():
        names=[];source=None;code=None
        for unused in range(q.u2()):
            name=utf(q.u2());size=q.u4();raw=q.take(size);names.append(name)
            if name=="SourceFile" and size==2:source=utf(int.from_bytes(raw,"big"))
            if name=="Code":
                z=Reader(raw);z.u2();z.u2();body=z.take(z.u4());code=sha(body);z.take(z.u2()*8)
                for unused2 in range(z.u2()):utf(z.u2());z.take(z.u4())
                ck(z.i==len(raw),"code tail")
        return names,source,code
    access=q.u2();name=cn(q.u2());supidx=q.u2();sup=cn(supidx) if supidx else None
    interfaces=[cn(q.u2()) for unused in range(q.u2())]
    fields=[]
    for unused in range(q.u2()):
        a=q.u2();n=utf(q.u2());desc=utf(q.u2());an,src,code=attrs()
        fields.append((a,n,desc,tuple(sorted(an))))
    methods=[];codes={}
    for unused in range(q.u2()):
        a=q.u2();n=utf(q.u2());desc=utf(q.u2());an,src,code=attrs()
        methods.append((a,n,desc,tuple(sorted(an))))
        if code is not None:codes[n+desc]=code
    ca,source,unused=attrs();ck(q.i==len(b),"class tail")
    api={"minor":minor,"major":major,"access":access,"name":name,"super":sup,"interfaces":interfaces,"fields":sorted(fields),"methods":sorted(methods),"classAttributes":sorted(ca),"sourceFile":source}
    return {"structure":sha(json.dumps(api,sort_keys=True).encode()),"major":major,"minor":minor,"codes":codes,"methods":len(methods),"constantPoolCount":count,"classBytes":len(b)}
def jar_classes(raw,prefix=None):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        ck(z.testzip() is None,"jar CRC")
        result={}
        for x in z.infolist():
            if x.is_dir() or not x.filename.endswith(".class"):continue
            if prefix and not x.filename.startswith(prefix):continue
            result[x.filename]=z.read(x)
        return result,z.read("META-INF/MANIFEST.MF").decode("utf-8","replace") if "META-INF/MANIFEST.MF" in z.namelist() else ""
result={"schema":"ISSUE29_KOTLIN_CLASSFILE_DIFF/2","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"downloads":{}}
try:
    archive=root/"compiler.zip";result["downloads"]["compiler"]=fetch([COMPILER_URL],archive,80024303,COMPILER_SHA,secs=180,retry_max=30);ck(archive.stat().st_size==80024303,"compiler size pin")
    maven={}
    for k,meta in CANDIDATES.items():
        urls=[base+meta["path"] for base in MAVEN_MIRRORS]
        path=root/(k+".jar")
        result["downloads"][k]=fetch(urls,path,16*1024**2,meta["sha256"])
        maven[k]=path.read_bytes()
    reports=[]
    with zipfile.ZipFile(archive) as outer:
        for label,distpath,candidate,prefix in PAIRS:
            info=next(x for x in outer.infolist() if x.filename==distpath)
            distraw=outer.read(info)
            left,_=jar_classes(distraw,prefix)
            right,_=jar_classes(maven[candidate],prefix)
            common=sorted(set(left)&set(right));onlyleft=sorted(set(left)-set(right));onlyright=sorted(set(right)-set(left))
            samebytes=sum(left[k]==right[k] for k in common);sameapi=0;codematch=0;codediff=0;majors={};cp_counts={};samecp=0
            examples=[]
            for name in common:
                a=parse(left[name]);b=parse(right[name]);sameapi+=a["structure"]==b["structure"]
                key="{}/{}".format(a["major"],b["major"]);majors[key]=majors.get(key,0)+1
                cp_key="{}/{}".format(a["constantPoolCount"],b["constantPoolCount"]);cp_counts[cp_key]=cp_counts.get(cp_key,0)+1
                samecp+=a["constantPoolCount"]==b["constantPoolCount"]
                keys=set(a["codes"])&set(b["codes"])
                codematch+=sum(a["codes"][x]==b["codes"][x] for x in keys)
                codediff+=sum(a["codes"][x]!=b["codes"][x] for x in keys)+len(set(a["codes"])^set(b["codes"]))
                if len(examples)<8 and a["structure"]!=b["structure"]:examples.append({"class":name,"distributionMajor":a["major"],"mavenMajor":b["major"],"distributionMethods":a["methods"],"mavenMethods":b["methods"],"distributionConstantPoolCount":a["constantPoolCount"],"mavenConstantPoolCount":b["constantPoolCount"]})
            reports.append({"pair":label,"distributionJar":distpath,"distributionJarSha256":sha(distraw),"mavenArtifact":candidate,"distributionClassCount":len(left),"mavenClassCount":len(right),"commonClasses":len(common),"distributionOnlyClasses":onlyleft,"mavenOnlyClasses":onlyright,"byteIdenticalClasses":samebytes,"structureIdenticalClasses":sameapi,"structureDifferentClasses":len(common)-sameapi,"identicalMethodCodeBodies":codematch,"differentOrUnmatchedMethodCodeBodies":codediff,"equalConstantPoolCountClasses":samecp,"constantPoolCountPairs":cp_counts,"classMajorVersionPairs":majors,"structureDifferenceSamples":examples,"mavenJarSha256":CANDIDATES[candidate]["sha256"]})
    result["pairs"]=reports;result["status"]="CLASSFILE_STRUCTURE_CAPTURED_NOT_ADMITTED"
except Exception as exc:
    result["status"]="NOT_ACCEPTED"
    result["failure"]={"type":type(exc).__name__,"message":str(exc)[:2000]}
    raise
finally:
    put("classfile-diff.json",result)
