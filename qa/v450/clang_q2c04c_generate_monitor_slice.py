#!/usr/bin/env python3
from __future__ import annotations
import argparse, ast, hashlib, json, os, pathlib, re, sys, zipfile

IMAGE="20261207.389.1"
EXPECTED={
 "qa/v434/fixtures_v433.zip":"12433fd94f12e7bdbcb766ce294b8d74898a0605313ebcb237e66806bb2d2518",
 "qa/v446/adapter_v446.zip":"7a5202b30f7c653f092e1cc1d70659b26138e6a0964f52878776943fa16f48c8"
}
MEMBER_HASHES={
 "win32_backend_v433.py":"6f564b5c790c73e1af31002ace739be49fc1d17a5f5bf11a519753ec128766a0",
 "compile_supervisor_v431.py":"aa53081547d7b3b13a4d36b77e89533892cb73e3d5e54a1c6e4306c850a1e5d8",
 "debug_adapter_v446.py":"cc87044e06daeec41a46f21ac327e9b5ecbf0693c6381bdc6d9592eae8731ebb"
}
def need(ok,msg):
 if not ok: raise SystemExit("FAIL: "+msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo-root",required=True);ap.add_argument("--out-dir",required=True);a=ap.parse_args()
 root=pathlib.Path(a.repo_root).resolve();out=pathlib.Path(a.out_dir).resolve();out.mkdir(parents=True,exist_ok=True)
 need(os.environ.get("ImageVersion","")==IMAGE,"unexpected Windows image")
 extracted={}
 for rel,expected in EXPECTED.items():
  raw=(root/rel).read_bytes();need(sha(raw)==expected,"helper archive SHA mismatch: "+rel)
  with zipfile.ZipFile(root/rel,"r") as z:
   need(z.testzip() is None,"helper archive CRC failure: "+rel)
   for info in z.infolist():
    name=info.filename.replace("\\","/")
    data=z.read(info)
    if name in MEMBER_HASHES:
     need(sha(data)==MEMBER_HASHES[name],"helper member SHA mismatch: "+name)
     extracted[name]=data
 need(set(MEMBER_HASHES).issubset(extracted),"required monitor helper member missing")
 backend=extracted["win32_backend_v433.py"].decode("utf-8")
 supervisor=extracted["compile_supervisor_v431.py"].decode("utf-8")
 debug=extracted["debug_adapter_v446.py"].decode("utf-8")

 # Build a minimal Clang supervisor data contract, excluding the MSVC OutputBudget/supervise policy.
 st=ast.parse(supervisor)
 classes={n.name:ast.get_source_segment(supervisor,n) for n in st.body if isinstance(n,ast.ClassDef)}
 need("Snapshot" in classes and "Created" in classes,"V431 supervisor data classes missing")
 created=classes["Created"].replace("handles_restricted: bool","handles_restricted: bool\n    active_process_limit_verified: bool")
 need(created!=classes["Created"],"Created contract extension marker drift")
 sup='"""Clang-only Win32 backend result data contracts; no MSVC policy imports."""\nfrom dataclasses import dataclass\n\n@dataclass(frozen=True)\n'+classes["Snapshot"]+"\n\n@dataclass(frozen=True)\n"+created+"\n"
 backend_old="from compile_supervisor_v431 import Created, Snapshot"
 need(backend.count(backend_old)==1,"backend supervisor import marker drift")
 backend=backend.replace(backend_old,"from clang_q2c04c_supervisor import Created, Snapshot")
 backend=backend.replace("Windows x64 backend draft for the V431 supervisor. No compiler CLI.","Clang-only Windows x64 process/Job/pipe backend with OS-enforced active-process ceiling. No compiler CLI.")
 backend=backend.replace("KILL_ON_CLOSE=0x2000","KILL_ON_CLOSE=0x2000\nACTIVE_PROCESS_LIMIT=0x0008")
 backend=backend.replace("def __init__(self,argv,cwd,env):\n        if not isinstance(argv,(tuple,list))", "def __init__(self,argv,cwd,env,active_process_limit):\n        if type(active_process_limit) is not int or active_process_limit not in (1,2):raise ValueError('active process limit must be 1 or 2')\n        self.active_process_limit=active_process_limit\n        if not isinstance(argv,(tuple,list))")
 backend=backend.replace("    def _limits(self):\n        a=EXT_LIMIT();self.api.check(self.api.QueryInformationJobObject(self.handles['job'],9,C.byref(a),C.sizeof(a),None),'Query limits');return a.basic.flags", "    def _limits(self):\n        a=EXT_LIMIT();self.api.check(self.api.QueryInformationJobObject(self.handles['job'],9,C.byref(a),C.sizeof(a),None),'Query limits');return a.basic.flags\n    def _active_limit(self):\n        a=EXT_LIMIT();self.api.check(self.api.QueryInformationJobObject(self.handles['job'],9,C.byref(a),C.sizeof(a),None),'Query active process limit');return a.basic.active_limit")
 backend=backend.replace("limits=EXT_LIMIT();limits.basic.flags=KILL_ON_CLOSE","limits=EXT_LIMIT();limits.basic.flags=KILL_ON_CLOSE|ACTIVE_PROCESS_LIMIT;limits.basic.active_limit=self.active_process_limit")
 backend=backend.replace("if empty.total or empty.active or flags!=KILL_ON_CLOSE or self._inherit('job'):raise RuntimeError('fresh job proof failed')", "if empty.total or empty.active or flags!=(KILL_ON_CLOSE|ACTIVE_PROCESS_LIMIT) or self._active_limit()!=self.active_process_limit or self._inherit('job'):raise RuntimeError('fresh job active-process limit proof failed')")
 backend=backend.replace("if not member.value or acc.active!=1 or acc.total!=1 or flags!=KILL_ON_CLOSE or a.WaitForSingleObject(self.handles['process'],0)!=WAIT_TIMEOUT:raise RuntimeError('post-create proof failed')", "if not member.value or acc.active!=1 or acc.total!=1 or flags!=(KILL_ON_CLOSE|ACTIVE_PROCESS_LIMIT) or self._active_limit()!=self.active_process_limit or a.WaitForSingleObject(self.handles['process'],0)!=WAIT_TIMEOUT:raise RuntimeError('post-create active-process limit proof failed')")
 backend=backend.replace("self.proof=Created(True,True,True,True,True,restricted)","self.proof=Created(True,True,True,True,True,restricted,True)")
 need("compile_policy_v430" not in backend and "compile_supervisor_v431" not in backend,"backend retains MSVC policy dependency")
 need("ACTIVE_PROCESS_LIMIT=0x0008" in backend and "active_limit=self.active_process_limit" in backend and "def _active_limit(self)" in backend,"OS active-process limit enforcement missing")

 debug=debug.replace("import ctypes as C\nimport hashlib,json,os,pathlib,sys,time\nsys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))\nimport win32_backend_v433 as w\nfrom fixture_v433 import environment\nD=w.D;H=w.H;B=w.B;P=w.P\nPYTHON=r'C:\\hostedtoolcache\\windows\\Python\\3.12.10\\x64\\python.exe'\nPYHASH='4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a'",
 "import ctypes as C\nimport hashlib\nimport pathlib\nimport time\nimport clang_q2c04c_backend as w\nD=w.D;H=w.H;B=w.B;P=w.P")
 need("import clang_q2c04c_backend as w" in debug,"debug adapter backend import rewrite failed")
 need("from fixture_v433 import environment" not in debug and "PYTHON=" not in debug and "PYHASH=" not in debug,"debug adapter retains fixture/Python pin")
 old_canonical="""def canonical(raw):
    need(raw.startswith('\\\\\\\\?\\\\'),'final path prefix')
    s=raw[4:];p=pathlib.PureWindowsPath(s)
    need(p.is_absolute() and p.drive.casefold()=='c:' and '..' not in p.parts and ':' not in s[2:] and str(p)==s,'final path form')
    return s"""
 new_canonical="""def canonical(raw):
    need(raw.startswith('\\\\\\\\?\\\\'),'final path prefix')
    s=raw[4:];p=pathlib.PureWindowsPath(s)
    need(p.is_absolute() and p.drive.casefold() in ('c:','d:') and '..' not in p.parts and ':' not in s[2:] and str(p).casefold()==s.casefold(),'final path form')
    return str(p)"""
 need(debug.count(old_canonical)==1,"debug adapter canonical path function marker drift")
 debug=debug.replace(old_canonical,new_canonical)
 old_path="""        root=pathlib.PureWindowsPath(PYTHON).parent;pp=pathlib.PureWindowsPath(p)
        need(pp.parent==root or pp.parent==pathlib.PureWindowsPath(r'C:\\Windows\\System32'),'fixture path outside runtime/system32')
        need(pp.suffix.casefold() in ('.dll','.exe','.pyd'),'fixture image type')"""
 new_path="""        pp=pathlib.PureWindowsPath(p)
        need(pp.suffix.casefold() in ('.dll','.exe','.pyd'),'candidate image type')"""
 need(debug.count(old_path)==1,"debug adapter legacy path allowlist marker drift")
 debug=debug.replace(old_path,new_path)
 run_marker="\ndef run(case,cwd):"
 need(debug.count(run_marker)==1,"debug adapter fixture runner marker drift")
 debug=debug.split(run_marker)[0].rstrip()+"\n"
 need("compile_policy_v430" not in debug and "fixture_v433" not in debug and "trace_handles_v436" not in debug,"debug adapter retains legacy dependencies")
 generated={
  "clang_q2c04c_supervisor.py":sup,
  "clang_q2c04c_backend.py":backend,
  "clang_q2c04c_debug_adapter.py":debug
 }
 report={"status":"Q2C04C_MONITOR_COMPONENT_GENERATION_PASS_STATIC_ONLY","image":IMAGE,
  "sources":{name:{"sha256":sha(data),"bytes":len(data)} for name,data in extracted.items()},
  "generated":{},"scope":{"source_imported":False,"source_executed":False,"backend_instantiated":False,"worker_launched":False,"compiler_executed":False,"link_executed":False,"native_executed":False},
  "design":{"backend_rebound_to_clang_supervisor":True,"supervisor_contains_only_Created_Snapshot_contracts":True,"debug_adapter_fixture_runner_removed":True,"debug_adapter_path_admission_delegated_to_explicit_ClangModuleGate":True,"legacy_compile_policy_transitive_dependency_removed":True,"os_enforced_active_process_limit":True,"inner_limit":1,"outer_limit":2}}
 for name,source in generated.items():
  ast.parse(source,filename=name)
  target=out/"generated"/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(source,encoding="utf-8")
  report["generated"][name]={"bytes":len(source.encode()),"lines":len(source.splitlines()),"sha256":sha(source.encode())}
 (out/"clang_q2c04c_monitor_component_generation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":report["status"],"generated":report["generated"]},indent=2))
 return 0
if __name__=="__main__": raise SystemExit(main())
