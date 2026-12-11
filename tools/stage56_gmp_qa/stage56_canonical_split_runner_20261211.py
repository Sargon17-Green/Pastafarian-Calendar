#!/usr/bin/env python3
"""QA Stage56 dengan rujukan kanonik Python dan Scroll; bukan penerimaan. Tiada ulangan."""
import hashlib
import base64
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
CANDIDATE = "tests/stage56_split_candidate_20261211.php"
BOOTSTRAP = "tests/stage56_split_candidate_bootstrap.php"
RUNNER = "tools/stage56_gmp_qa/stage56_canonical_split_runner_20261211.py"
CANONICAL_REPO = "Sargon17-Green/pastafari-calendar"
CANONICAL_TREE = "7d6af36db062cad249e6ad768790fa99129922e6"
CORE = "implementations/python/pastafari_calendar/core.py"
INIT = "implementations/python/pastafari_calendar/__init__.py"
SCROLL = "verification/reference-oracle/reference.mjs"
CATALOG = "src/SourceLanguageCatalog.php"
CORE_SHA = "c0f5d18836dc3494affcb8122b863242e35958c7f90928608ccc0f779883a1ef"
SCROLL_SHA = "21c103d3540eb5481445a190cef98f2628de7eb90b7240879fede0d519cf4a95"
Q1_SHA = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
Q1_B64 = "eyJjYWxjdWxhdGlvbl9qZG4iOi0xMzMzNDI0NiwiY29tcG9uZW50X2NvdW50Ijo0NSwiY29yZV9zaGEyNTYiOiJjMGY1ZDE4ODM2ZGMzNDk0YWZmY2I4MTIyYjg2MzI0MmUzNTk1OGM3ZjkwOTI4NjA4Y2NjMGY3Nzk4ODNhMWVmIiwiZ2F0ZV9jb3VudCI6MjcsInByb2plY3RfaWQiOiJQQy1CUkFOQ0gtUEhQLU1BTEFZIiwicmVjb3JkcyI6W3sidGFyZ2V0IjotMTMzNDA0MDMsInR1cGxlIjpbNDk5OSwi157Xl9ep15HXlCIsMSwi16bXpNeo15PXoiIsMV19LHsidGFyZ2V0IjotMTMzMzgzNDEsInR1cGxlIjpbNDk5OSwi15DXqNeTIiwyMzIsIteY15nXnyIsNjFdfSx7InRhcmdldCI6LTEzMzM2Mjc4LCJ0dXBsZSI6WzQ5OTksIteQ15vXkyIsNDMzLCLXlNeT15zXqiDXlNeh15LXldeo15QiLDEyMV19LHsidGFyZ2V0IjotMTMzMzYyNzcsInR1cGxlIjpbNTAwMCwi15DXm9eTIiwxLCLXktee15wiLDFdfSx7InRhcmdldCI6LTEzMzM0MTU2LCJ0dXBsZSI6WzUwMDAsItem15fXldenIiw5MCwi15bXpNeqIiw2OF19LHsidGFyZ2V0IjotMTMzMzIwMzQsInR1cGxlIjpbNTAwMCwi16DXlNeoIiwyMTgsItep157Xl9eUIiwxMDVdfSx7InRhcmdldCI6LTEzMzMyMDMzLCJ0dXBsZSI6WzUwMDEsIteQ16nXm9eV15wiLDEsIteR15HXnCIsMV19LHsidGFyZ2V0IjotMTMzMjkyNTEsInR1cGxlIjpbNTAwMSwi15LXldee15AiLDQ3MCwi16LXldeo16MiLDU5XX0seyJ0YXJnZXQiOi0xMzMyNjQ2NywidHVwbGUiOls1MDAxLCLXp9eo158iLDczNywi15DXktehIiwxMjNdfV0sInJlZmVyZW5jZV96aXBfc2hhMjU2IjoiMjdmNmRlNmRlMmZmNTI1ZTMyZDVkNWY3YmM1NWNlNDFlYmVhZTlkNDg4MjEyZjVjMDdhNmE3NGVlODAwYjUwMCIsInNjcm9sbF9zaGEyNTYiOiIyMWMxMDNkMzU0MGViNTQ4MTQ0NWExOTBjZWY5OGYyNjI4ZGU3ZWI5MGI3MjQwODc5ZmVkZTBkNTE5Y2Y0YTk1Iiwic291cmNlX2NvbW1pdCI6ImNjMmNmMGI0MjI3NTdhNWU3YzMzMjE4Y2UzMGNmZmE4Zjk5YzY3ODYiLCJzdGF0dXMiOiJRMV9FWFBFQ1RFRF9GUk9aRU5fTk9UX1NUQUdFNTZfQUNDRVBUQU5DRSIsInRhcmdldF9jb3VudCI6OSwieWVhcl9zZWFtcyI6MiwieWVhcnMiOlt7ImNsb3NlR2F0ZURheSI6LTEzMzM2Mjc4LCJjbG9zZUdhdGVJbmRleCI6LTQsIm51bWJlciI6NDk5OSwib3BlbkdhdGVEYXkiOi0xMzM0MDQwNCwib3BlbkdhdGVJbmRleCI6LTEyfSx7ImNsb3NlR2F0ZURheSI6LTEzMzMyMDM0LCJjbG9zZUdhdGVJbmRleCI6NCwibnVtYmVyIjo1MDAwLCJvcGVuR2F0ZURheSI6LTEzMzM2Mjc4LCJvcGVuR2F0ZUluZGV4IjotNH0seyJjbG9zZUdhdGVEYXkiOi0xMzMyNjQ2NywiY2xvc2VHYXRlSW5kZXgiOjE0LCJudW1iZXIiOjUwMDEsIm9wZW5HYXRlRGF5IjotMTMzMzIwMzQsIm9wZW5HYXRlSW5kZXgiOjR9XX0K"
CANONICAL_PINS = {
    CORE: "e99f6a6b2413bed2f972ef24360a466df59e34cd",
    INIT: "75d421f7c2f6df5d29bdd3ad680b9895d0522ddf",
    SCROLL: "8c8f092cb43fbaa76a9e7b33aaee1f19266ba516",
}
PINS = {
    CATALOG:"e01ddb69525e866bad46b943189c3f5050750a03",
    CANDIDATE:"43e6e23c8300e4cb14e5d480c9d8c2603415a794",
    BOOTSTRAP:"d8ca2da1ae6805eef83a6fb355d430df5a1ec6e9",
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

def canonical_checkout(o):
    meta=o/"metadata"; meta.mkdir(parents=True)
    api=f"https://api.github.com/repos/{CANONICAL_REPO}"
    cm=meta/"commit.json"; tr=meta/"tree.json"
    download(f"{api}/commits/{SOURCE}",cm)
    c=json.loads(cm.read_bytes())
    require(c["sha"]==SOURCE and c["commit"]["tree"]["sha"]==CANONICAL_TREE,"QA_CANONICAL_COMMIT")
    download(f"{api}/git/trees/{CANONICAL_TREE}?recursive=1",tr)
    t=json.loads(tr.read_bytes())
    require(t["sha"]==CANONICAL_TREE and not t["truncated"],"QA_CANONICAL_TREE")
    entries={e["path"]:e for e in t["tree"]}
    for p,h in CANONICAL_PINS.items():
        require(entries[p]["type"]=="blob" and entries[p]["sha"]==h and entries[p]["mode"] in ("100644","100755"),"QA_CANONICAL_PIN_"+p)
        dest=o/p; dest.parent.mkdir(parents=True,exist_ok=True)
        download(f"https://raw.githubusercontent.com/{CANONICAL_REPO}/{SOURCE}/{p}",dest)
        require(blob(dest.read_bytes())==h,"QA_CANONICAL_BLOB_"+p)
    require(sha((o/CORE).read_bytes())==CORE_SHA and sha((o/SCROLL).read_bytes())==SCROLL_SHA,"QA_CANONICAL_SHA256")

def py_reference(root):
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(root/"implementations/python"))
    from pastafari_calendar.core import CalculationState, gate_position, CUTLET_NAMES, MONTH_NAMES
    state=CalculationState(C)
    anchor=state.get_year_5000()
    years=[{"number":y.number,"openGateIndex":y.open_index,"closeGateIndex":y.close_index,"openGateDay":y.start_jdn-1,"closeGateDay":y.end_jdn} for y in (state.previous_year(anchor),anchor,state.next_year(anchor))]
    return {"years":years,"gates":{str(i):gate_position(i) for i in range(-12,15)},"cutlets":list(CUTLET_NAMES),"months":list(MONTH_NAMES),"records":[{"target":t,"tuple":state.convert(t).to_dict()} for t in TARGETS+[C]]}

