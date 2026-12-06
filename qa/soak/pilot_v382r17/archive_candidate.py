"""Archive actual candidate bytes only after the full-tree audit, then re-read every member."""
import hashlib,json,os,stat,sys,time,zipfile
from pathlib import Path,PurePosixPath
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def hash_stream(f):
    h=hashlib.sha256()
    n=0
    while chunk:=f.read(1024*1024):
        h.update(chunk);n+=len(chunk)
    return n,h.hexdigest()
def main():
    root=Path(sys.argv[1]).resolve(strict=True);out=Path(sys.argv[2]).resolve(strict=True)
    require(os.name=="nt" and os.environ.get("GITHUB_ACTIONS")=="true","Windows QA only")
    inv=json.loads((out/"inventory-before.json").read_bytes())
    require(inv==json.loads((out/"inventory-after.json").read_bytes()),"candidate inventory differs")
    rows=inv["files"];structure=json.loads((out/"structure.json").read_bytes())
    dirs=sorted(r["path"] for r in structure if r["directory"])
    paths=[r["path"] for r in rows]
    require(len(rows)==inv["file_count"]<=50000 and inv["bytes"]<=3*1024**3,"candidate archive bounds")
    require(len(paths+dirs)==len({p.casefold() for p in paths+dirs}),"duplicate archive members")
    for p in paths+dirs:
        pure=PurePosixPath(p)
        require(p and not pure.is_absolute() and pure.as_posix()==p and ".." not in pure.parts and "\\" not in p and ":" not in p,"unsafe archive member")
    actual_files=set();actual_dirs=set()
    for base,ds,fs in os.walk(root,followlinks=False):
        for name in ds+fs:
            p=Path(base)/name;s=p.lstat()
            require(not getattr(s,"st_file_attributes",0)&0x400,"archive reparse")
            rel=p.relative_to(root).as_posix()
            if stat.S_ISDIR(s.st_mode):actual_dirs.add(rel)
            else:
                require(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"archive file identity")
                actual_files.add(rel)
    require(actual_files==set(paths) and actual_dirs==set(dirs),"tree differs before archive")
    target=out/"candidate-tree.zip"
    started=time.monotonic()
    with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=1,strict_timestamps=False) as z:
        for d in dirs:
            z.write(root/d,d+"/")
        for row in rows:
            require(time.monotonic()-started<220,"archive time limit")
            z.write(root/row["path"],row["path"])
    with zipfile.ZipFile(target) as z:
        names=z.namelist()
        require(len(names)==len(rows)+len(dirs) and set(names)==set(paths)|{d+"/" for d in dirs},"archive names")
        require(all(z.getinfo(d+"/").is_dir() for d in dirs),"archive directory types")
        for row in rows:
            require(time.monotonic()-started<270,"archive readback time")
            with z.open(row["path"]) as f:n,h=hash_stream(f)
            require(n==row["bytes"] and h==row["sha256"],"archive payload mismatch "+row["path"])
    with target.open("rb") as f:n,h=hash_stream(f)
    receipt={"schema":"V382R17_CANDIDATE_ARCHIVE/1","status":"BYTE_READBACK_PASS","files":len(rows),"directories":len(dirs),"uncompressedBytes":inv["bytes"],"archiveBytes":n,"archiveSha256":h,"inventoryClosure":inv["sha256"],"wallSeconds":time.monotonic()-started,"aclPreserved":False,"qualification":False}
    (out/"candidate-archive.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt),flush=True)
if __name__=="__main__":main()
