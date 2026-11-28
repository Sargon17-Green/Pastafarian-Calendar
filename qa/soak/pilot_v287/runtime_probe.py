"""Windows runtime closure and exact JVM LF probe. No original converter invocation.
The installed CI runtimes are observed, not the user's local environment.
"""
import hashlib,io,json,os,struct,subprocess,sys,zipfile
from pathlib import Path
from win_non_killing import run_observed,digest
from native_plan import require_native_admission
ARCHIVE_SHA="af834ec3584e25b0931192bfb8887cd92dd95b1ecd3576d1dc3651455132c9a0"
ORIGINAL_SHA="f87b2e925b4a400cff2e2469be5b873b66c89ca35498e8fcda1090ab55d5d390"
JAR_SHA="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def write(path,o):
    with path.open("xb") as f:f.write(canonical(o)+b"\n");f.flush();os.fsync(f.fileno())
def inventory(root,*,python_alias=False):
    root=root.resolve(strict=True); rows=[]; total=0
    for base,dirs,files in os.walk(root,followlinks=False):
        dirs.sort();files.sort()
        for n in dirs:
            d=Path(base)/n
            require(not d.is_symlink() and not d.is_junction(),"runtime directory link "+str(d))
        for n in files:
            f=Path(base)/n
            if f.is_symlink():
                require(python_alias and f.parent==root and f.name in ("python3.exe",f"python{sys.version_info.major}.{sys.version_info.minor}.exe"),"unexpected runtime alias "+str(f))
                target=f.resolve(strict=True)
                require(target==root/"python.exe" and target.is_file() and not target.is_symlink(),"Python alias target outside exact executable "+str(f))
                rows.append({"path":f.relative_to(root).as_posix(),"kind":"PYTHON_EXECUTABLE_ALIAS","target":"python.exe","link_text":os.readlink(f),"bytes":target.stat().st_size,"sha256":digest(target)})
                continue
            require(f.is_file(),"unsafe runtime member "+str(f))
            size=f.stat().st_size;total+=size
            require(total<=3*1024**3 and len(rows)<50000,"runtime inventory budget exceeded")
            rows.append({"path":f.relative_to(root).as_posix(),"bytes":size,"sha256":digest(f)})
    rows.sort(key=lambda x:x["path"])
    require(rows,"empty runtime closure")
    return {"files":rows,"file_count":len(rows),"bytes":total,"sha256":sha(canonical(rows))}
def original_jar(archive):
    raw=archive.read_bytes();require(sha(raw)==ARCHIVE_SHA,"v272 archive changed")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None,"outer archive CRC")
        old=z.read("real-original-v053.zip")
    require(sha(old)==ORIGINAL_SHA,"v053 archive changed")
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        require(z.testzip() is None,"nested archive CRC")
        jar=z.read("original-kotlin-v053.jar")
    require(sha(jar)==JAR_SHA,"original JAR changed")
    versions={}
    with zipfile.ZipFile(io.BytesIO(jar)) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),"JAR integrity")
        bridge="pastafari/Post55ProductionDateBridge.class"
        require(bridge in z.namelist(),"original bridge absent")
        for n in z.namelist():
            if n.endswith(".class"):
                b=z.read(n);require(b[:4]==b"\xca\xfe\xba\xbe" and len(b)>=8,"invalid class")
                major=struct.unpack(">H",b[6:8])[0]
                versions[major]=versions.get(major,0)+1
        bridge_major=struct.unpack(">H",z.read(bridge)[6:8])[0]
    return {"jar_sha256":JAR_SHA,"class_major_counts":versions,"bridge_major":bridge_major,
       "jar_executed":False,"compatibility_note":"class-file version check only; no class loading of original JAR"}
def checked_report(r,argv,stdin,out,work):
    require(r["status"]=="EXITED" and r["exit_code"]==0,"probe process failed "+str(r))
    require(r["job_assigned_before_resume"] and r["cleanup_exit_confirmed"] and r["resumed"],"probe lifecycle")
    require(r["wall_limit_seconds"] is None and r["killed_for_slowness"] is False,"wrong policy")
    require(r["argv"]==argv and r["stdin_sha256"]==sha(stdin),"probe command mismatch")
    require(r["exe_sha256_before"]==r["exe_sha256_after"]==digest(argv[0]),"runtime executable mismatch")
    require((work/"stdout.bin").read_bytes()==out and (work/"stderr.bin").read_bytes()==b"","unexpected original probe bytes")
    require(r["stdout_sha256"]==sha(out) and r["stderr_sha256"]==sha(b""),"probe stream receipt mismatch")
    i=json.loads((work/"identity.json").read_bytes())
    require((i["pid"],i["creation_filetime"])==(r["pid"],r["creation_filetime"]),"identity mismatch")
