"""Detached signature verification of archived bytes; no installer execution."""
import hashlib, json, os, pathlib, subprocess, sys, zipfile
root=pathlib.Path(sys.argv[1]); ev=pathlib.Path(sys.argv[2])
ev.mkdir(parents=True,exist_ok=True)
def require(ok,why):
    if not ok: raise ValueError(why)
def sha(b): return hashlib.sha256(b).hexdigest()
result={"schema":"ISSUE29_PARALLEL_SIGSTORE/1","status":"NOT_ACCEPTED","githubSha":os.environ["GITHUB_SHA"],"runId":os.environ["GITHUB_RUN_ID"],"historical_revocation_verified":False,"trust_admitted":False,"system_images_qualified":False,"admitted_engines":0,"native_date_calls":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,"cases":[]}
try:
    raw=(root/"prior.zip").read_bytes()
    require(len(raw)==26693610 and sha(raw)=="24fa6d83a33db95bbee7a23babfd465c500e91321ef4dc67363a172bba40cc8f","outer pin")
    with zipfile.ZipFile(root/"prior.zip") as z:
        require(len(z.namelist())==5 and z.testzip() is None,"archive CRC")
        name="python-3.12.10-amd64.exe"
        data=z.read(name); bundle=z.read(name+".sigstore")
    require(len(data)==26964224 and sha(data)=="67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb","installer pin")
    require(len(bundle)==5059 and sha(bundle)=="7afb12068e14450b609d752df3bfdebf3ccfe14d476fa6b951e8fdb77fc9f29d","bundle pin")
    src=root/name; sig=root/(name+".sigstore"); src.write_bytes(data);sig.write_bytes(bundle)
    bad=root/"modified.bin"; changed=bytearray(data);changed[100]^=1;bad.write_bytes(changed)
    result["installerSha256"]=sha(data);result["bundleSha256"]=sha(bundle);result["modifiedSha256"]=sha(changed)
    for label,identity,file,expected,offline in [
      ("original","thomas@python.org",src,0,False),
      ("modified_artifact","thomas@python.org",bad,1,True),
      ("wrong_identity","unrelated@example.invalid",src,1,True),
      ("original_offline","thomas@python.org",src,0,True)]:
        args=[sys.executable,"-m","sigstore","verify","identity","--bundle",str(sig),"--cert-identity",identity,"--cert-oidc-issuer","https://accounts.google.com"]
        if offline:args.append("--offline")
        args.append(str(file))
        r=subprocess.run(args,capture_output=True,timeout=120)
        (ev/(label+".stdout.txt")).write_bytes(r.stdout);(ev/(label+".stderr.txt")).write_bytes(r.stderr)
        result["cases"].append({"label":label,"exit":r.returncode,"expected":expected,"offline":offline})
        require(r.returncode==expected,label+" unexpected exit")
    result["status"]="CLIENT_VERIFICATION_AND_CONTROLS_REPORTED_PASS_NOT_ADMITTED"
finally:
    (ev/"result.json").write_text(json.dumps(result,indent=2)+"\n")
