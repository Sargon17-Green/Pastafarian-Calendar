#!/usr/bin/env python3
from __future__ import annotations
import argparse, ast, hashlib, json, os, pathlib, re, sys, zipfile

IMAGE="20261207.389.1"
ARCHIVES={
 "qa/v448/compile_v448.zip":{
  "sha256":"8cdcb70d98f0132c8d4e1d952679446d58837851b4adfd445956b1feda60c0ef",
  "git_blob":"44b2e1ad68c265ba65b6fcefe0c87d611d549a68",
  "members":{
   "acl_preflight_v448.ps1":"5755acb2acf4d51c5262d77e9b3bf78d662802c9eb94b53f0a7dcef9a8feba58",
   "adjudicate_v448.py":"167cb64c87089ce30502fbc7340923a89051af3e96b185dcf7a5fc56faee3fd1",
   "build_manifest_v448.py":"b0af9d69ef2a781fe24a04aed3a3e7cdc5f7a63a24b5cc719505ce8ce5e2fa4d",
   "compile_outer_v448.py":"cecc07b08ca6c87ac15c93c2e27951420c8133ab923af8f886e9a402952ef310",
   "compile_worker_v448.py":"ee38d636db2ec261b9fa4df17cf7c31113e5c4f9e628172070f5679e5d93f06f",
   "module_gate_v445.py":"c259177b48be145e52c393860827964ca9d0082fdacf7ff4027fd0f7686253da",
   "namespace_membership_v431.py":"500f91d0fd03f5aa7ed750a2574e57427b4fe16ad5622a730a69b5712fb38410",
   "preflight_v448.py":"2f36501dbece404aca49b8293d7fbce1b96676bee21c1ed9ffe626a575a24fb0",
   "run_v448.ps1":"366dba6527e3099d7dae69eaa355c8f2c06df47420fbb80b6bdd237852e9e4ce",
   "source/diagnostic_job_observe_v417.c":"ceaed43ace2a15685ed8de65074b13f08d7312e12ffb91fc91311aa9c159a1c7",
   "source/diagnostic_launch_v410.c":"8bc2a67b40766be1fba06d3adb046cdb971cf5c420b83e3b60997ad707f9a92d",
   "source/diagnostic_sdk_abi_v417.c":"f9d90ff4c2fb0d44bd9ca86efedd6e0fc558ab492d9ed1504f0b1bfdc0d08448"
  }},
 "qa/v434/fixtures_v433.zip":{
  "sha256":"12433fd94f12e7bdbcb766ce294b8d74898a0605313ebcb237e66806bb2d2518",
  "git_blob":"180814492995a6164b53894644ce7d9eea670575",
  "members":{
   "win32_backend_v433.py":"6f564b5c790c73e1af31002ace739be49fc1d17a5f5bf11a519753ec128766a0",
   "fixture_v433.py":"f45d6c6c07cc4c351dc79d6df2399139cf205b337f1b9d81a7ba26aa94bb53a9",
   "compile_policy_v430.py":"6c4a98fcce3f17f1da696c079b778ca825ed142fd9297a72acd5f8d7ddcfcc60",
   "compile_supervisor_v431.py":"aa53081547d7b3b13a4d36b77e89533892cb73e3d5e54a1c6e4306c850a1e5d8"
  }},
 "qa/v442/fixture_v442.zip":{
  "sha256":"b4414bfbad3fd62d34de621cbc6efb60f2dca56eac6168340368670d8a4d9b8d",
  "git_blob":"fb0d252675136941be6e7b4da312f88b2de7582c",
  "members":{
   "residual_gate_v442.py":"77a2d1e12be3b832cc5d5573ad92f8114e571cebba218bea61067919e74b9b01",
   "residual_fixture_v442.py":"71dc756c379a55c9d6eac80bfca1f642638978e782ff021821c8d91a72188407"
  }},
 "qa/v446/adapter_v446.zip":{
  "sha256":"7a5202b30f7c653f092e1cc1d70659b26138e6a0964f52878776943fa16f48c8",
  "git_blob":"dfb43eb958f443bb449d00fdca2370c98e737a14",
  "members":{
   "debug_adapter_v446.py":"cc87044e06daeec41a46f21ac327e9b5ecbf0693c6381bdc6d9592eae8731ebb"
  }}
}
DIRECT={
 "qa/v428/pe_inventory.py":"8a5173ba25aaf93eef33b0f1758a254c1f0792ba11a989fa96cdd154c7d789f0",
 "qa/v435/deadline_v435.py":"11474bb6e21e03f71e675da7c100e7ab06dfaf9810d5649f882574e2c3b48fb9",
 "qa/v436/diagnose_accounting_v436.py":"310e8177e14b355796bdecffc64545dcb62c7f36883e20bbc9ea0da884d04374",
 "qa/v438/handle_identity_v438.py":"0f869a8c19de5706796490117d1a3b12d69fd028ddc6d4a5da5c729b88d62755",
 "qa/v439/query_type_v439.py":"ef3a6e496575e9ff66688ea2dfd1334d5daa6d267e009d1b749e314473321ede",
 "qa/v441/lifetime_gate_v440.py":"70dacddf8866c3a3be9863312742997ced2b0ea56a65141f4c783ed510668c88",
 "source_pins.json":"5dacfce6d68c80ead5c313e4905463ed0d109a76b2f6856d4ff7f7b9fcfc2c4d"
}
EXTERNAL={"win32api","win32con","win32event","win32process","pywintypes","win32security","win32job","_win32sysloader"}
def need(ok,msg):
 if not ok: raise SystemExit("FAIL: "+msg)
