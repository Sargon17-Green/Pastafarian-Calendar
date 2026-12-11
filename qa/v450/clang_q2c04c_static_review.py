#!/usr/bin/env python3
from __future__ import annotations
import argparse, ast, hashlib, json, os, re, sys, zipfile
from pathlib import Path
ARCHIVE_GIT_BLOB="44b2e1ad68c265ba65b6fcefe0c87d611d549a68"
IMAGE_VERSION="20261207.389.1"
REQUIRED={"compile_worker_v448.py","compile_outer_v448.py","module_gate_v445.py","preflight_v448.py","acl_preflight_v448.ps1","run_v448.ps1","build_manifest_v448.py"}
PYTHON_FILES={"compile_worker_v448.py","compile_outer_v448.py","module_gate_v445.py","preflight_v448.py","build_manifest_v448.py","adjudicate_v448.py","namespace_membership_v431.py"}
PATTERNS={
 "execution_gate_open":r"execution_gate_open",
 "runtime_module_admission":r"runtime_module_admission",
 "owner_approval":r"owner[_ -]?approval|OWNER_APPROVED",
 "process_creation":r"create_suspended|CreateProcess|Popen\(",
 "legacy_msvc_policy":r"compile_policy_v430|planned_commands|sanitized_environment",
 "legacy_module_gate":r"module_gate_v445|ModuleGate",
 "rsaenh_dependency":r"rsaenh\.dll",
 "legacy_acl_schema":r"ACL_PREFLIGHT_PASS|untrusted_write_aces",
 "coff_validation":r"inspect_coff|COFF",
 "watchdog":r"watchdog|deadline|cutoff",
 "handle_ledger":r"ledger|CloseHandle|close_handle"
}
def need(ok,msg):
 if not ok: raise SystemExit("FAIL: "+msg)
def blob(data):
 return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def sha(data): return hashlib.sha256(data).hexdigest()
def read_json(root,name): return json.loads((root/name).read_text(encoding="utf-8"))
def scan(source):
 lines=source.splitlines();out={}
 for name,pattern in PATTERNS.items():
  rx=re.compile(pattern,re.I);hits=[{"line":i,"text":line.strip()[:500]} for i,line in enumerate(lines,1) if rx.search(line)]
  out[name]={"count":len(hits),"hits":hits}
 return out
def funcs(tree): return sorted({n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))})
def process_calls(tree):
 out=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Call):
   f=n.func;name=f.attr if isinstance(f,ast.Attribute) else (f.id if isinstance(f,ast.Name) else "")
   if name in {"create_suspended","Popen","CreateProcessW","CreateProcessA"}: out.append({"line":n.lineno,"call":name})
 return sorted(out,key=lambda x:x["line"])