JS = r"""
import {pathToFileURL} from 'node:url';
const {ReferenceCalendar,serializeBigInts,CUTLET_NAMES,MONTH_NAMES}=await import(pathToFileURL(process.argv[1]).href);
const c=-13334246;
const targets=[-13340403,-13338341,-13336278,-13336277,-13334156,-13332034,-13332033,-13329251,-13326467,c];
const cal=new ReferenceCalendar(BigInt(c));
const anchor=cal.years.get('5000');
const years=[cal.previousYear(anchor),anchor,cal.nextYear(anchor)].map(y=>({number:Number(y.number),openGateIndex:y.openGateIndex,closeGateIndex:y.closeGateIndex,openGateDay:Number(y.openingGate),closeGateDay:Number(y.closingGate)}));
const gates=Object.fromEntries(Array.from({length:27},(_,i)=>[String(i-12),Number(cal.gateTable.position(i-12))]));
process.stdout.write(JSON.stringify({years,gates,cutlets:CUTLET_NAMES,months:MONTH_NAMES,records:targets.map(t=>({target:t,tuple:serializeBigInts(cal.convertJdn(BigInt(t)))}))}));
"""

def catalog_parse(raw):
    require(blob(raw)==PINS[CATALOG],"QA_CATALOG_PIN")
    s=raw.decode("utf-8")
    result=[]
    for label,n in [("CUTLETS",17),("MONTHS",47)]:
        found=re.findall(r"private const "+label+r" = \[(.*?)\];",s,re.S)
        require(len(found)==1,"QA_CATALOG_SECTION")
        pairs=re.findall(r"^\s*(\d+)\s*=>\s*'([^']+)'\s*,\s*$",found[0],re.M)
        require([int(x[0]) for x in pairs]==list(range(1,n+1)),"QA_CATALOG_INDEX")
        names=[x[1] for x in pairs]
        require(len(set(names))==n,"QA_CATALOG_UNIQUE")
        result.append(names)
    return result

