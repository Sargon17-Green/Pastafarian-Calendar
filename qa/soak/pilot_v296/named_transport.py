"""Named TSV9 protocol and v038 receipt compatibility. No native launch.
A separately hashed transport binding is mandatory for future controller
integration. Historical TSV7 plans and receipts remain untouched.
"""
from pathlib import Path
import io,json,os,re,sys,zipfile,subprocess
from annual_step import make_plan,decode,validate_plan
from evidence_gate import (canonical,sha,require,source_lock,load_archive,C,YEAR,
    YEAR_FIRST,YEAR_LAST,JAR_SHA,KT_CLOSURE,KT_COMMIT,one_line)
from original_bounded_chunk_gate_v050 import kotlin_original_row,json_line
from native_execution_receipt_v038 import make_receipt,verify_receipt
from year_validator import YearCase,parse_line
from native_plan import require_native_admission
SCHEMA="SOAK_V296_NAMED_TRANSPORT/1"
CAT_SHA="85264a1c1644ea682400abcc4a0fca418e54d844b5118b7f14938340f2e36497"
RENDERER_SHA="557206029815c5721277cbb7adde3d2aa94a793f13fcbc8c9a8c91f9fde301b3"
RENDERER_SOURCE_SHA="738ab8f15718f4b498a734a3a2191f04cd3a42557acc47a4c4e59b4cb5617297"
SOURCE_SHA="169400da900a043c8fa17ecee3fd32464b6d28f24dfd51b814851303e7093b0f"
V295_SHA="59fc74b50a79b333b55e5cd1cc5df824174cd67d2d9bbac48fd4dbddc093ab39"
def catalog_maps(cats):
    require(sha(canonical(cats))==CAT_SHA,"frozen catalog changed")
    maps=[]
    for k,n in (("cutlets",17),("months",47)):
        rows=cats[k]
        require([x["index"] for x in rows]==list(range(1,n+1)),"catalog indexing")
        values=[x["kotlin_catalog"] for x in rows]
        require(len(set(values))==n and all(type(v) is str and v and not any(c in v for c in "\r\n\t\0") for v in values),"catalog names")
        maps.append({i+1:v for i,v in enumerate(values)})
    return maps
def named_plan(lock,cats,python_hash):
    catalog_maps(cats)
    plan=make_plan(lock,cats,python_hash)
    kt=plan["engines"][1]
    require(kt["id"]=="PROD-KT-CY" and kt["binary_sha256"]==JAR_SHA,"original engine identity")
    # Change only protocol/name map identity. Original algorithm and JAR remain
    # the original source; the wrapper is not a third engine.
    kt["name_map_sha256"]=sha(canonical({"protocol":"NATIVE_UTF8_TSV9_V296","catalog":cats}))
    validate_plan(plan)
    return plan
def decode_named(t,raw,cats):
    require(type(t) is int and YEAR_FIRST<=t<=YEAR_LAST,"wrong target")
    require(one_line(raw)[1]=="LF","raw named row must be LF")
    fields=raw[:-1].split(b"\t")
    require(len(fields)==9,"named raw must have exactly nine fields")
    numeric=b"\t".join(fields[:7])+b"\n"
    row=kotlin_original_row(numeric,C,str(t),YEAR)
    cn,mn=[v.decode("utf8",errors="strict") for v in fields[7:]]
    cutlets,months=catalog_maps(cats)
    require(cn==cutlets[row["cutlet_index"]] and mn==months[row["month_index"]],"native Welsh name/index mismatch")
    row.update(cutlet_name_raw=cn,month_name_raw=mn,source_raw_sha256=sha(raw))
    return json_line(row)
def binding(plan,source,renderer,original,transport,java):
    # Record actual executable files, not a purported independent engine.
    paths=[Path(x).resolve(strict=True) for x in (source,renderer,original,transport,java)]
    require(all(p.is_file() and not p.is_symlink() for p in paths),"transport file missing")
    hashes=[sha(x.read_bytes()) for x in paths]
    require(hashes[:3]==[SOURCE_SHA,RENDERER_SHA,JAR_SHA],"original/renderer/transport source lock")
    require(plan["engines"][1]["binary_sha256"]==JAR_SHA,"wrong original descriptor")
    return {"schema":SCHEMA,"plan_sha256":sha(canonical(plan)),"transport_source_sha256":hashes[0],
      "renderer_jar_sha256":hashes[1],"original_jar_sha256":hashes[2],"transport_jar_sha256":hashes[3],
      "java_sha256":hashes[4],"original_source_commit":KT_COMMIT,"original_source_closure_sha256":KT_CLOSURE,
      "protocol":"NATIVE_UTF8_TSV9_V296","argv":[str(paths[4]),"-Xmx512m","-XX:MaxDirectMemorySize=128m",
      "-XX:MaxMetaspaceSize=192m","-XX:ReservedCodeCacheSize=64m","-XX:ActiveProcessorCount=2",
      "-cp",os.pathsep.join(map(str,(paths[3],paths[1],paths[2]))),"pastafari.NamedDateTransport"],
      "native_dispatch":False}
def native_launch(*args,**kwargs):
    require_native_admission()
    raise RuntimeError("named owner integration and admission not complete")