def main():
    require(os.name=="nt" and sys.version_info>=(3,12),"Windows Python 3.12+ required")
    try:require_native_admission()
    except PermissionError:pass
    else:raise RuntimeError("native hold not active")
    evidence=Path(sys.argv[1]).resolve(strict=True);archive=Path(sys.argv[2]).resolve(strict=True)
    pyroot=Path(sys.base_prefix).resolve(strict=True);jdk=Path(os.environ["JAVA_HOME"]).resolve(strict=True)
    py=Path(sys.executable).resolve(strict=True);java=jdk/"bin/java.exe";javac=jdk/"bin/javac.exe"
    require(py.is_relative_to(pyroot),"Python executable outside runtime tree")
    before={"python":inventory(pyroot,python_alias=True),"jdk":inventory(jdk)}
    write(evidence/"runtime-inventory-before.json",before)
    jar=original_jar(archive);write(evidence/"original-jar-static.json",jar)
    build=evidence/"probe-build";build.mkdir()
    source=build/"LfProbe.java"
    source.write_bytes(b'import java.nio.charset.StandardCharsets;\npublic class LfProbe { public static void main(String[] a) throws Exception { byte[] input=System.in.readAllBytes(); if (!java.util.Arrays.equals(input,"QA\\t1\\n".getBytes(StandardCharsets.US_ASCII))) throw new IllegalArgumentException("input"); System.out.println("QA\\t1"); System.out.println("QA\\t2"); } }\n')
    # Compiler runs only this tiny, non-calendar source.
    build_result=subprocess.run([str(javac),"-encoding","UTF-8",str(source)],cwd=build,capture_output=True,timeout=45)
    (build/"javac-stdout.bin").write_bytes(build_result.stdout);(build/"javac-stderr.bin").write_bytes(build_result.stderr)
    require(build_result.returncode==0 and not build_result.stderr,"probe compile failed")
    require((build/"LfProbe.class").is_file(),"missing probe class")
    pywork=evidence/"python-probe";pywork.mkdir()
    pyargv=[str(py),"-I","-B","-c","import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())"]
    data=b"QA\t1\n";r=run_observed(pyargv,pywork,data)
    checked_report(r,pyargv,data,data,pywork)
    jwork=evidence/"jvm-probe";jwork.mkdir()
    # The literal LF argument and JVM flags match v283's command construction.
    jargv=[str(java),"-Dline.separator=\n","-Xmx512m","-XX:MaxDirectMemorySize=128m",
        "-XX:MaxMetaspaceSize=192m","-XX:ReservedCodeCacheSize=64m","-XX:ActiveProcessorCount=2",
        "-cp",str(build),"LfProbe"]
    r=run_observed(jargv,jwork,data)
    checked_report(r,jargv,data,b"QA\t1\nQA\t2\n",jwork)
    after={"python":inventory(pyroot,python_alias=True),"jdk":inventory(jdk)}
    write(evidence/"runtime-inventory-after.json",after)
    require(before==after,"runtime files changed during probes")
    version=subprocess.run([str(java),"-version"],capture_output=True,timeout=15)
    require(version.returncode==0,"java version failed")
    (evidence/"java-version.bin").write_bytes(version.stdout+version.stderr)
    result={"schema":"SOAK_V287_WINDOWS_RUNTIME_PROBE/1","python_version":sys.version,
        "java_version":(version.stdout+version.stderr).decode("utf8",errors="replace"),
        "python_executable_sha256":digest(py),"java_executable_sha256":digest(java),"javac_executable_sha256":digest(javac),
        "python_closure_sha256":before["python"]["sha256"],"jdk_closure_sha256":before["jdk"]["sha256"],
        "python_files":before["python"]["file_count"],"jdk_files":before["jdk"]["file_count"],
        "runtime_inventory_equal":True,"python_binary_lf_verified":True,"jvm_println_lf_verified":True,
        "jvm_actual_stdout_hex":(jwork/"stdout.bin").read_bytes().hex(),"original_jar":jar,
        "evidence_class":"CI_WINDOWS_RUNTIME_PROBE_NOT_USER_HOST_NOT_NATIVE_F",
        "native_date_calls":0,"admitted_engines":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    write(evidence/"result.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":main()