def sha(data): return hashlib.sha256(data).hexdigest()
def git_blob(data): return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
def module_imports(source,name):
 tree=ast.parse(source,filename=name)
 imports=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Import):
   imports.extend(x.name.split(".")[0] for x in n.names)
  elif isinstance(n,ast.ImportFrom) and n.level==0 and n.module:
   imports.append(n.module.split(".")[0])
 return sorted(set(imports))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo-root",required=True);ap.add_argument("--out-dir",required=True);a=ap.parse_args()
 root=pathlib.Path(a.repo_root).resolve();out=pathlib.Path(a.out_dir).resolve();out.mkdir(parents=True,exist_ok=True)
 need(os.environ.get("ImageVersion","")==IMAGE,"unexpected hosted image")
 source_dir=out/"source-dependencies";source_dir.mkdir(parents=True,exist_ok=True)
 files={};archive_records={};failures=[]
 for rel,spec in ARCHIVES.items():
  path=root/rel;raw=path.read_bytes()
  if sha(raw)!=spec["sha256"]: failures.append("archive SHA-256 mismatch: "+rel)
  if git_blob(raw)!=spec["git_blob"]: failures.append("archive Git blob mismatch: "+rel)
  dest=source_dir/pathlib.Path(rel).stem;dest.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(path,"r") as z:
   infos=z.infolist()
   if len(infos)!=len(spec["members"]): failures.append("archive member count mismatch: "+rel)
   if z.testzip() is not None: failures.append("archive CRC failure: "+rel)
   observed={}
   for info in infos:
    name=info.filename.replace("\\","/")
    parts=pathlib.PurePosixPath(name).parts
    if pathlib.PurePosixPath(name).is_absolute() or ".." in parts:
     failures.append("unsafe archive member path: "+rel+":"+name);continue
    data=z.read(info);observed[name]=sha(data)
    expected=spec["members"].get(name)
    if expected is None: failures.append("unexpected archive member: "+rel+":"+name)
    elif sha(data)!=expected: failures.append("member SHA-256 mismatch: "+rel+":"+name)
    target=dest.joinpath(*parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    files[name]=data
   for name in set(spec["members"])-set(observed): failures.append("missing archive member: "+rel+":"+name)
  archive_records[rel]={"bytes":len(raw),"sha256":sha(raw),"git_blob_sha1":git_blob(raw),"member_count":len(observed),"members":observed}
 direct_records={}
 for rel,expected in DIRECT.items():
  path=root/rel;data=path.read_bytes();actual=sha(data)
  if actual!=expected: failures.append("direct helper SHA-256 mismatch: "+rel)
  name=path.name;target=source_dir/"direct"/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  files[name]=data;direct_records[rel]={"bytes":len(data),"sha256":actual,"git_blob_sha1":git_blob(data)}
 ast_records={}
 available={pathlib.PurePosixPath(n).stem for n in files if n.endswith(".py")}
 for name,data in sorted(files.items()):
  if not name.endswith(".py"): continue
  try:
   source=data.decode("utf-8");tree=ast.parse(source,filename=name)
   ast_records[name]={"status":"PASS","bytes":len(data),"lines":len(source.splitlines()),"sha256":sha(data),"imports":module_imports(source,name)}
  except Exception as exc:
   failures.append("AST parse failed: "+name+": "+type(exc).__name__+": "+str(exc))
 unresolved={}
 for name,record in ast_records.items():
  missing=[x for x in record["imports"] if x not in available and x not in sys.stdlib_module_names and x not in EXTERNAL]
  if missing: unresolved[name]=missing
 wrapper=root/"qa/v448/compile_v448.zip"
 with zipfile.ZipFile(wrapper,"r") as z: run_script=z.read("run_v448.ps1").decode("utf-8")
 declared_zips=sorted(re.findall(r"path='(qa/[^']+\.zip)'",run_script))
 declared_direct=sorted(re.findall(r"'(qa/[^']+\.py)'='[0-9a-f]{64}'",run_script))
 report={
  "status":"Q2C04C_HELPER_DEPENDENCY_REVIEW_COMPLETE_GAPS_FOUND" if unresolved or failures else "Q2C04C_HELPER_DEPENDENCY_REVIEW_PASS",
  "image":IMAGE,"python":sys.version,
  "archives":archive_records,"direct_helpers":direct_records,"ast":ast_records,
  "available_module_names":sorted(available),
  "external_import_allowlist":sorted(EXTERNAL),
  "unresolved_internal_imports":unresolved,
  "wrapper_declared_zip_dependencies":declared_zips,
  "wrapper_declared_direct_python_dependencies":declared_direct,
  "notable_gap":{
   "module":"trace_handles_v436",
   "importers":[name for name,missing in unresolved.items() if "trace_handles_v436" in missing],
   "present_in_repo_or_extracted_helper_archives":"trace_handles_v436" in available,
   "source_imported_by_worker_chain":"query_type_v439.py" in ast_records and "trace_handles_v436" in ast_records["query_type_v439.py"]["imports"],
   "classification":"UNRESOLVED_DEPENDENCY_IF_LEGACY_IMPORT_CHAIN_IS_REUSED"
  },
  "failures":failures,
  "scope":{"archives_extracted":True,"source_imported":False,"source_executed":False,"worker_launched":False,"compiler_executed":False,"link_executed":False,"native_executed":False},
  "next":"Resolve the exact missing trace_handles_v436 dependency or remove that unused diagnostic import in a separate Clang-only adapter copy. Then pin the complete helper closure before porting the V448 monitor."
 }
 (out/"clang_q2c04c_helper_dependency_review.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":report["status"],"archives":len(archive_records),"direct_helpers":len(direct_records),"ast_modules":len(ast_records),"unresolved_internal_imports":unresolved,"failures":failures,"output":str(out/"clang_q2c04c_helper_dependency_review.json")},indent=2))
 return 0 if not failures else 1
if __name__=="__main__": raise SystemExit(main())