def main():
    evidence=Path("evidence")
    lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
    _,cats,old=load_archive(os.environ["V278_ARCHIVE"])
    b=Path("v295.zip").read_bytes()
    require(len(b)==9214 and sha(b)==V295_SHA,"v295 ZIP changed")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        require(z.testzip() is None,"v295 CRC")
        r=json.loads(z.read("result.json"));named=z.read("replay.stdout");renderer=z.read("renderer.jar")
        require(r["schema"]=="SOAK_V295_NATIVE_CATALOG_COMPONENT/1" and r["native_date_calls"]==0 and r["STOP_NEW_NATIVE_SOAK_DISPATCH"] is True,"wrong v295 scope")
        require(sha(renderer)==RENDERER_SHA and sha(named)==r["replay_sha256"],"renderer or replay digest")
    require(Path("renderer.jar").read_bytes()==renderer,"renderer bytes changed")
    require(sha(Path("qa/soak/pilot_v295/NativeCatalogDateRenderer.kt").read_bytes())==RENDERER_SOURCE_SHA,"renderer source changed")
    src=Path(__file__).with_name("NamedDateTransport.java")
    pysha=sha(Path(sys.executable).read_bytes())
    plan=named_plan(lock,cats,pysha);legacy=make_plan(lock,cats,pysha)
    require(sha(canonical(plan))!=sha(canonical(legacy)),"legacy plan collision")
    bd=binding(plan,src,"renderer.jar",os.environ["V278_JAR"],"transport.jar",os.environ["JAVA_EXE"])
    (evidence/"named-plan.json").write_bytes(canonical(plan));(evidence/"transport-binding.json").write_bytes(canonical(bd))
    # Actual bytecode and executable hold test; never call F.
    cp=subprocess.run(bd["argv"],input=b"",capture_output=True,timeout=15)
    (evidence/"hold.stdout").write_bytes(cp.stdout);(evidence/"hold.stderr").write_bytes(cp.stderr)
    require(cp.returncode!=0 and not cp.stdout and b"E_ISSUE29_NATIVE_DISPATCH_DISABLED" in cp.stderr,"Java hold not active")
    try:native_launch()
    except PermissionError:pass
    else:raise RuntimeError("Python hold not active")
    nr=named.splitlines(keepends=True)
    kt=old["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)
    py=old["REF-41/native-normalized.jsonl"].splitlines(keepends=True)
    require(len(nr)==len(kt)==len(py)==2,"historical rows")
    cases=[]
    for i,(raw,orig,baseline) in enumerate(zip(nr,kt,py)):
        t=-15055672+i
        require(b"\t".join(raw[:-1].split(b"\t")[:7])+b"\n"==orig,"numeric prefix changed")
        norm=decode_named(t,raw,cats)
        year=plan["years"][0];case=YearCase(C,YEAR,year["first_target_day"],year["last_target_day"],year["boundary_evidence_sha256"])
        require(parse_line(norm.decode(),1,case,t).normalized==parse_line(baseline.decode(),1,case,t).normalized,"historical numeric mismatch")
        ordinal=t-int(year["first_target_day"])
        args=(plan,bd["plan_sha256"],"PROD-KT-CY",YEAR,str(t),str(t),ordinal,norm,raw)
        receipt=make_receipt(*args);require(verify_receipt(*args,receipt)==receipt,"receipt replay")
        require(receipt["raw_stdout_sha256"]==sha(raw) and receipt["official_soak_authorized"] is False,"named raw link")
        # Exact receipt must reject the 7-field legacy original in place of named output.
        try:verify_receipt(*args[:-1],orig,receipt)
        except ValueError:pass
        else:raise RuntimeError("legacy raw substituted")
        cases.append({"target_day":t,"receipt":receipt,"normalized":json.loads(norm),"evidence_class":"HISTORICAL_CATALOG_REPLAY_NOT_NATIVE_F"})
    (evidence/"named-historical-rows.tsv").write_bytes(named)
    (evidence/"named-receipts.json").write_bytes(canonical(cases))
    first=nr[0];t=-15055672
    negatives=[kt[0],first.replace(b"sgorpion",b"efydd"),first.replace(b"y drws caeedig",b"ffynnon"),
        first.replace(b"sgorpion",b"\xff"),first.replace(b"\n",b"\r\n"),first[:-1],
        first+first,first[:-1]+b"\textra\n",first.replace(b"-15055672",b"-15055673"),first.replace(b"\t10\t",b"\t010\t")]
    for bad in negatives:
        try:decode_named(t,bad,cats)
        except (ValueError,UnicodeError):pass
        else:raise RuntimeError("invalid named row accepted")
    result={"schema":"SOAK_V296_NAMED_TRANSPORT_CONTRACT_TEST/1","historical_rows":2,"negative_rows":len(negatives),
      "legacy_raw_substitution_rejected":2,"java_hold":True,"python_hold":True,"separate_plan_sha256":bd["plan_sha256"],
      "legacy_plan_sha256":sha(canonical(legacy)),"transport_binding_sha256":sha(canonical(bd)),
      "source_sha256":sha(src.read_bytes()),"transport_jar_sha256":bd["transport_jar_sha256"],
      "scope":"COMPILED_DISABLED_TRANSPORT_AND_HISTORICAL_RECEIPT_REPLAY_ONLY",
      "native_date_calls":0,"whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    (evidence/"result.json").write_bytes(canonical(result));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
