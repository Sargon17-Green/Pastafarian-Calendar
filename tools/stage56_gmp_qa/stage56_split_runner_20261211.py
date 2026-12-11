#!/usr/bin/env python3
"""QA Stage56 terpisah; tidak menerima Stage56. Tiada ulangan automatik."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone

REPO = "Sargon17-Green/Pastafarian-Calendar"
PHP_URL = "https://downloads.php.net/~windows/releases/php-8.3.37-nts-Win32-vs16-x64.zip"
PHP_SHA = "38808a798485e1c0938dfcce7e942131415fc6c7834f83a5a85a4c4edb5539d6"
FIXTURE = "tests/fixtures/stage56_opt_in_api_20261211.json"
FIXTURE_SHA = "7718db363ec9c916bb84b993db53f95a1e0c5bd9f99ab187f9897d6d11e25038"
SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
C = -13334246
TARGETS = [-13340403,-13338341,-13336278,-13336277,-13334156,-13332034,-13332033,-13329251,-13326467]
ORACLE = "tests/stage56_split_oracle_20261211.php"
CANDIDATE = "tests/stage56_split_candidate_20261211.php"
BOOTSTRAP = "tests/stage56_split_candidate_bootstrap.php"
RUNNER = "tools/stage56_gmp_qa/stage56_split_runner_20261211.py"
PINS = {
    "src/Patches/Stage56OptInDateTupleApi56.php":"a5a5ff7c5224b736d11e4046a516c017f9dd7805",
    "tests/stage56_opt_in_api_regression.php":"7a19e20fab1a527cfd032a383b93bc1015707903",
    "tests/bigint_karatsuba_sparse_regression.php":"8952d2509933dad0e32f3adfece090b04a249638",
    "tests/oracle/NormativeOracle.php":"e9e0db0f8ba69382cda00f831eb77b08217a2228",
    "tests/oracle/NormativeSauce.php":"feb255b32dc40bb43b5d722f5af8f3d021a4240c",
    "tests/oracle/NormativeMath.php":"551d985338dd74c68384fdc88130a60b64fb0df1",
    "tests/oracle/OrderedFamilies.php":"ac78ed190103620fc5bd14d23fbba2ffdbf0c2fe",
}
MARKERS = [f"SELESAI_SETEMPAT A{i:02d}" for i in range(1,11)]
FINAL_MARKER = "LULUS CALON SETEMPAT A01-A10; A01/A07 belum dibandingkan; Stage56_NOT_ACCEPTED"
SPARSE_MARKER = "LULUS bigint_karatsuba_sparse_regression kes=12"

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def utc(): return datetime.now(timezone.utc).isoformat()

def read_payload(raw):
    require(len(raw) <= 65536, "QA_JSON_SIZE")
    def unique(pairs):
        out = {}
        for k,v in pairs:
            require(k not in out, "QA_JSON_DUPLICATE")
            out[k] = v
        return out
    p = json.loads(raw, object_pairs_hook=unique)
    require(type(p) is dict and set(p)=={"schema","fixture_sha256","source_commit","calculation_jdn","targets","a01","snapshot_target","a07"}, "QA_JSON_KEYS")
    require(p["schema"]=="stage56-split-1" and p["fixture_sha256"]==FIXTURE_SHA and p["source_commit"]==SOURCE, "QA_CONTEXT")
    require(type(p["calculation_jdn"]) is int and p["calculation_jdn"]==C and type(p["snapshot_target"]) is int and p["snapshot_target"]==C, "QA_C")
    require(type(p["targets"]) is list and all(type(x) is int for x in p["targets"]) and p["targets"]==TARGETS, "QA_TARGETS")
    require(type(p["a01"]) is list and len(p["a01"])==9, "QA_A01_COUNT")
    for t in p["a01"]+[p["a07"]]:
        require(type(t) is list and len(t)==5 and [type(x) for x in t]==[int,str,int,str,int], "QA_TUPLE_TYPE")
        require(t[2]>0 and t[4]>0 and t[1] and t[3], "QA_TUPLE_VALUE")
    require([t[0] for t in p["a01"]]==[4999]*3+[5000]*3+[5001]*3 and p["a07"][0]==5000, "QA_YEAR_BOUNDARY")
    return p

def compare(expected, actual):
    e=read_payload(expected); a=read_payload(actual)
    diffs=[]
    for i,(x,y) in enumerate(zip(e["a01"]+[e["a07"]], a["a01"]+[a["a07"]])):
        for j,(u,v) in enumerate(zip(x,y)):
            if u!=v: diffs.append({"test":"A01" if i<9 else "A07","target":(TARGETS+[C])[i],"component":j+1,"expected":u,"actual":v})
    return {"status":"PADAN" if not diffs else "TIDAK_PADAN","a01_components":45,"a07_components":5,"differences":diffs,"stage56":"NOT_ACCEPTED"}

def download(url, dst):
    subprocess.run(["curl.exe","--fail","--silent","--show-error","--location","--connect-timeout","30","--max-time","180","--output",str(dst),url],check=True,timeout=190)

def unpack(z,d):
    with zipfile.ZipFile(z) as f:
        require(f.testzip() is None,"QA_ZIP_CRC")
        for n in f.namelist():
            require((d/n).resolve().is_relative_to(d.resolve()),"QA_ZIP_PATH")
        f.extractall(d)

def verified_checkout(work, commit):
    cj=work/"commit.json"; tj=work/"tree.json"; z=work/"source.zip"
    api=f"https://api.github.com/repos/{REPO}"
    download(f"{api}/commits/{commit}",cj)
    cm=json.loads(cj.read_bytes())
    require(cm["sha"]==commit,"QA_COMMIT")
    tree=cm["commit"]["tree"]["sha"]
    download(f"{api}/git/trees/{tree}?recursive=1",tj)
    tr=json.loads(tj.read_bytes())
    require(tr["sha"]==tree and not tr["truncated"],"QA_TREE")
    download(f"https://github.com/{REPO}/archive/{commit}.zip",z)
    d=work/"checkout"; unpack(z,d); root=d/f"Pastafarian-Calendar-{commit}"
    entries={}
    for x in tr["tree"]:
        if x["type"]=="blob":
            require(x["mode"] in ("100644","100755"),"QA_MODE")
            entries[x["path"]]=x["sha"]
        else: require(x["type"]=="tree","QA_TREE_TYPE")
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    require(actual==set(entries),"QA_TREE_PATHS")
    for p,h in entries.items(): require(blob((root/p).read_bytes())==h,"QA_BLOB_"+p)
    for p,h in PINS.items(): require(entries.get(p)==h,"QA_PIN_"+p)
    require(sha((root/FIXTURE).read_bytes())==FIXTURE_SHA,"QA_FIXTURE")
    require((root/RUNNER).read_bytes()==pathlib.Path(__file__).read_bytes(),"QA_RUNNER_SELF_PIN")
    return root,tree,entries

def copy_paths(root,dest,paths):
    for p in paths:
        to=dest/p; to.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/p,to)

def env_for(profile=None):
    e={k:v for k,v in os.environ.items() if not k.upper().startswith(("STAGE55_","STAGE56_","PHP_")) and k.upper()!="PHPRC"}
    if profile is not None: e.update(profile)
    return e

def run(args,cwd,env,limit,label,receipts):
    start=time.monotonic()
    try:
        r=subprocess.run(args,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=limit,close_fds=True)
        code,so,se,timed=r.returncode,r.stdout,r.stderr,False
    except subprocess.TimeoutExpired as exc:
        code,so,se,timed=124,exc.stdout or b"",exc.stderr or b"",True
    receipt={"label":label,"exit":code,"timeout":timed,"wall_s":time.monotonic()-start,"limit_s":limit}
    receipts.append(receipt)
    print(label,receipt,flush=True)
    return code,so,se,timed

def main(commit):
    require(re.fullmatch(r"[0-9a-f]{40}",commit) is not None,"QA_EXACT_COMMIT_REQUIRED")
    require(os.name=="nt","QA_WINDOWS_ONLY")
    out=pathlib.Path.home()/"Downloads"/("PC_PHP_MALAY_SPLIT_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    out.mkdir()
    work=pathlib.Path(tempfile.mkdtemp(prefix="PC_PHP_MALAY_SPLIT_"))
    m={"project_id":"PC-BRANCH-PHP-MALAY","commit":commit,"started":utc(),"status":"STOPPED","stage56":"NOT_ACCEPTED","php_heap_limit":"512M","receipts":[],"oracle_count":0,"candidate_count":0,"comparison_count":0}
    frozen=None
    print("RESULT_FOLDER="+str(out),flush=True)
    try:
        root,tree,entries=verified_checkout(work,commit)
        m.update(tree=tree,verified_blobs=len(entries),pinned_blobs=PINS,fixture_sha256=FIXTURE_SHA)
        phpz=work/"php.zip"; download(PHP_URL,phpz)
        require(sha(phpz.read_bytes())==PHP_SHA,"QA_PHP_SHA")
        phpdir=work/"php"; unpack(phpz,phpdir)
        m["php_archive_sha256"]=PHP_SHA
        o=work/"oracle_only"; c=work/"candidate_only"
        opaths=["src/BigInt.php","src/SourceLanguageCatalog.php",FIXTURE,ORACLE]+[p for p in PINS if p.startswith("tests/oracle/")]
        cpaths=[p for p in entries if p.startswith("src/")]+[FIXTURE,CANDIDATE,BOOTSTRAP,"tests/bigint_karatsuba_sparse_regression.php"]
        copy_paths(root,o,opaths);copy_paths(root,c,cpaths)
        require(not (c/"tests/oracle").exists() and not (c/ORACLE).exists(),"QA_CANDIDATE_ISOLATION")
        m["oracle_files"]=sorted(opaths);m["candidate_files"]=sorted(cpaths)
        shutil.rmtree(work/"checkout"); (work/"source.zip").unlink()
        php=str(phpdir/"php.exe")
        basic=[php,"-n","-d","memory_limit=512M","-d","max_execution_time=0"]
        gmp=basic+["-d","extension_dir="+str(phpdir/"ext"),"-d","extension=php_gmp.dll"]
        for label,args,folder,needed in [("oracle_preflight",gmp,o,True),("candidate_preflight",basic,c,False)]:
            code,so,se,timed=run(args+["-r","echo json_encode([PHP_VERSION,PHP_INT_SIZE,PHP_ZTS,extension_loaded('gmp'),ini_get('memory_limit')]);"],folder,env_for(),30,label,m["receipts"])
            (out/(label+".stdout")).write_bytes(so);(out/(label+".stderr")).write_bytes(se)
            require(code==0 and not se and not timed and json.loads(so)==["8.3.37",8,0,needed,"512M"],"QA_PREFLIGHT_"+label)
        m["oracle_count"]=1
        code,so,se,timed=run(gmp+[ORACLE],o,env_for({"STAGE55_PROFILE_PATH":str(o/"oracle.tsv")}),900,"oracle",m["receipts"])
        frozen=so
        (out/"oracle.stderr").write_bytes(se)
        if (o/"oracle.tsv").exists(): shutil.copyfile(o/"oracle.tsv",out/"oracle.tsv")
        require(code==0 and not se and not timed,"QA_ORACLE_EXIT")
        read_payload(frozen)
        require((o/"oracle.tsv").is_file() and (o/"oracle.tsv").read_text().count("\tweave_gmp_multiply\t1\t")==3,"QA_ORACLE_GMP_PROFILE")
        m["oracle_frozen_sha256"]=sha(frozen)
        # Tiada fail expected.json wujud ketika calon berjalan. Hasil Oracle
        # hanya dipegang oleh proses induk; tiada descriptor paip diwarisi.
        shutil.rmtree(o)
        require(not (out/"expected.json").exists() and not (o).exists(),"QA_FREEZE_SEPARATION")
        actual=c/"actual.json"
        m["candidate_count"]=1
        code,so,se,timed=run(basic+[CANDIDATE,str(actual)],c,env_for({"STAGE56_DP_PROFILE_PATH":str(c/"dp.jsonl"),"STAGE56_UNRANK_PROFILE_PATH":str(c/"unrank.jsonl")}),900,"candidate",m["receipts"])
        (out/"candidate.stdout").write_bytes(so);(out/"candidate.stderr").write_bytes(se)
        for name in ["dp.jsonl","unrank.jsonl"]:
            if (c/name).is_file(): shutil.copyfile(c/name,out/name)
        if actual.is_file(): shutil.copyfile(actual,out/"actual.json")
        require(code==0 and not se and not timed and actual.is_file(),"QA_CANDIDATE_EXIT")
        lines=so.decode("utf-8").splitlines()
        require([x for x in lines if x.startswith("SELESAI_SETEMPAT ")]==MARKERS and lines.count(FINAL_MARKER)==1 and lines.count(SPARSE_MARKER)==1,"QA_CANDIDATE_MARKERS")
        read_payload(actual.read_bytes())
        shutil.rmtree(c)
        (out/"expected.json").write_bytes(frozen)
        m["comparison_count"]=1
        code,so,se,timed=run([sys.executable,str(pathlib.Path(__file__).resolve()),"--compare",str(out/"expected.json"),str(out/"actual.json")],out,env_for(),30,"comparison",m["receipts"])
        (out/"comparison.json").write_bytes(so);(out/"comparison.stderr").write_bytes(se)
        require(code==0 and not se and not timed and json.loads(so)["status"]=="PADAN","QA_COMPARISON")
        m["status"]="DIAGNOSTIC_PASS_NOT_STAGE56_ACCEPTANCE"
    except Exception as e:
        m["error"]=repr(e);print(repr(e),flush=True)
    finally:
        if frozen is not None and not (out/"expected.json").exists():
            (out/"oracle.stdout.unadjudicated").write_bytes(frozen)
        shutil.rmtree(work,ignore_errors=True)
        m["cleanup"]=not work.exists();m["finished"]=utc()
        m["files"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())} for p in out.iterdir() if p.is_file()}
        (out/"manifest.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf-8")
        z=out/"PC_PHP_MALAY_SPLIT_EVIDENCE.zip"
        with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as f:
            for p in sorted(out.iterdir()):
                if p.is_file() and p!=z:f.write(p,p.name)
        with zipfile.ZipFile(z) as f:require(f.testzip() is None,"QA_EVIDENCE_CRC")
        print("FINAL="+m["status"]+" ZIP="+str(z)+" SHA256="+sha(z.read_bytes()),flush=True)
        try: subprocess.Popen(["explorer.exe","/select,",str(z)])
        except OSError: pass
    return 0 if m["status"]=="DIAGNOSTIC_PASS_NOT_STAGE56_ACCEPTANCE" else 2

if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]=="--compare":
        result=compare(pathlib.Path(sys.argv[2]).read_bytes(),pathlib.Path(sys.argv[3]).read_bytes())
        print(json.dumps(result,ensure_ascii=True))
        sys.exit(0 if result["status"]=="PADAN" else 2)
    if len(sys.argv)!=2:
        raise SystemExit("Guna: python stage56_split_runner_20261211.py SHA_KOMIT_TEPAT")
    sys.exit(main(sys.argv[1]))
