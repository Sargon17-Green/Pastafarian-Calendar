"""Verify detached signature of pinned Temurin archive; no extraction or execution."""
import hashlib,json,os,pathlib,re,subprocess,sys
root=pathlib.Path(sys.argv[1]); ev=pathlib.Path(sys.argv[2])
ev.mkdir(parents=True,exist_ok=True)
FPR="3B04D753C9050D9A5D343F39843C48A565F8F04B"
PIN="5dbb74a4edda94c2aae97a1e30f448db0ad9023a9466fe31a8c68377d9dfbac4"
NAME="OpenJDK21U-jdk_x64_windows_hotspot_21.0.8_9.zip"
URL="https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.8%2B9/"+NAME
def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def cmd(label,args,timeout=120):
    r=subprocess.run(args,capture_output=True,timeout=timeout)
    (ev/(label+".stdout.txt")).write_bytes(r.stdout)
    (ev/(label+".stderr.txt")).write_bytes(r.stderr)
    return r
def curl(url,path,maxbytes,seconds=120):
    r=subprocess.run(["curl","-fsSL","--proto","=https","--proto-redir","=https","--max-time",str(seconds),"--max-filesize",str(maxbytes),url,"-o",str(path)],timeout=seconds+10)
    require(r.returncode==0,"download "+path.name)
def gpg(home,*args):
    return ["gpg","--homedir",str(home),"--batch","--no-tty","--no-auto-key-retrieve","--no-auto-key-import",*args]
result={"schema":"ISSUE29_TEMURIN_GPG/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"issuerFingerprint":FPR,"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"independent_engine_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"cases":[]}
try:
    meta=ev/"release-metadata.json"
    curl("https://api.github.com/repos/adoptium/temurin21-binaries/releases/tags/jdk-21.0.8%2B9",meta,4194304)
    release=json.loads(meta.read_text())
    require(release["tag_name"]=="jdk-21.0.8+9" and not release["draft"] and not release["prerelease"],"exact official release")
    for name,aid,size,hashval in [(NAME,275280570,204850009,PIN),(NAME+".sig",275280513,310,"1220b54e205d46dc1ef854325bcc1691ddc2dfd31069ed9ce3edcc9b6b09ffad")]:
        entries=[a for a in release["assets"] if a["name"]==name]
        require(len(entries)==1,"unique release asset "+name)
        e=entries[0]
        require(e["id"]==aid and e["size"]==size and e["digest"]=="sha256:"+hashval and e["browser_download_url"]==URL+name[len(NAME):],"asset identity "+name)
    src=root/NAME; sig=ev/(NAME+".sig"); key=ev/"adoptium-key.asc"
    curl(URL,src,204850009,300);curl(URL+".sig",sig,65536)
    curl("https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x"+FPR,key,1048576)
    require(src.stat().st_size==204850009 and digest(src)==PIN,"archive pin")
    require(sig.stat().st_size==310 and digest(sig)=="1220b54e205d46dc1ef854325bcc1691ddc2dfd31069ed9ce3edcc9b6b09ffad","signature pin")
    result["archiveSha256"]=digest(src);result["signatureSha256"]=digest(sig);result["keySha256"]=digest(key)
    home=root/"keyring"; empty=root/"empty"
    home.mkdir(mode=0o700);empty.mkdir(mode=0o700)
    require(cmd("gpg-version",["gpg","--version"]).returncode==0,"gpg version")
    require(cmd("key-import",gpg(home,"--import",str(key))).returncode==0,"key import")
    listing=cmd("key-fingerprints",gpg(home,"--with-colons","--fingerprint","--list-keys"))
    require(listing.returncode==0,"key listing")
    prim=[];pending=False
    for line in listing.stdout.decode().splitlines():
        fields=line.split(":")
        if fields[0]=="pub":pending=True
        elif fields[0]=="fpr" and pending:prim.append(fields[9]);pending=False
    require(prim==[FPR],"exact primary fingerprint")
    r=cmd("original",gpg(home,"--status-fd","1","--verify",str(sig),str(src)))
    vals=[line.split() for line in r.stdout.decode().splitlines() if line.startswith("[GNUPG:] VALIDSIG ")]
    require(r.returncode==0 and len(vals)==1 and (vals[0][2]==FPR or vals[0][-1]==FPR),"original signature or signer")
    result["cases"].append({"name":"original","exit":r.returncode,"validsig":" ".join(vals[0])})
    bad=root/"modified.bin"
    with src.open("rb") as f,bad.open("xb") as o:
        import shutil
        shutil.copyfileobj(f,o,1024*1024)
    with bad.open("r+b") as f:
        f.seek(100);b=f.read(1);f.seek(100);f.write(bytes([b[0]^1]))
    result["modifiedSha256"]=digest(bad)
    r=cmd("modified",gpg(home,"--status-fd","1","--verify",str(sig),str(bad)))
    require(r.returncode!=0 and b"[GNUPG:] BADSIG " in r.stdout,"modified archive rejection")
    result["cases"].append({"name":"modified","exit":r.returncode,"status":"BADSIG"})
    r=cmd("no-key",gpg(empty,"--status-fd","1","--verify",str(sig),str(src)))
    require(r.returncode!=0 and b"[GNUPG:] NO_PUBKEY " in r.stdout,"empty keyring rejection")
    result["cases"].append({"name":"empty_keyring","exit":r.returncode,"status":"NO_PUBKEY"})
    require(digest(src)==PIN,"archive unchanged")
    result["status"]="TEMURIN_OPENPGP_PASS_NOT_ADMITTED"
finally:
    (ev/"result.json").write_text(json.dumps(result,indent=2)+"\n")
