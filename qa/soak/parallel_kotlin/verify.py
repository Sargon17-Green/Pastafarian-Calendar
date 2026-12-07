"""Static comparison of exact compiler ZIP, release checksums, SPDX and Maven digest list."""
import hashlib,json,os,pathlib,re,subprocess,sys,zipfile
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
BASE="https://github.com/JetBrains/kotlin/releases/download/v1.9.0/"
NAME="kotlin-compiler-1.9.0.zip"
PIN="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
FILES={NAME:(115783464,80024303),NAME+".sha256":(115784450,64),"kotlin-compiler-1.9.0.spdx.json":(115784355,31240),"maven-1.9.0-sha256.txt":(115784009,109329)}
def check(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def put(n,obj):(out/n).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def download(url,p,cap,seconds=90):
    subprocess.run(["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time",str(seconds),"--max-filesize",str(cap),url,"-o",str(p)],check=True,timeout=seconds+10)
r={"schema":"ISSUE29_KOTLIN_PROVENANCE/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
try:
    meta=out/"release.json"
    download("https://api.github.com/repos/JetBrains/kotlin/releases/tags/v1.9.0",meta,4194304)
    release=json.loads(meta.read_bytes())
    check(release["tag_name"]=="v1.9.0" and not release["draft"] and not release["prerelease"],"release tag")
    r["releaseAssets"]=[{"name":a["name"],"id":a["id"],"size":a["size"],"digest":a.get("digest")} for a in release["assets"]]
    for name,(aid,size) in FILES.items():
        rows=[a for a in release["assets"] if a["name"]==name]
        check(len(rows)==1 and rows[0]["id"]==aid and rows[0]["size"]==size and rows[0]["browser_download_url"]==BASE+name,"asset metadata "+name)
        path=(root if name==NAME else out)/name
        download(BASE+name,path,size,180 if name==NAME else 90)
        check(path.stat().st_size==size,"asset size "+name)
    expected=(out/(NAME+".sha256")).read_text(encoding="ascii").strip()
    check(expected==PIN and digest(root/NAME)==PIN,"published SHA256 vs exact pinned archive")
    r["archiveSha256"]=PIN
    r["releaseMetadataHashes"]={n:digest(out/n) for n in FILES if n!=NAME}
    baseline=pathlib.Path("qa/soak/archive/v321-compile-only/v320.zip")
    check(digest(baseline)=="f21f6cc64c12e232e64be3dc7a1a30832b9741c7316635e6493ec72d1f926a7f","V320 archive")
    with zipfile.ZipFile(baseline) as z:
        raw=z.read("compiler-inventory.json")
        check(sha(raw)=="23578bd3af1b16285b6ed08f80c79d251a7b0da73811ee924673a60402dd7ea4","V320 inventory")
        inv=json.loads(raw)
    expected_files={x["path"]:(x["bytes"],x["sha256"]) for x in inv}
    check(len(inv)==len(expected_files)==118 and sum(x["bytes"] for x in inv)==87753047,"compiler inventory bounds")
    maven={}
    lines=(out/"maven-1.9.0-sha256.txt").read_text(encoding="utf-8").splitlines()
    unparsed=[]
    for line in lines:
        if not line.strip():continue
        matches=re.findall(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])",line)
        if len(matches)!=1:unparsed.append(line);continue
        maven.setdefault(matches[0].lower(),[]).append(line)
    check(bool(maven),"Maven digest format unrecognized")
    sbom=json.loads((out/"kotlin-compiler-1.9.0.spdx.json").read_bytes())
    check(str(sbom.get("spdxVersion","")).startswith("SPDX-"),"SPDX version")
    # Keep exact checksum evidence with its containing SPDX object, not guessed component identities.
    spdx={}
    def walk(v,path=()):
        if isinstance(v,dict):
            for ch in v.get("checksums",[]):
                if isinstance(ch,dict) and ch.get("algorithm")=="SHA256":
                    h=ch.get("checksumValue","").lower()
                    if re.fullmatch("[0-9a-f]{64}",h):spdx.setdefault(h,[]).append({"objectPath":list(path),"name":v.get("name",v.get("fileName")),"SPDXID":v.get("SPDXID")})
            for k,x in v.items():walk(x,path+(k,))
        elif isinstance(v,list):
            for i,x in enumerate(v):walk(x,path+(i,))
    walk(sbom)
    seen=set();rows=[]
    with zipfile.ZipFile(root/NAME) as z:
        infos=[i for i in z.infolist() if not i.is_dir()]
        check(len(infos)==118 and sum(i.file_size for i in infos)==87753047,"compiler ZIP count/bytes")
        roots={i.filename.split("/")[0] for i in infos};check(len(roots)==1,"single ZIP root")
        for i in infos:
            rel=i.filename.split("/",1)[1]
            check(rel in expected_files and rel not in seen,"unexpected file "+rel)
            n,h=expected_files[rel]
            check(i.file_size==n,"size "+rel)
            with z.open(i) as f:observed=hashlib.file_digest(f,"sha256").hexdigest()
            check(observed==h,"V320 member hash "+rel);seen.add(rel)
            rows.append({"path":rel,"bytes":n,"sha256":h,"mavenMatches":maven.get(h,[]),"spdxMatches":spdx.get(h,[])})
        check(seen==set(expected_files),"inventory closure")
    put("member-crosswalk.json",rows);put("unparsed-maven-lines.json",unparsed)
    r.update({"memberCount":len(rows),"mavenUniqueHashes":len(maven),"mavenUnparsedLines":len(unparsed),"spdxUniqueSha256":len(spdx),"spdxArchiveMatches":spdx.get(PIN,[]),"membersMatchingMaven":sum(bool(x["mavenMatches"]) for x in rows),"membersMatchingSpdx":sum(bool(x["spdxMatches"]) for x in rows),"jarCount":sum(x["path"].endswith(".jar") for x in rows),"jarsMatchingMaven":sum(x["path"].endswith(".jar") and bool(x["mavenMatches"]) for x in rows)})
    r["status"]="OFFICIAL_CHECKSUM_AND_COMPONENT_CROSSWALK_CAPTURED_NOT_ADMITTED"
finally:
    put("result.json",r)
