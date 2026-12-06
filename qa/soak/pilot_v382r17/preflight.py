"""Exercise actual archive and comparative audit on a synthetic inert tree before Docker."""
import hashlib,json,os,subprocess,sys,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
REF=HERE.parent/"archive"/"v294-admission-evidence"/"v287.zip"
REQUIRED=("python.exe","pythonw.exe","python312.dll","python3.dll","Lib/os.py","Lib/ensurepip/__init__.py","Lib/site-packages/pip/__init__.py","Lib/test/__init__.py","include/Python.h","libs/python312.lib")
def run(args,expected=0):
 r=subprocess.run([sys.executable,"-I","-B","-S",*map(str,args)],capture_output=True,timeout=45)
 print(r.stdout.decode(errors="replace"));print(r.stderr.decode(errors="replace"))
 if (r.returncode==0)!=(expected==0):raise RuntimeError("preflight exit mismatch")
 return r
def main():
 if os.name!="nt" or os.environ.get("GITHUB_ACTIONS")!="true":raise RuntimeError("Windows CI only")
 with tempfile.TemporaryDirectory(prefix="v382r17-preflight-",dir=os.environ["RUNNER_TEMP"]) as t:
  base=Path(t).resolve();root=base/"candidate";root.mkdir();out=base/"evidence";out.mkdir()
  rows=[]
  for name in REQUIRED:
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);b=("INERT QA "+name).encode();p.write_bytes(b)
   rows.append({"path":name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
  dirs=sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_dir())
  cm={"schema":"V382R17_INSTALLED_PYTHON_TREE/1","root":r"C:\Python312","files":rows,"directories":dirs,"fileCount":len(rows),"directoryCount":len(dirs),"bytes":sum(r["bytes"] for r in rows)}
  mf=out/"installed-manifest.json";mf.write_text(json.dumps(cm),encoding="utf-8")
  run([HERE/"archive_candidate.py",root,out])
  run([HERE/"candidate_inventory.py","--root",root,"--reference",REF,"--evidence",out,"--container-manifest",mf])
  a=json.loads((out/"candidate-archive.json").read_bytes());i=json.loads((out/"candidate-inventory-summary.json").read_bytes())
  if a["inventoryClosure"]!=i["closure"] or i["files"]!=len(REQUIRED) or not i["containerCopyExact"]:raise RuntimeError("positive fixture mismatch")
  with zipfile.ZipFile(out/"candidate-tree.zip") as z:
   if z.testzip() is not None:raise RuntimeError("positive fixture archive CRC")
  neg=base/"negative";neg.mkdir();(neg/"installed-manifest.json").write_bytes(mf.read_bytes())
  (root/"python.exe").write_bytes(b"changed")
  r=run([HERE/"archive_candidate.py",root,neg],1)
  if b"archive payload mismatch python.exe" not in r.stderr or (neg/"candidate-tree.zip").exists():raise RuntimeError("negative control not rejected for exact reason")
  r=run([HERE/"candidate_inventory.py","--root",root,"--reference",REF,"--evidence",neg,"--container-manifest",mf],1)
  if b"docker copy differs from in-container file manifest" not in r.stderr:raise RuntimeError("negative comparative control not rejected")
 print("PREFLIGHT_POSITIVE_AND_TWO_NEGATIVE_CONTROLS_PASS")
if __name__=="__main__":main()
