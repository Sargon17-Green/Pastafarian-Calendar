#!/usr/bin/env python3
"""Kourè QA lokal, pa gen rezo, pa gen CI, pa gen chanjman sous."""
import argparse, hashlib, itertools, json, os, pathlib, resource, statistics
import subprocess, time, zipfile

HERE=pathlib.Path(__file__).resolve().parent
LOCK=json.loads((HERE/"source_lock.json").read_text(encoding="utf-8"))
M=2**127-1
LUA_SHA="fbad3fa661bdc5d8d2c71250ecb4689a398d9515d2059554db3bf4ccabfdcd92"
LIMITS={"cpu_seconds":110,"wall_seconds":120,"address_space_bytes":768*1024**2,"file_size_bytes":16*1024**2}
KNOWN={
 "test/stage27_scope_tests.lua":"Stage 28+ antre twò bonè: postStir12",
 "test/stage28_scope_tests.lua":"Stage 29+ antre twò bonè: postStir12",
 "test/stage29_scope_tests.lua":"Fuit oracle/oswa Stage 30+: postStir12",
}
def sha(data): return hashlib.sha256(data).hexdigest()
def blob(data): return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def verify(root,lock):
 actual=set()
 for folder in ("src","test"):
  for p in (root/folder).rglob("*"):
   if p.is_symlink(): raise ValueError("Lyen senbolik: "+str(p))
   if p.is_file(): actual.add(p.relative_to(root).as_posix())
 if actual!=set(lock): raise ValueError("Envantè sous pa matche")
 for name,h in lock.items():
  if blob((root/name).read_bytes())!=h: raise ValueError("Git blob pa matche: "+name)
 return len(actual)
def limits():
 resource.setrlimit(resource.RLIMIT_CPU,(110,110))
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2))
 resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def save(x): return x%M or M
ORDERS=list(itertools.permutations(range(6)))
def stir(bowls):
 b=list(map(int,bowls))
 for k in range(1,13):
  saved=save(sum(b)+149*k)
  order=ORDERS[(saved-1)%720]
  nxt=[0]*6
  for j,i in enumerate(order):
   p,n=order[(j-1)%6],order[(j+1)%6]
   s=b[i]+3*b[p]+5*b[n]+saved+k+(j+1)**2
   nxt[i]=save(s*s+7*b[p]*b[n])
  b=nxt
 return ",".join(map(str,b))
def vectors():
 seeds=[[1,2,3,4,5,6],[M-i for i in range(6)],[17,19,23,29,31,37],
        [M-20-10*i for i in range(6)],[1,M,2,M-1,3,M-2],[M]*6]
 # 12 operasyon stir, 512 rès pa klas fallback.
 return {"stir":[list(map(str,s)) for s in seeds]*2,
         "fallback_720":[[str((M-17*i)**2), "720"] for i in range(1,513)],
         "fallback_negative":[[str(-(M-17*i)**2),str(M)] for i in range(1,513)]}
def lua_table(v):
 if isinstance(v,dict): return "{"+",".join("["+json.dumps(k)+"]="+lua_table(x) for k,x in v.items())+"}"
 if isinstance(v,list): return "{"+",".join(map(lua_table,v))+"}"
 return json.dumps(v,ensure_ascii=True)
def expected(v):
 return {k:[stir(x) if k=="stir" else str(int(x[0])%int(x[1])) for x in rows] for k,rows in v.items()}
def classify(name,a,b):
 if a["timeout"] or b["timeout"]: return "TIMEOUT"
 if a["exit"]==0 and b["exit"]==0 and not a["stderr"] and not b["stderr"] and a["stdout"]==b["stdout"]:
  return "MATCH_PASS"
 if name in KNOWN and a["exit"]==b["exit"]==1 and a["stdout"]==b["stdout"] and a["stderr"]==b["stderr"] and KNOWN[name].encode() in a["stderr"]:
  return "KNOWN_SCOPE_CONFLICT_NOT_PASS"
 return "MISMATCH_OR_UNEXPECTED_FAILURE"
