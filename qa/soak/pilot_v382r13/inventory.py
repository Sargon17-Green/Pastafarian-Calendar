"""Exact V287 inventory function, not its main; full candidate comparison, no candidate execution."""
import argparse, hashlib, json, os, stat, sys, time, zipfile
from pathlib import Path
HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parent.parent/"pilot_v287"))
from runtime_probe import inventory,canonical
PIN="edba15f9e6dc6d8cfe15b8940c7c1d1adfbd0f5cc2eceba4aae1e8cec6d54b30"
REFERENCE="13e998350afa0312e81238c8ab9dd40124bfa6364393fe60c606a6e4f6149101"
def check(b,m):
    if not b: raise ValueError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def structure(root):
    rows=[]; started=time.monotonic()
    def fail(e):raise e
    for base,dirs,files in os.walk(root,followlinks=False,onerror=fail):
        for name in sorted(dirs+files):
            p=Path(base)/name; s=p.lstat(); rel=p.relative_to(root).as_posix()
            check(time.monotonic()-started<100 and len(rows)<50000,"enumeration cap")
            check(not getattr(s,"st_file_attributes",0)&0x400,"unexpected reparse: "+rel)
            check(stat.S_ISDIR(s.st_mode) or (stat.S_ISREG(s.st_mode) and s.st_nlink==1),"unexpected file or hardlink: "+rel)
            rows.append({"path":rel,"directory":stat.S_ISDIR(s.st_mode),"device":s.st_dev,"inode":s.st_ino,"links":s.st_nlink})
    check(len({r["path"].casefold() for r in rows})==len(rows),"case collision")
    return sorted(rows,key=lambda r:r["path"])
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--evidence",type=Path,required=True)
    a=p.parse_args()
    check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true" and sys.version_info[:3]==(3,12,10),"audit environment")
    root=a.root.resolve(strict=True)
    check(root==a.root and not root.is_symlink() and not root.is_junction() and not root.lstat().st_file_attributes&0x400,"root identity")
    check(not Path(sys.executable).resolve().is_relative_to(root),"audit interpreter must be separate")
    raw=a.reference.read_bytes();check(digest(raw)==PIN,"reference archive pin")
    with zipfile.ZipFile(a.reference) as z:
        check(z.testzip() is None,"reference CRC")
        before=json.loads(z.read("runtime-inventory-before.json"))["python"]
        after=json.loads(z.read("runtime-inventory-after.json"))["python"]
    check(before==after and before["file_count"]==6138 and before["sha256"]==REFERENCE and digest(canonical(before["files"]))==REFERENCE,"reference closure")
    struct1=structure(root); first=inventory(root,python_alias=True)
    second=inventory(root,python_alias=True);struct2=structure(root)
    check(first==second and struct1==struct2,"unstable installed tree")
    check(digest(canonical(first["files"]))==first["sha256"],"canonical closure")
    paths={x["path"]:x for x in first["files"]}
    check(set(paths)=={x["path"] for x in struct1 if not x["directory"]},"inventory omitted path")
    check(sum(x["bytes"] for x in paths.values())==first["bytes"],"byte sum")
    for required in ("python.exe","pythonw.exe","python312.dll","python3.dll","Lib/os.py","Lib/ensurepip/__init__.py","Lib/site-packages/pip/__init__.py","Lib/test/__init__.py","include/Python.h","libs/python312.lib"):
        check(required in paths,"selected component absent "+required)
    ref={x["path"]:x for x in before["files"]}
    equal=[];changed=[]
    for k in sorted(set(paths)&set(ref)):
        if paths[k]==ref[k]:equal.append(k)
        else:changed.append({"path":k,"reference":ref[k],"candidate":paths[k]})
    diff={"equal":equal,"changed":changed,"reference_only":[ref[k] for k in sorted(set(ref)-set(paths))],"candidate_only":[paths[k] for k in sorted(set(paths)-set(ref))]}
    for name,obj in [("inventory-before.json",first),("inventory-after.json",second),("structure.json",struct1),("v287-delta.json",diff)]:
        (a.evidence/name).write_bytes(canonical(obj)+b"\n")
    result={"schema":"V382R13_PYTHON_FULL_INSTALLATION_INVENTORY/1","status":"CANDIDATE_FULL_INVENTORY_CAPTURED_NOT_ADMITTED","candidate_root":str(root),"audit_python":sys.executable,"files":first["file_count"],"bytes":first["bytes"],"closure":first["sha256"],"python_executable_sha256":paths["python.exe"]["sha256"],"directory_count":sum(x["directory"] for x in struct1),"v287_reference_closure":REFERENCE,"v287_exact_equal":first==before,"equal_paths":len(equal),"changed_paths":len(changed),"reference_only":len(diff["reference_only"]),"candidate_only":len(diff["candidate_only"]),"all_site_packages_included":True,"native_date_calls":0,"whole_year_credit":0,"qualification":False,"python_production_closure":"CANDIDATE_ONLY_NOT_ADMITTED","STOP_NEW_NATIVE_SOAK_DISPATCH":True,"github_sha":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID")}
    (a.evidence/"inventory-summary.json").write_bytes(canonical(result)+b"\n")
    print(json.dumps(result),flush=True)
if __name__=="__main__":main()
