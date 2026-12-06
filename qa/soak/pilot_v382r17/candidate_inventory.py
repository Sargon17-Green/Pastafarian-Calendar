"""Full candidate tree inventory and V287 comparison; audit Python stays outside target."""
import argparse,hashlib,json,os,stat,sys,time,zipfile
from pathlib import Path
# Load only exact pinned pure functions, not the native process-control module.
import ast
HERE=Path(__file__).resolve()
def pure_functions(path,pin,names):
 raw=path.read_bytes()
 check_hash=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 if check_hash!=pin:
  raw=raw.replace(b"\r\n",b"\n")
  if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=pin:raise RuntimeError("source blob mismatch "+str(path))
 tree=ast.parse(raw,filename=str(path))
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 if {n.name for n in nodes}!=set(names) or len(nodes)!=len(names):raise RuntimeError("pure function extraction mismatch")
 if any(n.decorator_list for n in nodes):raise RuntimeError("unexpected decorator")
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec"),_pure)
_pure={"hashlib":hashlib,"json":json,"os":os,"sys":sys,"Path":Path}
pure_functions(HERE.parent.parent/"pilot_v282"/"win_non_killing.py","9bf90a5b5bd544e079b05be3f42415a33e8debf2",["digest"])
pure_functions(HERE.parent.parent/"pilot_v287"/"runtime_probe.py","7921a05ed737d9d4cf4122747ea597d7e8c7814b",["sha","canonical","require","inventory"])
inventory=_pure["inventory"];canonical=_pure["canonical"]
PIN="edba15f9e6dc6d8cfe15b8940c7c1d1adfbd0f5cc2eceba4aae1e8cec6d54b30"
REFERENCE="13e998350afa0312e81238c8ab9dd40124bfa6364393fe60c606a6e4f6149101"
def check(b,m):
 if not b:raise ValueError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def structure(root):
 rows=[];start=time.monotonic()
 def fail(e):raise e
 for base,dirs,files in os.walk(root,followlinks=False,onerror=fail):
  for name in sorted(dirs+files):
   p=Path(base)/name;s=p.lstat();rel=p.relative_to(root).as_posix()
   check(time.monotonic()-start<180 and len(rows)<60000,"structure cap")
   check(not getattr(s,"st_file_attributes",0)&0x400,"reparse "+rel)
   check(stat.S_ISDIR(s.st_mode) or (stat.S_ISREG(s.st_mode) and s.st_nlink==1),"nonregular or hardlink "+rel)
   rows.append({"path":rel,"directory":stat.S_ISDIR(s.st_mode),"device":s.st_dev,"inode":s.st_ino,"links":s.st_nlink})
 check(len({r["path"].casefold() for r in rows})==len(rows),"case collision")
 return sorted(rows,key=lambda r:r["path"])
def main():
 p=argparse.ArgumentParser()
 for n in ("root","reference","evidence","container-manifest"):p.add_argument("--"+n,required=True,type=Path)
 a=p.parse_args()
 check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true" and sys.version_info[:3]==(3,12,10),"host audit environment")
 root=a.root.resolve(strict=True);check(root==a.root and not root.is_symlink() and not root.is_junction(),"root identity")
 check(not Path(sys.executable).resolve().is_relative_to(root),"audit interpreter inside target")
 raw=a.reference.read_bytes();check(digest(raw)==PIN,"V287 archive pin")
 with zipfile.ZipFile(a.reference) as z:
  check(z.testzip() is None,"V287 CRC")
  before=json.loads(z.read("runtime-inventory-before.json"))["python"];after=json.loads(z.read("runtime-inventory-after.json"))["python"]
 check(before==after and before["file_count"]==6138 and before["sha256"]==REFERENCE and digest(canonical(before["files"]))==REFERENCE,"V287 closure")
 s1=structure(root);first=inventory(root,python_alias=True);second=inventory(root,python_alias=True);s2=structure(root)
 check(first==second and s1==s2,"candidate changed during audit")
 check(digest(canonical(first["files"]))==first["sha256"],"canonical closure")
 paths={x["path"]:x for x in first["files"]}
 check(set(paths)=={x["path"] for x in s1 if not x["directory"]},"inventory omitted file")
 check(sum(x["bytes"] for x in paths.values())==first["bytes"],"byte sum")
 for required in ("python.exe","pythonw.exe","python312.dll","python3.dll","Lib/os.py","Lib/ensurepip/__init__.py","Lib/site-packages/pip/__init__.py","Lib/test/__init__.py","include/Python.h","libs/python312.lib"):
  check(required in paths,"component absent "+required)
 cm=json.loads(a.container_manifest.read_text(encoding="utf-8-sig"))
 expected=sorted([{k:x[k] for k in ("path","bytes","sha256")} for x in cm["files"]],key=lambda x:x["path"])
 actual=sorted([{k:x[k] for k in ("path","bytes","sha256")} for x in first["files"]],key=lambda x:x["path"])
 check(actual==expected,"docker copy differs from in-container file manifest")
 expected_dirs=sorted(cm["directories"]);actual_dirs=sorted(x["path"] for x in s1 if x["directory"])
 check(actual_dirs==expected_dirs,"docker copy directory structure differs")
 ref={x["path"]:x for x in before["files"]};equal=[];changed=[]
 for k in sorted(set(paths)&set(ref)):
  if paths[k]==ref[k]:equal.append(k)
  else:changed.append({"path":k,"reference":ref[k],"candidate":paths[k]})
 delta={"equal":equal,"changed":changed,"reference_only":[ref[k] for k in sorted(set(ref)-set(paths))],"candidate_only":[paths[k] for k in sorted(set(paths)-set(ref))]}
 for n,o in (("inventory-before.json",first),("inventory-after.json",second),("structure.json",s1),("v287-delta.json",delta)):
  (a.evidence/n).write_bytes(canonical(o)+b"\n")
 result={"schema":"V382R15_PYTHON_CONTAINER_INSTALL_INVENTORY/1","status":"CANDIDATE_FULL_INVENTORY_CAPTURED_NOT_ADMITTED","candidateRoot":str(root),"auditPython":sys.executable,"files":first["file_count"],"bytes":first["bytes"],"directories":sum(x["directory"] for x in s1),"closure":first["sha256"],"pythonExeSha256":paths["python.exe"]["sha256"],"containerCopyExact":True,"v287ReferenceClosure":REFERENCE,"v287ExactEqual":first==before,"equalPaths":len(equal),"changedPaths":len(changed),"referenceOnly":len(delta["reference_only"]),"candidateOnly":len(delta["candidate_only"]),"allSitePackagesIncluded":True,"candidateInterpreterDirectInvocations":0,"installerInternalCandidatePythonInvocationUnknown":True,"nativeDateCalls":0,"wholeYearCredit":0,"qualification":False,"pythonProductionClosure":"CANDIDATE_ONLY_NOT_ADMITTED","STOP_NEW_NATIVE_SOAK_DISPATCH":True,"githubSha":os.environ.get("GITHUB_SHA"),"runId":os.environ.get("GITHUB_RUN_ID")}
 (a.evidence/"candidate-inventory-summary.json").write_bytes(canonical(result)+b"\n")
 print(json.dumps(result),flush=True)
if __name__=="__main__":main()