def main():
 p=argparse.ArgumentParser()
 p.add_argument("mode",choices=["regression","benchmark"])
 p.add_argument("--base",required=True,type=pathlib.Path)
 p.add_argument("--qa",required=True,type=pathlib.Path)
 p.add_argument("--lua",required=True,type=pathlib.Path)
 p.add_argument("--out",required=True,type=pathlib.Path)
 p.add_argument("--authorize",required=True,choices=["RUN_ONCE_AFTER_OWNER_APPROVAL"])
 a=p.parse_args()
 roots={"A":a.base.resolve(),"B":a.qa.resolve()}
 lua=a.lua.resolve();out=a.out.resolve();archive=out.with_suffix(".zip")
 if archive.exists(): raise FileExistsError(archive)
 if roots["A"]==roots["B"] or any(out==r or r in out.parents or out in r.parents for r in roots.values()):
  raise ValueError("Chemen prèv ak sous dwe separe")
 out.mkdir(parents=True,exist_ok=False)
 deadline=time.monotonic()+900
 env={k:v for k,v in os.environ.items() if not (k.startswith("LUA_") or k.startswith("LD_"))}
 env["LC_ALL"]="C"
 receipt={"mode":a.mode,"status":"FAIL","base":LOCK["base"],"qa":LOCK["qa"],"limits":LIMITS,"campaign_wall_seconds":900,"runs":[]}
 def run(tag,side,cmd):
  remain=deadline-time.monotonic()
  if remain<=0: raise TimeoutError("Bidjè kanpay fini")
  start=time.monotonic();timed=False;rc=None
  op=out/(tag+".stdout");ep=out/(tag+".stderr")
  with op.open("xb") as o,ep.open("xb") as e:
   try: rc=subprocess.run([str(lua),*cmd],cwd=roots[side],env=env,stdout=o,stderr=e,timeout=min(120,remain),preexec_fn=limits).returncode
   except subprocess.TimeoutExpired: timed=True
  r={"tag":tag,"side":side,"exit":rc,"timeout":timed,"wall_seconds":time.monotonic()-start}
  receipt["runs"].append(r)
  return dict(r,stdout=op.read_bytes(),stderr=ep.read_bytes())
 try:
  assert sha(lua.read_bytes())==LUA_SHA,"Binè Lua pa menm"
  receipt["source_lock_before"]={s:verify(r,LOCK["base_lock" if s=="A" else "qa_lock"]) for s,r in roots.items()}
  version=subprocess.run([str(lua),"-v"],env=env,capture_output=True,timeout=5,check=True)
  receipt["lua_version"]=(version.stdout+version.stderr).decode().strip()
  assert receipt["lua_version"].startswith("Lua 5.3.6 ")
  (out/"native.started").write_text("Yon sèl kanpay otorize\n")
  if a.mode=="regression":
   outcomes=[]
   for i,name in enumerate(LOCK["tests"],1):
    # Chak tès nan pwosesis apa; pa rele suite ki rele lòt suite.
    runs={s:run(f"{i:02}_{s}",s,[name,"."]) for s in ("A","B")}
    outcomes.append({"test":name,"status":classify(name,runs["A"],runs["B"])})
   receipt["outcomes"]=outcomes
   statuses=[r["status"] for r in outcomes]
   receipt["status"]="PASS" if all(x=="MATCH_PASS" for x in statuses) else ("MATCH_WITH_KNOWN_CONFLICTS_NOT_FULL_PASS" if all(x in ("MATCH_PASS","KNOWN_SCOPE_CONFLICT_NOT_PASS") for x in statuses) else "FAIL")
  else:
   v=vectors();want=expected(v)
   (out/"vectors.json").write_text(json.dumps(v,indent=2)+"\n")
   vector_path=out/"vectors.lua"
   vector_path.write_text("return "+lua_table(v)+"\n")
   (out/"expected.json").write_text(json.dumps(want,indent=2)+"\n")
   results={}
   for kind in v:
    pairs=[]
    for i in range(8):
     pair={}
     for s in ("A","B") if i%2==0 else ("B","A"):
      r=run(f"{kind}_{i+1:02}_{s}",s,[str(HERE/"benchmark.lua"),".",kind,str(vector_path)])
      assert r["exit"]==0 and not r["timeout"] and not r["stderr"],r["tag"]
      lines=r["stdout"].decode("utf-8").splitlines()
      assert lines[0].startswith("CPU\t") and lines[-1]=="BENCHMARK_COMPLETE",r["tag"]
      assert lines[1:-1]==[f"ROW\t{j}\t{x}" for j,x in enumerate(want[kind],1)],r["tag"]
      cpu=float(lines[0].split("\t")[1]);assert 0<cpu<=110
      pair[s]={"cpu_seconds":cpu,"wall_seconds":r["wall_seconds"]}
     pairs.append(pair)
    ratios=[x["A"]["cpu_seconds"]/x["B"]["cpu_seconds"] for x in pairs]
    results[kind]={"pairs":pairs,"median_speedup":statistics.median(ratios),
       "qa_faster_pairs":sum(x>1 for x in ratios),
       "median_cpu_A":statistics.median(x["A"]["cpu_seconds"] for x in pairs),
       "median_cpu_B":statistics.median(x["B"]["cpu_seconds"] for x in pairs)}
   receipt["benchmark"]=results
   # Kritè pwopoze, pa akseptasyon pwodiksyon; mezi kout = ensifizan.
   if any(min(r["median_cpu_A"],r["median_cpu_B"])<0.1 for r in results.values()):
    receipt["status"]="TIMING_INCONCLUSIVE"
   elif results["stir"]["median_speedup"]>=1.10 and results["stir"]["qa_faster_pairs"]>=7 and all(results[k]["median_speedup"]>=1/1.10 for k in ("fallback_720","fallback_negative")):
    receipt["status"]="BENCHMARK_THRESHOLD_MET"
   else: receipt["status"]="BENCHMARK_THRESHOLD_NOT_MET"
  receipt["source_lock_after"]={s:verify(r,LOCK["base_lock" if s=="A" else "qa_lock"]) for s,r in roots.items()}
 except Exception as ex:
  receipt["status"]="FAIL";receipt["failure"]=repr(ex)
 finally:
  (out/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  files=sorted(x for x in out.iterdir() if x.is_file())
  manifest=out/"manifest.sha256"
  manifest.write_text("".join(sha(x.read_bytes())+"  "+x.name+"\n" for x in files))
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
   for f in files+[manifest]: z.write(f,f.name)
  with zipfile.ZipFile(archive) as z: assert z.testzip() is None
  print(json.dumps({"status":receipt["status"],"archive":str(archive),"sha256":sha(archive.read_bytes())},ensure_ascii=False))
 return 0 if receipt["status"] in ("PASS","BENCHMARK_THRESHOLD_MET") else 1
if __name__=="__main__": raise SystemExit(main())
