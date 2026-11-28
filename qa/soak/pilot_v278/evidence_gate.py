"""Pilot source and process receipt gate, no process launch or admission.
Historical JAR reuse only: no claim of reproducible compilation on Windows.
QA receipts cannot be promoted into native or official year credit.
"""
import hashlib,io,json,zipfile,re
from pathlib import Path
from original_bounded_chunk_gate_v050 import verify_bounded_original_chunk,C,YEAR,YEAR_FIRST,YEAR_LAST,BOUNDARY_SHA
from native_plan import commands,require_native_admission
ARCHIVE_SHA="af834ec3584e25b0931192bfb8887cd92dd95b1ecd3576d1dc3651455132c9a0"
ORIGINAL_SHA="f87b2e925b4a400cff2e2469be5b873b66c89ca35498e8fcda1090ab55d5d390"
PY_SHA="75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378"
PY_BLOB="d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53"
PY_COMMIT="0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4"
KT_COMMIT="0c703446d8a3b7435698bd16402ac5fa30e461c9"
KT_CLOSURE="d25d71bfeda5ef592162f10b564c9eb49f64176e4dc438ab2424c46a95c44ba7"
JAR_SHA="70f2567a67712511f7e86c8ed3147c26c373f33150f7d707f390c207c9c522d6"
ADAPTER_SHA="11ada4321cf36efe446695be4dc38456cdd1d41a31341ea2b8df621777611404"
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def require(x,msg):
    if not x:raise ValueError(msg)
def strict_json(b):
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out,"duplicate JSON key");out[k]=v
        return out
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
def load_archive(path):
    b=Path(path).read_bytes();require(sha(b)==ARCHIVE_SHA,"v272 archive changed")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),"bad outer archive")
        inv=strict_json(z.read("source-inventory.json"));cats=strict_json(z.read("catalog-crosswalk.json"))
        old=z.read("real-original-v053.zip")
    require(sha(old)==ORIGINAL_SHA,"v053 archive changed")
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),"bad original archive")
        orig={n:z.read(n) for n in z.namelist()}
    require(sha(orig["original-kotlin-v053.jar"])==JAR_SHA,"historical JAR changed")
    require(len(inv)==64 and sha(canonical([{"path":x["path"],"sha256":x["sha256"]} for x in inv]))==KT_CLOSURE,"closure inventory changed")
    return inv,cats,orig
def checked_file(path,expected,expected_blob=None):
    path=Path(path);require(path.is_file() and not path.is_symlink(),"missing/unsafe source "+str(path))
    b=path.read_bytes();require(sha(b)==expected and (expected_blob is None or blob(b)==expected_blob),"source hash changed "+str(path))
    return b
def source_lock(archive,pyroot,ktroot,adapter,jar):
    inv,cats,orig=load_archive(archive)
    py=Path(pyroot)/"Python-Turkce"/PY_COMMIT/"tests/normative_reference.py"
    checked_file(py,PY_SHA,PY_BLOB)
    ktroot=Path(ktroot)
    actual={x.relative_to(ktroot).as_posix() for x in (ktroot/"src/main/kotlin/pastafari").glob("*.kt")}
    actual.add("soak/Post55ProductionDateBridge.kt")
    require(actual=={x["path"] for x in inv},"Kotlin compilation closure differs")
    for x in inv:
        b=checked_file(ktroot/x["path"],x["sha256"],x["blob"]);require(len(b)==x["bytes"],"source size differs")
    checked_file(adapter,ADAPTER_SHA);checked_file(jar,JAR_SHA)
    return {"python_commit":PY_COMMIT,"python_source_sha256":PY_SHA,"kotlin_commit":KT_COMMIT,
      "kotlin_closure_sha256":KT_CLOSURE,"kotlin_inputs":64,"adapter_sha256":ADAPTER_SHA,
      "jar_sha256":JAR_SHA,"jar_provenance":"EXACT_ARCHIVED_V053_BINARY_NOT_FRESH_WINDOWS_BUILD",
      "catalog_sha256":sha(canonical(cats)),"native_admission":False}
def one_line(raw):
    require(type(raw) is bytes and 0<len(raw)<=16384 and b"\0" not in raw,"invalid bounded stream")
    if raw.endswith(b"\r\n"): framed=raw[:-2]+b"\n";kind="CRLF"
    elif raw.endswith(b"\n"):framed=raw;kind="LF"
    else:raise ValueError("missing line terminator")
    require(framed.count(b"\n")==1 and b"\r" not in framed,"invalid line framing")
    return framed,kind