def raw_tuple(d):
    require(type(d) is dict and set(d)=={"year","cutletName","dayInCutlet","monthName","dayInMonth"},"QA_CANONICAL_TUPLE_KEYS")
    require(type(d["year"]) is str and re.fullmatch(r"[1-9][0-9]*",d["year"]) and int(d["year"]) in (4999,5000,5001),"QA_CANONICAL_YEAR")
    require(all(type(d[k]) is str and d[k] for k in ("cutletName","monthName")),"QA_CANONICAL_NAMES")
    require(all(type(d[k]) is int and d[k]>0 for k in ("dayInCutlet","dayInMonth")),"QA_CANONICAL_DAY")
    return [int(d["year"]),d["cutletName"],d["dayInCutlet"],d["monthName"],d["dayInMonth"]]

def canonical_freeze(pyraw,jsraw,fixture,catalog):
    require(len(pyraw)<=65536 and len(jsraw)<=65536,"QA_CANONICAL_SIZE")
    py=json.loads(pyraw); js=json.loads(jsraw)
    require(py==js and set(py)=={"years","gates","cutlets","months","records"},"QA_CANONICAL_DIFFERENTIAL")
    require(py["years"]==fixture["trusted_years"] and py["gates"]==fixture["gate_positions"],"QA_CANONICAL_WITNESS")
    require(len(py["gates"])==27 and len(py["years"])==3,"QA_CANONICAL_GEOMETRY")
    require(py["years"][0]["closeGateDay"]==py["years"][1]["openGateDay"] and py["years"][1]["closeGateDay"]==py["years"][2]["openGateDay"],"QA_CANONICAL_SEAMS")
    qraw=base64.b64decode(Q1_B64,validate=True)
    require(sha(qraw)==Q1_SHA,"QA_Q1_FREEZE_PIN")
    q=json.loads(qraw)
    require(q["project_id"]=="PC-BRANCH-PHP-MALAY" and q["status"]=="Q1_EXPECTED_FROZEN_NOT_STAGE56_ACCEPTANCE" and q["source_commit"]==SOURCE and q["calculation_jdn"]==C and q["years"]==py["years"] and q["core_sha256"]==CORE_SHA and q["scroll_sha256"]==SCROLL_SHA and q["target_count"]==9 and q["component_count"]==45,"QA_Q1_CONTEXT")
    require([r["target"] for r in py["records"]]==TARGETS+[C],"QA_CANONICAL_TARGETS")
    tuples=[raw_tuple(r["tuple"]) for r in py["records"]]
    require(q["records"]==[{"target":t,"tuple":v} for t,v in zip(TARGETS,tuples[:9])],"QA_Q1_REPRODUCTION")
    src=[py["cutlets"],py["months"]]
    for names,n in zip(src,[17,47]):
        require(type(names) is list and len(names)==n and len(set(names))==n and all(type(x) is str and x for x in names),"QA_SOURCE_CATALOG")
    mapped=[]; indices=[]
    for t in tuples:
        ci=src[0].index(t[1]); mi=src[1].index(t[3])
        indices.append({"cutlet_index":ci+1,"month_index":mi+1})
        mapped.append([t[0],catalog[0][ci],t[2],catalog[1][mi],t[4]])
    payload={"schema":"stage56-split-1","fixture_sha256":FIXTURE_SHA,"source_commit":SOURCE,"calculation_jdn":C,"targets":TARGETS,"a01":mapped[:9],"snapshot_target":C,"a07":mapped[9]}
    frozen=(json.dumps(payload,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8")
    read_payload(frozen)
    proof={"q1_sha256":Q1_SHA,"q1_reproduced":9,"canonical_agreement":10,"indices":indices,"catalog_blob":PINS[CATALOG],"source_catalog_counts":[17,47],"python_sha256":sha(pyraw),"scroll_sha256":sha(jsraw)}
    return frozen,proof

def main(commit):
    require(re.fullmatch(r"[0-9a-f]{40}",commit) is not None,"QA_EXACT_COMMIT_REQUIRED")
    require(os.name=="nt","QA_WINDOWS_ONLY")
    out=pathlib.Path.home()/"Downloads"/("PC_PHP_MALAY_CANONICAL_SPLIT_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    out.mkdir()
    work=pathlib.Path(tempfile.mkdtemp(prefix="PC_PHP_MALAY_CANONICAL_SPLIT_"))
    m={"project_id":"PC-BRANCH-PHP-MALAY","commit":commit,"started":utc(),"status":"STOPPED","stage56":"NOT_ACCEPTED","php_heap_limit":"512M","receipts":[],"python_reference_count":0,"scroll_reference_count":0,"candidate_count":0,"comparison_count":0}
    frozen=None
    reference_raw={}
    proof=None
    print("RESULT_FOLDER="+str(out),flush=True)
    try:
        root,tree,entries=verified_checkout(work,commit)
        m.update(tree=tree,verified_blobs=len(entries),pinned_blobs=PINS,fixture_sha256=FIXTURE_SHA)
        phpz=work/"php.zip"; download(PHP_URL,phpz)
        require(sha(phpz.read_bytes())==PHP_SHA,"QA_PHP_SHA")
        phpdir=work/"php"; unpack(phpz,phpdir)
        m["php_archive_sha256"]=PHP_SHA
        o=work/"canonical_only"; o.mkdir()
        c=work/"candidate_only"
        cpaths=[p for p in entries if p.startswith("src/")]+[FIXTURE,CANDIDATE,BOOTSTRAP,"tests/bigint_karatsuba_sparse_regression.php"]
        fixture=json.loads((root/FIXTURE).read_bytes())
        require(fixture["source_commit"]==SOURCE and fixture["calculation_jdn"]==C and fixture["targets"]==TARGETS,"QA_FIXTURE_CONTEXT")
        catalog=catalog_parse((root/CATALOG).read_bytes())
        copy_paths(root,c,cpaths)
        require(not (c/"tests/oracle").exists(),"QA_CANDIDATE_ISOLATION")
        m["candidate_files"]=sorted(cpaths)
        shutil.rmtree(work/"checkout"); (work/"source.zip").unlink()
        canonical_checkout(o)
        m["canonical_commit"]=SOURCE;m["canonical_tree"]=CANONICAL_TREE;m["canonical_blobs"]=CANONICAL_PINS
        php=str(phpdir/"php.exe")
        basic=[php,"-n","-d","memory_limit=512M","-d","max_execution_time=0"]
        code,so,se,timed=run(basic+["-r","echo json_encode([PHP_VERSION,PHP_INT_SIZE,PHP_ZTS,extension_loaded('gmp'),ini_get('memory_limit')]);"],c,env_for(),30,"candidate_preflight",m["receipts"])
        (out/"candidate_preflight.stdout").write_bytes(so);(out/"candidate_preflight.stderr").write_bytes(se)
        require(code==0 and not se and not timed and json.loads(so)==["8.3.37",8,0,False,"512M"],"QA_CANDIDATE_PREFLIGHT")
        node=shutil.which("node")
        require(node is not None,"QA_NODE_MISSING")
        code,so,se,timed=run([node,"--version"],o,env_for(),30,"node_version",m["receipts"])
        (out/"node_version.stdout").write_bytes(so);(out/"node_version.stderr").write_bytes(se)
        require(code==0 and not se and not timed,"QA_NODE_PREFLIGHT")
        m["python_version"]=sys.version;m["node_version"]=so.decode().strip()
        # Bajet masa gabungan kedua-dua enjin 900s; tiada proses anak bersarang.
        deadline=time.monotonic()+900
        m["python_reference_count"]=1
        code,so,se,timed=run([sys.executable,"-I","-B",str(pathlib.Path(__file__).resolve()),"--python-reference",str(o)],o,env_for(),max(0.001,deadline-time.monotonic()),"python_reference",m["receipts"])
        reference_raw["python"]=so;(out/"python_reference.stderr").write_bytes(se)
        require(code==0 and not se and not timed,"QA_PYTHON_REFERENCE_EXIT")
        require(time.monotonic()<deadline,"QA_REFERENCE_DEADLINE")
        m["scroll_reference_count"]=1
        code,so,se,timed=run([node,"--input-type=module","-e",JS,str(o/SCROLL)],o,env_for(),max(0.001,deadline-time.monotonic()),"scroll_reference",m["receipts"])
        reference_raw["scroll"]=so;(out/"scroll_reference.stderr").write_bytes(se)
        require(code==0 and not se and not timed,"QA_SCROLL_REFERENCE_EXIT")
        frozen,proof=canonical_freeze(reference_raw["python"],reference_raw["scroll"],fixture,catalog)
        m["oracle_frozen_sha256"]=sha(frozen)
        m["q1_reproduced"]=9;m["canonical_agreement"]=10
        # Data rujukan hanya di memori induk; tiada expected atau hasil mentah di cakera calon.
        shutil.rmtree(o)
        require(not (out/"expected.json").exists() and not o.exists(),"QA_FREEZE_SEPARATION")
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
        for name,data in reference_raw.items():
            (out/(name+"_reference.stdout")).write_bytes(data)
        if proof is not None:
            (out/"canonical_proof.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf-8")
        shutil.rmtree(work,ignore_errors=True)
        m["cleanup"]=not work.exists();m["finished"]=utc()
        m["files"]={p.name:{"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())} for p in out.iterdir() if p.is_file()}
        (out/"manifest.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf-8")
        z=out/"PC_PHP_MALAY_CANONICAL_SPLIT_EVIDENCE.zip"
        with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as f:
            for p in sorted(out.iterdir()):
                if p.is_file() and p!=z:f.write(p,p.name)
        with zipfile.ZipFile(z) as f:require(f.testzip() is None,"QA_EVIDENCE_CRC")
        print("FINAL="+m["status"]+" ZIP="+str(z)+" SHA256="+sha(z.read_bytes()),flush=True)
        try: subprocess.Popen(["explorer.exe","/select,",str(z)])
        except OSError: pass
    return 0 if m["status"]=="DIAGNOSTIC_PASS_NOT_STAGE56_ACCEPTANCE" else 2

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--python-reference":
        print(json.dumps(py_reference(pathlib.Path(sys.argv[2]).resolve()),ensure_ascii=True))
        sys.exit(0)
    if len(sys.argv)==4 and sys.argv[1]=="--compare":
        result=compare(pathlib.Path(sys.argv[2]).read_bytes(),pathlib.Path(sys.argv[3]).read_bytes())
        print(json.dumps(result,ensure_ascii=True))
        sys.exit(0 if result["status"]=="PADAN" else 2)
    if len(sys.argv)!=2:
        raise SystemExit("Guna: python stage56_canonical_split_runner_20261211.py SHA_KOMIT_TEPAT")
    sys.exit(main(sys.argv[1]))
