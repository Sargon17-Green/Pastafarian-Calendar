"""TSV9 named-output annual protocol. Legacy TSV7 remains readable only by its
legacy decoder; this plan pins the exact native Welsh catalog and byte protocol.
All native entrypoints remain hard-disabled. This module never launches a process.
"""
import os
import annual_step as legacy
from annual_step import (SCHEMA,MODEL_SHA,YEAR,YEAR_FIRST,YEAR_LAST,C,CrashStore,
    canonical,sha,require,strict_json,source_lock,load_archive,process_gate_v282,freeze_invalid,
    commit_checked)
from evidence_gate import one_line
from original_bounded_chunk_gate_v050 import kotlin_original_row,json_line
from recovery_store import validate_plan
from native_plan import require_native_admission

PROTOCOL="NATIVE_UTF8_TSV9_V296"
def make_plan(lock,cats,python_hash):
    plan=legacy.make_plan(lock,cats,python_hash)
    plan["engines"][1]["name_map_sha256"]=sha(canonical({"protocol":PROTOCOL,"catalog":cats}))
    validate_plan(plan)
    return plan

def command_for(t,engine,python,java,adapter,sources,jar,pywork,ktwork,
                transport_jar=None,renderer_jar=None):
    if engine=="REF-41":
        return legacy.command_for(t,engine,python,java,adapter,sources,jar,pywork,ktwork)
    require(engine=="PROD-KT-CY","unknown engine")
    require(type(t) is int and YEAR_FIRST<=t<=YEAR_LAST,"target outside exact year")
    values=(java,jar,transport_jar,renderer_jar)
    require(all(isinstance(x,str) and os.path.isabs(x) for x in values),
            "absolute Java and pinned JAR paths required")
    argv=[java,"-Xmx512m","-XX:MaxDirectMemorySize=128m",
      "-XX:MaxMetaspaceSize=192m","-XX:ReservedCodeCacheSize=64m",
      "-XX:ActiveProcessorCount=2","-cp",os.pathsep.join(
      (transport_jar,renderer_jar,jar)),"pastafari.NamedDateTransport"]
    return {"argv":argv,"stdin":f"{C}\t{t}\n".encode("ascii"),
      "raw_protocol":PROTOCOL,"raw_framing":"UTF8_LF_EXPLICIT",
      "dispatch_enabled":False}

def _catalog_by_index(cats,group,count):
    rows=cats[group]
    require(type(rows) is list and len(rows)==count,"catalog cardinality mismatch")
    require([x.get("index") for x in rows]==list(range(1,count+1)),
            "catalog indices not contiguous")
    names=[x.get("kotlin_catalog") for x in rows]
    require(all(type(x) is str and x and not any(c in x for c in "\t\r\n\0")
                for x in names) and len(set(names))==count,
            "invalid or duplicate original Kotlin names")
    return {i+1:name for i,name in enumerate(names)}

def decode(engine,t,raw,norm,transport,cats):
    if engine=="REF-41":
        return legacy.decode(engine,t,raw,norm,transport,cats)
    require(engine=="PROD-KT-CY" and norm is None and transport is None,
            "unexpected Kotlin payload")
    framed,kind=one_line(raw)
    require(kind=="LF" and framed==raw,"Kotlin TSV9 must preserve explicit LF bytes")
    fields=raw[:-1].split(b"\t")
    require(len(fields)==9,"Kotlin native output must contain exactly nine fields")
    numeric=b"\t".join(fields[:7])+b"\n"
    row=kotlin_original_row(numeric,C,str(t),YEAR)
    cutlets=_catalog_by_index(cats,"cutlets",17)
    months=_catalog_by_index(cats,"months",47)
    try:
        cutlet_name=fields[7].decode("utf-8",errors="strict")
        month_name=fields[8].decode("utf-8",errors="strict")
    except UnicodeError as exc:
        raise ValueError("Kotlin names are not strict UTF-8") from exc
    require(cutlet_name==cutlets[row["cutlet_index"]],"native cutlet name/index mismatch")
    require(month_name==months[row["month_index"]],"native month name/index mismatch")
    row["cutlet_name_raw"]=cutlet_name
    row["month_name_raw"]=month_name
    row["source_raw_sha256"]=sha(raw)
    return json_line(row)

def run_next(*args,**kwargs):
    require_native_admission()
    raise PermissionError("Issue 29 hold: named annual dispatch remains disabled")
