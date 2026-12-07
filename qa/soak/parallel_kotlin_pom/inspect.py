"""Capture exact Maven POM publication metadata for the five inspected Kotlin artifacts."""
import hashlib,json,os,pathlib,subprocess,sys,xml.etree.ElementTree as ET,zipfile
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
PRIOR_SHA="6a5fa209fc4009d8c67d4699edcce0125d0c5ea9d296480e3f5420bc37b35621"
def ck(v,m):
    if not v:raise ValueError(m)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def put(n,x):(out/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def fetch(url,path,cap):
    subprocess.run(["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize",str(cap),url,"-o",str(path)],check=True,timeout=100)
    ck(path.is_file() and path.stat().st_size<=cap,"download cap")
def parse(raw):
    e=ET.fromstring(raw);ns={"m":"http://maven.apache.org/POM/4.0.0"}
    def val(node,key):
        x=node.find("m:"+key,ns)
        return x.text.strip() if x is not None and x.text else None
    parent=e.find("m:parent",ns)
    pg=val(parent,"groupId") if parent is not None else None
    pv=val(parent,"version") if parent is not None else None
    scm=e.find("m:scm",ns);scmdata={}
    if scm is not None:
        for k in ("url","tag","connection"):
            scmdata[k]=val(scm,k)
    deps=[];ds=e.find("m:dependencies",ns)
    if ds is not None:
        for x in ds.findall("m:dependency",ns):
            deps.append({k:val(x,k) for k in ("groupId","artifactId","version","scope","optional")})
    return {"groupId":val(e,"groupId") or pg,"artifactId":val(e,"artifactId"),"version":val(e,"version") or pv,"packaging":val(e,"packaging"),"name":val(e,"name"),"scm":scmdata,"dependencies":deps}
r={"schema":"ISSUE29_KOTLIN_POM_AUDIT/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
try:
    prior=root/"prior.zip"
    ck(prior.stat().st_size==274179 and digest(prior)==PRIOR_SHA,"prior artifact pin")
    with zipfile.ZipFile(prior) as z:
        ck(z.testzip() is None and len(z.namelist())==8,"prior artifact CRC")
        rows=json.loads(z.read("comparison.json"))
    reports=[]
    for row in rows:
        url=row["rightUrl"]
        if row["path"].endswith("kotlinx-coroutines-core-jvm.jar"):
            pomurl="https://repo.maven.apache.org/maven2/org/jetbrains/kotlinx/kotlinx-coroutines-core-jvm/1.5.0/kotlinx-coroutines-core-jvm-1.5.0.pom"
        else:
            filename=url.rsplit("/",1)[1].replace("-sources.jar",".pom").replace(".jar",".pom")
            pomurl=url.rsplit("/",1)[0]+"/"+filename
        path=root/(str(len(reports))+".pom");fetch(pomurl,path,1048576)
        item={"jar":row["path"].split("/")[-1],"candidateJar":url,"pomUrl":pomurl,"pomSha256":digest(path),"pom":parse(path.read_bytes())}
        reports.append(item)
    r["pomCount"]=len(reports);r["pomReports"]=reports
    r["status"]="EXACT_MAVEN_POM_METADATA_CAPTURED_NOT_ADMITTED"
finally:
    put("pom-audit.json",r)
