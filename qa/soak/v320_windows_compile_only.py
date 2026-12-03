"""v320: Windows compile-only closure test. Never import or execute the calendar."""
import hashlib, io, json, os, subprocess, sys, time, zipfile
from pathlib import Path

E=Path("evidence").resolve()
E.mkdir(exist_ok=True)
T=Path(os.environ["RUNNER_TEMP"])/"v320-build"
T.mkdir()
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def git(*args): return subprocess.check_output(["git",*args],timeout=30)
def inventory(root):
    return [{"path":p.relative_to(root).as_posix(),"bytes":p.stat().st_size,"sha256":file_sha(p)} for p in sorted(root.rglob("*")) if p.is_file()]
def jar_members(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        return {n:sha(z.read(n)) for n in z.namelist() if n.endswith(".class")}
def run(label,cmd,timeout,env=None,cwd=None):
    start=time.monotonic()
    try:
        p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,env=env,cwd=cwd)
    except subprocess.TimeoutExpired as e:
        (E/(label+".stdout")).write_bytes(e.stdout or b"")
        (E/(label+".stderr")).write_bytes(e.stderr or b"")
        raise
    (E/(label+".stdout")).write_bytes(p.stdout)
    (E/(label+".stderr")).write_bytes(p.stderr)
    (E/(label+".status.json")).write_text(json.dumps({"exit":p.returncode,"elapsed":time.monotonic()-start})+"\n")
    assert p.returncode==0, label
    return p.stdout+p.stderr

assert sys.platform=="win32"
kt="0c703446d8a3b7435698bd16402ac5fa30e461c9"
py="0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4"
assert git("-C","kt-original","rev-parse","HEAD").decode().strip()==kt
assert git("-C","py-original","rev-parse","HEAD").decode().strip()==py
outer=Path("qa/soak/archive/pilot-v053-v273/v272.zip").read_bytes()
assert sha(outer)=="af834ec3584e25b0931192bfb8887cd92dd95b1ecd3576d1dc3651455132c9a0"
with zipfile.ZipFile(io.BytesIO(outer)) as z:
    assert z.testzip() is None
    inv=json.loads(z.read("source-inventory.json"))
    old=z.read("real-original-v053.zip")
assert sha(old)=="f87b2e925b4a400cff2e2469be5b873b66c89ca35498e8fcda1090ab55d5d390"
with zipfile.ZipFile(io.BytesIO(old)) as z:
    assert z.testzip() is None
    original=z.read("original-kotlin-v053.jar")
assert sha(original)=="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6"
assert len(inv)==64 and sum(x["bytes"] for x in inv)==274181
assert sha(json.dumps([{"path":x["path"],"sha256":x["sha256"]} for x in inv],sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())=="d25d71bfeda5ef592162f10b564c9eb49f64176e4dc438ab2424c46a95c44ba7"
src=T/"src"
src.mkdir()
for x in inv:
    p=x["path"]
    assert git("-C","kt-original","rev-parse",kt+":"+p).decode().strip()==x["blob"]
    raw=git("-C","kt-original","cat-file","blob",x["blob"])
    assert len(raw)==x["bytes"] and sha(raw)==x["sha256"]
    dest=src/p
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(raw)
assert len(list(src.rglob("*.kt")))==64
praw=git("-C","py-original","cat-file","blob","d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53")
assert len(praw)==39749 and sha(praw)=="75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378"
compile(praw,"normative_reference.py","exec")  # syntax only, not exec()
(E/"source-inventory.json").write_text(json.dumps(inv,indent=2)+"\n")
jdkzip=Path(os.environ["RUNNER_TEMP"])/"v320-jdk.zip"
ktzip=Path(os.environ["RUNNER_TEMP"])/"v320-kotlin.zip"
assert jdkzip.stat().st_size==204850009 and file_sha(jdkzip)=="5dbb74a4edda94c2aae97a1e30f448db0ad9023a9466fe31a8c68377d9dfbac4"
assert file_sha(ktzip)=="1fc50d805f9809e92de43e91f089cc8618567c1a350faebdabf8a40c5048bee8"
# Exact trusted archives, extraction only in disposable CI directory.
for name,path in [("jdk",jdkzip),("kotlin",ktzip)]:
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n in z.namelist():
            assert not n.startswith(("/","\\")) and ":" not in n and ".." not in n.replace("\\","/").split("/")
        z.extractall(T/name)
java=next((T/"jdk").glob("*/bin/java.exe"))
home=T/"kotlin"/"kotlinc"
assert (home/"lib/kotlin-compiler.jar").is_file()
env={**os.environ,"JAVA_HOME":str(java.parent.parent)}
for name in ("JAVA_TOOL_OPTIONS","_JAVA_OPTIONS","JDK_JAVA_OPTIONS","CLASSPATH","KOTLIN_OPTS","JAVA_OPTS"):
    env.pop(name,None)
jv=run("java-version",[str(java),"-version"],20,env)
assert b"21.0.8" in jv and b"21.0.8+9" in jv
assert file_sha(java)=="8853c818fd84d27656b4ce1cc97371e9542e83540899b000a91b0770be40421b"
base=[str(java),"-Xmx768m","-XX:ActiveProcessorCount=2","-Dkotlin.home="+str(home),"-cp",str(home/"lib/*"),"org.jetbrains.kotlin.cli.jvm.K2JVMCompiler"]
assert b"1.9.0" in run("kotlin-version",base+["-version"],30,env)
jdk_before=inventory(java.parent.parent); kt_before=inventory(home)
(E/"jdk-inventory.json").write_text(json.dumps(jdk_before,indent=2)+"\n")
(E/"compiler-inventory.json").write_text(json.dumps(kt_before,indent=2)+"\n")
# Output is a fresh candidate binary, not a substitution for the historical JAR.
out=E/"fresh-compile-only.jar"
run("compile",base+["-include-runtime","-d",str(out)]+[x["path"] for x in inv],240,env,src)
assert jdk_before==inventory(java.parent.parent) and kt_before==inventory(home)
assert all(file_sha(src/x["path"])==x["sha256"] for x in inv)
a=jar_members(original); b=jar_members(out.read_bytes())
a={n:h for n,h in a.items() if n.startswith("pastafari/")}
b={n:h for n,h in b.items() if n.startswith("pastafari/")}
assert a and b
common=sorted(set(a)&set(b))
result={"schema":"SOAK_V320_WINDOWS_COMPILE_ONLY_CLOSURE/1","source_files":64,"python_syntax_only":True,"jdk_files":len(jdk_before),"compiler_files":len(kt_before),"jdk_and_compiler_unchanged":True,"fresh_jar_sha256":file_sha(out),"historical_jar_sha256":sha(original),"project_classes_historical":len(a),"project_classes_fresh":len(b),"common_classes":len(common),"equal_common_class_bytes":sum(a[n]==b[n] for n in common),"missing":sorted(set(a)-set(b)),"extra":sorted(set(b)-set(a)),"changed_common": [n for n in common if a[n]!=b[n]],"fresh_binary_adopted":False,"native_date_calls":0,"whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
(E/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print("V320_COMPILE_ONLY_PASS",json.dumps(result))
