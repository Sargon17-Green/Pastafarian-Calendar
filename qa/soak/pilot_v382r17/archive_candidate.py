"""Archive actual candidate bytes against in-container manifest before comparative audit."""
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
    cm=json.loads((out/"installed-manifest.json").read_text(encoding="utf-8-sig"))
    require(cm["schema"]=="V382R17_INSTALLED_PYTHON_TREE/1" and cm["root"]==r"C:\Python312","container manifest identity")
    rows=sorted(cm["files"],key=lambda r:r["path"]);dirs=sorted(cm["directories"])
    require(len(dirs)==cm["directoryCount"]<=60000,"directory count")
    require(all(set(r)=={"path","bytes","sha256"} and type(r["bytes"]) is int and r["bytes"]>=0 and len(r["sha256"])==64 for r in rows),"manifest row")
    require(sum(r["bytes"] for r in rows)==cm["bytes"],"manifest bytes")
    closure=hashlib.sha256(json.dumps(rows,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    inv={"files":rows,"file_count":cm["fileCount"],"bytes":cm["bytes"],"sha256":closure}
    paths=[r["path"] for r in rows]
    require(len(rows)==inv["file_count"]<=50000 and inv["bytes"]<=3*1024**3,"candidate archive bounds")
    require(len(paths+dirs)==len({p.casefold() for p in paths+dirs}),"duplicate archive members")
    for p in paths+dirs:
        pure=PurePosixPath(p)
        require(p and not pure.is_absolute() and pure.as_posix()==p and ".." not in pure.parts and "\\" not in p and ":" not in p,"unsafe archive member")
    actual_files=set();actual_dirs=set()
    def fail(e):raise e
    for base,ds,fs in os.walk(root,followlinks=False,onerror=fail):
        for name in ds+fs:
            p=Path(base)/name;s=p.lstat()
            require(not getattr(s,"st_file_attributes",0)&0x400,"archive reparse")
            rel=p.relative_to(root).as_posix()
            if stat.S_ISDIR(s.st_mode):actual_dirs.add(rel)
            else:
                require(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"archive file identity")
                actual_files.add(rel)
    require(actual_files==set(paths) and actual_dirs==set(dirs),"tree differs before archive")
    require(not root.is_symlink() and not root.is_junction(),"root reparse")
    target=out/"candidate-tree.partial.zip"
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
    target.rename(out/"candidate-tree.zip")
    receipt={"schema":"V382R17_CANDIDATE_ARCHIVE/1","status":"BYTE_READBACK_PASS","files":len(rows),"directories":len(dirs),"uncompressedBytes":inv["bytes"],"archiveBytes":n,"archiveSha256":h,"inventoryClosure":inv["sha256"],"wallSeconds":time.monotonic()-started,"aclPreserved":False,"qualification":False}
    (out/"candidate-archive.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt),flush=True)
if __name__=="__main__":main()