def main():
 p=argparse.ArgumentParser();p.add_argument("--repo-root",required=True);p.add_argument("--out-dir",required=True);a=p.parse_args()
 root=Path(a.repo_root).resolve();out=Path(a.out_dir).resolve();out.mkdir(parents=True,exist_ok=True)
 need(os.environ.get("ImageVersion","")==IMAGE_VERSION,"unexpected hosted Windows image")
 need(sys.version_info>=(3,12),"Python 3.12+ required")
 archive_path=root/"qa/v448/compile_v448.zip";raw=archive_path.read_bytes()
 need(len(raw)==36296 and blob(raw)==ARCHIVE_GIT_BLOB,"pinned V448 archive size/Git blob mismatch")
 dest=out/"source";dest.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive_path,"r") as z:
  infos=z.infolist();need(len(infos)==12,"V448 archive member count drift");need(z.testzip() is None,"V448 CRC failure")
  names={i.filename for i in infos};need(REQUIRED.issubset(names),"required V448 member missing")
  need(len({x.casefold() for x in names})==len(names),"case-insensitive archive member collision")
  members={}
  for info in infos:
   name=info.filename.replace("\\","/");parts=Path(name).parts
   need(not Path(name).is_absolute() and ".." not in parts,"unsafe archive member path")
   data=z.read(info);members[name]=data
   target=dest.joinpath(*parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 decoded={n:b.decode("utf-8") for n,b in members.items() if n in PYTHON_FILES}
 ast_data={}
 for name,source in decoded.items():
  tree=ast.parse(source,filename=name)
  ast_data[name]={"parse":"PASS","bytes":len(members[name]),"lines":len(source.splitlines()),"sha256":sha(members[name]),"git_blob_sha1":blob(members[name]),"functions":funcs(tree),"process_creation_calls":process_calls(tree),"markers":scan(source)}
 need("backend.create_suspended" in decoded["compile_worker_v448.py"],"worker process creation call not found")
 need("backend.create_suspended" in decoded["compile_outer_v448.py"],"outer process creation call not found")
 q1=read_json(root,"qa/v450/clang_q2c01_command_contract.json")
 q2=read_json(root,"qa/v450/clang_q2c02_48821646992_adjudication.json")
 q3=read_json(root,"qa/v450/clang_q2c03_48839984602_adjudication.json")
 q3g=read_json(root,"qa/v450/clang_q2c03_graph_review.json")
 q4=read_json(root,"qa/v450/clang_q2c04b_48879284350_adjudication.json")
 gate=read_json(root,"qa/v450/clang_q2c04c_execution_gate.json")
 need(q1["version_binding"]["value"]=="19.44.35230" and any("19.44.35230" in x for x in q1["template"]["argv"]),"Q2C01 version binding drift")
 need("/c" in q1["template"]["argv"] and "/link" not in q1["template"]["argv"] and not any("fuse-ld" in x for x in q1["template"]["argv"]),"Q2C01 compile-only/no-link command contract mismatch")
 need(q2["fixture_tests"]["passed"]==20 and q2["fixture_tests"]["total"]==20,"Q2C02 fixture result drift")
 need(q2["validation"]["msvc_fixed_file_version"]["compatibility_triple"]=="19.44.35230","Q2C02 version metadata drift")
 need(q3["unresolved_delay"]["edges"]==91 and len(q3["forwarders"]["exceptions"])==4,"Q2C03 unresolved evidence drift")
 amb=q3g["graph"]["ambiguous_edges"];amb_total=sum(amb[k] for k in ("normal_hashed_prefix","normal_exact_schema","delay_hashed_prefix","delay_exact_schema"))
 need(amb_total==633,"Q2C03 ambiguous-edge count drift")
 need(q4["status"]=="Q2C04B_ACCEPTED_READ_ONLY_ACL_COVERAGE_PASS_NOT_EXECUTION_AUTHORITY","Q2C04b status drift")
 need(q4["audit"]["paths_checked"]==4470 and q4["audit"]["exact_journal_set_equality"] is True,"Q2C04b path coverage drift")
 need(q4["audit"]["untrusted_writable_aces"]==0 and q4["audit"]["untrusted_owners"]==0,"Q2C04b ACL not clean")
 need(gate["execution_gate_open"] is False and gate["runtime_module_admission"]=="NOT_AUTHORIZED" and gate["runtime_module_pins"]==[],"candidate gate not closed")
 need(gate["compiler_invocation_allowed"] is False and gate["link_allowed"] is False and gate["native_allowed"] is False,"candidate scope widened")
 patcher=(root/"qa/v450/apply_outer_process_list_patch.py").read_bytes();patch=(root/"qa/v450/compile_outer_v448_process_list.patch").read_bytes()
 need(b"OLD_SHA256" in patcher and b"NEW_SHA256" in patcher,"process patcher input/output pins missing")
 need(b"process_image" in patcher or b"process_image" in patch,"process image diagnostic patch missing")
 report={
  "status":"Q2C04C_SOURCE_REVIEW_PASS_ADAPTER_IMPLEMENTATION_PENDING","image_version":IMAGE_VERSION,"python_version":sys.version,
  "archive":{"path":"qa/v448/compile_v448.zip","git_blob_sha1":blob(raw),"bytes":len(raw),"member_count":len(members),"crc_verified":True,"extracted_to_artifact":"source/"},
  "members":{n:{"bytes":len(b),"lines":len(b.decode("utf-8","replace").splitlines()),"sha256":sha(b),"git_blob_sha1":blob(b),"ast":ast_data.get(n)} for n,b in sorted(members.items())},
  "worker_source_review":ast_data["compile_worker_v448.py"],"outer_source_review":ast_data["compile_outer_v448.py"],
  "module_gate_source_review":ast_data["module_gate_v445.py"],"preflight_source_review":ast_data["preflight_v448.py"],"manifest_builder_source_review":ast_data["build_manifest_v448.py"],
  "patcher":{"git_blob_sha1":blob(patcher),"sha256":sha(patcher),"bytes":len(patcher)},
  "patch":{"git_blob_sha1":blob(patch),"sha256":sha(patch),"bytes":len(patch)},
  "q2c01":{"compatibility_version":"19.44.35230","compile_only":True},
  "q2c02":{"fixtures_passed":20,"fixtures_total":20,"headers":q2["validation"]["headers"],"pe_files":q2["validation"]["pe_files"]},
  "q2c03":{"unresolved_delay_edges":91,"forwarder_exceptions":4,"ambiguous_edges":amb_total,"new_observations":q3["measurements"]["new_observations"],"runtime_module_admission":"NOT_AUTHORIZED"},
  "q2c04b":{"status":q4["status"],"paths_checked":4470,"untrusted_writable_aces":0,"untrusted_owners":0},
  "candidate_gate":{"execution_gate_open":False,"runtime_module_admission":"NOT_AUTHORIZED","runtime_module_pins":[]},
  "scope":{"source_imported":False,"source_executed":False,"worker_launched":False,"compiler_executed":False,"link_executed":False,"native_executed":False,"processes_created_by_review":False},
  "next":"Use the line-level source report to implement separate Clang policy/module-gate/preflight/worker/outer files. Enforce the closed candidate gate in outer and worker before any process creation. AST/fixture-only validation."
 }
 (out/"clang_q2c04c_source_review.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":report["status"],"archive_blob":blob(raw),"members":len(members),"worker_sha256":report["members"]["compile_worker_v448.py"]["sha256"],"outer_sha256":report["members"]["compile_outer_v448.py"]["sha256"],"output":str(out/"clang_q2c04c_source_review.json")},indent=2))
 return 0
if __name__=="__main__": raise SystemExit(main())