def semantic_pair(t,raw,norm,kt,cats):
    require(type(t) is int and YEAR_FIRST<=t<=YEAR_LAST,"wrong target")
    # Python adapter writes bytes with LF. Only Kotlin's actual OS newline may be CRLF.
    require(one_line(raw)[1]==one_line(norm)[1]=="LF","Python binary framing changed")
    framed,kind=one_line(kt)
    maps=[{x["python_catalog"]:x["index"] for x in cats[k]} for k in ("cutlets","months")]
    v=verify_bounded_original_chunk(python_original_raw=raw,python_original_normalized=norm,
        kotlin_original_stdout=framed,calculation_day=C,year=YEAR,first_target_day=str(t),
        last_target_day=str(t),boundary_evidence_sha256=BOUNDARY_SHA,
        frozen_python_cutlets=maps[0],frozen_python_months=maps[1])
    v.pop("kotlin_index_only_normalized_jsonl")
    return {"comparison":v,"kotlin_os_stdout_sha256":sha(kt),"kotlin_comparator_lf_sha256":sha(framed),
        "kotlin_framing":kind,"kotlin_native_names":False,"whole_year_credit":0}
def process_gate(report,argv,stdin,stdout,stderr,runtime_sha):
    require(report.get("schema")=="SOAK_V277_WINDOWS_PROCESS/1","wrong process receipt")
    require(report.get("argv")==argv and report.get("stdin_sha256")==sha(stdin),"command/input mismatch")
    require(report.get("exe_sha256_before")==report.get("exe_sha256_after")==runtime_sha,"runtime hash mismatch")
    require(report.get("status")=="EXITED" and type(report.get("exit_code")) is int and report["exit_code"]==0,"process not successful")
    require(report.get("job_assigned_before_resume") is True and report.get("resumed") is True and report.get("cleanup_exit_confirmed") is True,"process lifecycle incomplete")
    require(all(type(report.get(k)) is int and report[k]>0 for k in ("pid","creation_filetime")),"missing identity")
    j=report.get("job_readback",{})
    require(j.get("flags",0)&0x2308==0x2308 and j.get("active_limit")==1 and j.get("cpu_rate")==report.get("cpu_rate")==500,"job limit mismatch")
    require(j.get("job_commit_cap")==j.get("process_commit_cap")==report.get("memory_bytes")==1024**3,"commit cap mismatch")
    require(0<report.get("wall_limit_seconds",0)<=600 and 0<=report.get("elapsed_seconds",-1)<=report["wall_limit_seconds"]+5,"watchdog receipt mismatch")
    require(report.get("output_poll_limit_bytes")==1024**2 and len(stdout)+len(stderr)<=1024**2,"output limit mismatch")
    for n,b in (("stdout",stdout),("stderr",stderr)):
        require(report.get(n+"_bytes")==len(b) and report.get(n+"_sha256")==sha(b),"process stream mismatch "+n)
    require(not stderr,"nonempty stderr: quarantine")
def transport_gate(t,raw,norm,receipt):
    expected={"status":"NATIVE_TRANSPORT_OUTPUT_COMPLETE_NOT_COMPARED","engine":"REF-41",
      "source_commit":PY_COMMIT,"source_sha256":PY_SHA,"calculation_day":C,
      "first_target_day":str(t),"last_target_day":str(t),"rows":1,
      "raw_stream_sha256":sha(raw),"normalized_stream_sha256":sha(norm),
      "boundary_evidence_sha256":BOUNDARY_SHA,"verified_comparisons_completed":0}
    require(receipt==expected and all(type(receipt[k]) is type(v) for k,v in expected.items()),"Python transport receipt mismatch")
def verify_fixture_pair(t,raw,norm,kt,transport,pyreport,ktreport,pylog,pystderr,ktstderr,plan,runtime_hashes,cats):
    # Deliberately fixture-only: no function can mark a native attempt as admitted.
    transport_gate(t,raw,norm,transport)
    process_gate(pyreport,plan["REF-41"]["argv"],b"",pylog,pystderr,runtime_hashes["REF-41"])
    process_gate(ktreport,plan["PROD-KT-CY"]["argv"],plan["PROD-KT-CY"]["stdin"],kt,ktstderr,runtime_hashes["PROD-KT-CY"])
    v=semantic_pair(t,raw,norm,kt,cats)
    return {"schema":"SOAK_V278_FIXTURE_PAIR_RECEIPT/1","evidence_class":"QA_FIXTURE_NOT_NEW_NATIVE",
      "target_day":t,"py_raw_sha":sha(raw),"py_norm_sha":sha(norm),"py_transport_sha":sha(canonical(transport)),
      "py_process_sha":sha(canonical(pyreport)),"kt_process_sha":sha(canonical(ktreport)),
      "result":v,"native_date_calls":0,"admitted_engines":0,"whole_year_credit":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
