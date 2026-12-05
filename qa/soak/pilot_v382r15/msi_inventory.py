"""Read-only MSI database audit; no MSI install or candidate interpreter execution."""
import ctypes as c,ctypes.wintypes as w,hashlib,json,os,stat,sys,time
from pathlib import Path
m=c.WinDLL("msi.dll");H=w.UINT
def bind(name,args):
 f=getattr(m,name);f.argtypes=args;f.restype=w.UINT;return f
op=bind("MsiOpenDatabaseW",[w.LPCWSTR,c.c_void_p,c.POINTER(H)])
view=bind("MsiDatabaseOpenViewW",[H,w.LPCWSTR,c.POINTER(H)])
execute=bind("MsiViewExecute",[H,H]);fetch=bind("MsiViewFetch",[H,c.POINTER(H)])
close=bind("MsiCloseHandle",[H]);get=bind("MsiRecordGetStringW",[H,w.UINT,w.LPWSTR,c.POINTER(w.DWORD)])
fieldcount=bind("MsiRecordGetFieldCount",[H])
def check(b,msg):
 if not b:raise RuntimeError(msg)
def query(db,sql):
 v=H();check(view(db,sql,c.byref(v))==0,"view "+sql);rows=[]
 try:
  check(execute(v,0)==0,"execute "+sql)
  while True:
   r=H();code=fetch(v,c.byref(r))
   if code==259:break
   check(code==0,"fetch "+str(code))
   try:
    row=[]
    for i in range(1,fieldcount(r)+1):
     n=w.DWORD(0);rc=get(r,i,None,c.byref(n));check(rc in (0,234) and n.value<=1048576,"record length")
     buf=c.create_unicode_buffer(n.value+1);n.value+=1;check(get(r,i,buf,c.byref(n))==0,"record string");row.append(buf.value)
    rows.append(row);check(len(rows)<=100000,"row cap")
   finally:close(r)
  return rows
 finally:close(v)
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def main():
 check(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true","Windows CI only")
 root=Path(sys.argv[1]).resolve(strict=True);out=Path(sys.argv[2]);start=time.monotonic()
 files=[];dbs={};total=0
 for base,dirs,names in os.walk(root,followlinks=False):
  for n in sorted(dirs+names):
   p=Path(base)/n;s=p.lstat();check(not getattr(s,"st_file_attributes",0)&0x400,"reparse")
   if n in dirs:continue
   check(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"nonregular or linked file")
   total+=s.st_size;check(total<=1024**3 and len(files)<5000 and time.monotonic()-start<240,"layout cap")
   rel=p.relative_to(root).as_posix();files.append({"path":rel,"bytes":s.st_size,"sha256":sha(p)})
   if p.suffix.lower()!=".msi":continue
   db=H();check(op(str(p),None,c.byref(db))==0,"open MSI read-only "+rel)
   try:
    q="SELECT "+chr(96)+"Name"+chr(96)+" FROM "+chr(96)+"_Tables"+chr(96)
    tables={r[0] for r in query(db,q)}
    selected={}
    for t in ("Property","File","Media","Directory","Component","AdminExecuteSequence","CustomAction","InstallExecuteSequence"):
     if t in tables:
      sql="SELECT * FROM "+chr(96)+t+chr(96)
      selected[t]=query(db,sql)
    props={r[0]:r[1] for r in selected.get("Property",[]) if len(r)>=2}
    dbs[rel]={"tables":sorted(tables),"properties":props,"selected":selected}
   finally:close(db)
 files.sort(key=lambda x:x["path"])
 names={Path(x).name.lower() for x in dbs}
 required={"core.msi","exe.msi","lib.msi","dev.msi","doc.msi","pip.msi","test.msi","tcltk.msi","ucrt.msi"}
 check(required.issubset(names),"missing normal MSI components: "+str(sorted(required-names)))
 for rel,d in dbs.items():
  check("Property" in d["selected"],"MSI Property table missing "+rel)
  v=d["properties"].get("ProductVersion","")
  if not rel.lower().endswith("ucrt.msi"):check(v.startswith("3.12.10"),"MSI ProductVersion "+rel+" "+v)
 for name,obj in (("layout-inventory.json",files),("msi-tables.json",dbs)):
  (out/name).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True),encoding="utf-8")
 print(json.dumps({"files":len(files),"bytes":total,"msi":len(dbs),"requiredComponents":sorted(required),"customActions":sum(len(x["selected"].get("CustomAction",[])) for x in dbs.values())}),flush=True)
if __name__=="__main__":main()
