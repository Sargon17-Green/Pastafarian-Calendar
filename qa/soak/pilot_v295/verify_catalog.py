"""Compile separately; call archived original catalog only, never F(c,t)."""
import hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    evidence=Path(sys.argv[1]).resolve();evidence.mkdir(exist_ok=True)
    original=Path("qa/soak/archive/pilot-v053-v273/v272.zip").read_bytes()
    require(sha(original)=="af834ec3584e25b0931192bfb8887cd92dd95b1ecd3576d1dc3651455132c9a0","outer archive")
    with zipfile.ZipFile(io.BytesIO(original)) as z:
        require(z.testzip() is None,"outer CRC")
        cats=json.loads(z.read("catalog-crosswalk.json"));old=z.read("real-original-v053.zip")
    require(sha(old)=="f87b2e925b4a400cff2e2469be5b873b66c89ca35498e8fcda1090ab55d5d390","nested archive")
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        require(z.testzip() is None,"nested CRC")
        jar=z.read("original-kotlin-v053.jar");raw=z.read("PROD-KT-CY/os-stdout.tsv")
    require(sha(jar)=="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6","archived jar")
    require(sha(raw)=="02508551a01aa6a7297ae7dbd0509d67a6a8567e0ddacb17e0816228a0ad3a2e","archived numeric rows")
    source=Path(__file__).with_name("NativeCatalogDateRenderer.kt")
    require(sha(source.read_bytes())=="738ab8f15718f4b498a734a3a2191f04cd3a42557acc47a4c4e59b4cb5617297","local tested source bytes changed")
    (evidence/"original-rows.tsv").write_bytes(raw)
    jarpath=evidence.parent/"original-v053.jar";jarpath.write_bytes(jar)
    compiler=Path(sys.argv[2]).resolve(strict=True)
    build=evidence/"renderer.jar"
    env={**os.environ,"LC_ALL":"C","JAVA_OPTS":"-Xmx512m -XX:ActiveProcessorCount=2"}
    cmd=[str(compiler),"-classpath",str(jarpath),str(source),"-d",str(build)]
    r=subprocess.run(cmd,env=env,capture_output=True,timeout=120)
    (evidence/"compile-stdout.bin").write_bytes(r.stdout);(evidence/"compile-stderr.bin").write_bytes(r.stderr)
    require(r.returncode==0,"renderer compilation failed")
    require(sha(jarpath.read_bytes())==sha(jar),"original JAR changed")
    base=["java","-Xmx128m","-XX:ActiveProcessorCount=2","-cp",os.pathsep.join(map(str,(build,jarpath))),"pastafari.NativeCatalogDateRenderer"]
    def run(label,args,inp,expected=None,err=None):
        r=subprocess.run(base+args,input=inp,env=env,capture_output=True,timeout=15)
        (evidence/(label+".stdout")).write_bytes(r.stdout);(evidence/(label+".stderr")).write_bytes(r.stderr)
        if err is None:require(r.returncode==0 and r.stdout==expected and not r.stderr,"unexpected output "+label)
        else:require(r.returncode!=0 and not r.stdout and err in r.stderr,"negative test failed "+label)
    exp=("VERSION\tcy-1.0.0\n"+"".join(f"{kind}\t{x['index']}\t{x['kotlin_catalog']}\n" for kind,key in (("C","cutlets"),("M","months")) for x in cats[key])).encode("utf8")
    require(len(cats["cutlets"])==17 and len(cats["months"])==47,"catalog cardinality")
    run("catalog",["--catalog-proof"],b"",expected=exp)
    output=[]
    for line in raw.splitlines(keepends=True):
        require(line.endswith(b"\n") and b"\r" not in line,"archived framing")
        fields=line[:-1].split(b"\t");require(len(fields)==7,"original field count")
        output.append(line[:-1]+b"\t"+cats["cutlets"][int(fields[3])-1]["kotlin_catalog"].encode("utf8")+b"\t"+cats["months"][int(fields[5])-1]["kotlin_catalog"].encode("utf8")+b"\n")
    require(len(output)==2,"historical row count")
    run("replay",["--replay-archived-rows"],raw,expected=b"".join(output))
    for i,(args,inp,err) in enumerate([
       ([],b"",b"E_NATIVE_DISPATCH_DISABLED"),
       (["--native"],b"",b"E_NATIVE_DISPATCH_DISABLED"),
       (["--replay-archived-rows"],b"0\t0\t5000\t18\t1\t1\t1\n",b"E_CATALOG_INDEX"),
       (["--replay-archived-rows"],b"0\t0\t5000\t1\t1\t48\t1\n",b"E_CATALOG_INDEX"),
       (["--replay-archived-rows"],b"0\t0\t5000\t1\t1\t1\n",b"E_DATE_FIELDS")]):
        run("negative-"+str(i),args,inp,err=err)
    result={"schema":"SOAK_V295_NATIVE_CATALOG_COMPONENT/1","catalog_entries":64,"archived_rows":2,"negative_tests":5,
        "native_date_calls":0,"whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True,
        "scope":"COMPONENT_NATIVE_CATALOG_RENDERING_OF_HISTORICAL_NUMERIC_ROWS_NOT_F","source_sha256":sha(source.read_bytes()),
        "original_jar_sha256":sha(jar),"renderer_jar_sha256":sha(build.read_bytes()),"catalog_sha256":sha(exp),"replay_sha256":sha(b"".join(output)),
        "locale":"LC_ALL=C","original_numeric_fields_preserved":True,"native_F_entrypoint_enabled":False}
    (evidence/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)
if __name__=="__main__":main()
