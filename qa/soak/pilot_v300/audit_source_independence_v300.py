"""Static source-separation audit for the pinned Python REF-41 / Kotlin production pilot.
This reads source trees only. It never builds or invokes a date converter.
"""
from pathlib import Path
import ast,hashlib,json,os,re,subprocess

PY_COMMIT="0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4"
KT_COMMIT="0c703446d8a3b7435698bd16402ac5fa30e461c9"
PY_PATH="tests/normative_reference.py"
BRIDGE_PATH="soak/Post55ProductionDateBridge.kt"
EXPECTED_PY_BLOB="d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53"
EXPECTED_BRIDGE_BLOB="3c328abfd40b6fc1edf730e6012b05ad7fcb65d6"
OUT=Path(os.environ.get("V300_EVIDENCE_DIR","evidence"))
def require(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
def blob(repo,path):
    return git(repo,"rev-parse",f"HEAD:{path}")
def assign(tree,name):
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            return node.value
    raise AssertionError("missing Python constant "+name)
def eval_names(node,names):
    if isinstance(node,ast.Constant):return node.value
    if isinstance(node,ast.Name):
        require(node.id in names,"unresolved literal name "+node.id);return names[node.id]
    if isinstance(node,ast.Tuple):return tuple(eval_names(x,names) for x in node.elts)
    if isinstance(node,ast.List):return [eval_names(x,names) for x in node.elts]
    if isinstance(node,ast.UnaryOp):
        value=eval_names(node.operand,names)
        if isinstance(node.op,ast.USub):return -value
        if isinstance(node.op,ast.UAdd):return value
    if isinstance(node,ast.BinOp):
        a=eval_names(node.left,names);b=eval_names(node.right,names)
        if isinstance(node.op,ast.Pow):return a**b
        if isinstance(node.op,ast.Sub):return a-b
        if isinstance(node.op,ast.Add):return a+b
        if isinstance(node.op,ast.Mult):return a*b
    raise AssertionError("unsupported constant expression "+ast.dump(node))
def run_audit():
    pyroot=Path(os.environ["V300_PY_ROOT"]).resolve(strict=True)
    ktroot=Path(os.environ["V300_KT_ROOT"]).resolve(strict=True)
    require(git(pyroot,"rev-parse","HEAD")==PY_COMMIT,"Python source pin mismatch")
    require(git(ktroot,"rev-parse","HEAD")==KT_COMMIT,"Kotlin source pin mismatch")
    pypath=pyroot/PY_PATH;bridgepath=ktroot/BRIDGE_PATH
    pysrc=pypath.read_text(encoding="utf-8");bridge=bridgepath.read_text(encoding="utf-8")
    pyblob=blob(pyroot,PY_PATH);bridgeblob=blob(ktroot,BRIDGE_PATH)
    require(pyblob==EXPECTED_PY_BLOB,"Python REF-41 blob changed")
    require(bridgeblob==EXPECTED_BRIDGE_BLOB,"Kotlin bridge blob changed")
    ktfiles=sorted((ktroot/"src/main/kotlin/pastafari").rglob("*.kt"))+[bridgepath]
    require(len(ktfiles)==64,"Kotlin production source closure count changed")
    ktpaths=[p.relative_to(ktroot).as_posix() for p in ktfiles]
    ktblobs={p:blob(ktroot,p) for p in ktpaths}
    require(len(set(ktblobs.values()))==64,"Kotlin closure contains duplicate Git blobs")
    shared=sorted(set(ktblobs.values()) & {pyblob})
    require(not shared,"Python REF-41 shares a source blob with Kotlin production")
    py_tree=ast.parse(pysrc,filename=PY_PATH)
    py_imports=set()
    for n in ast.walk(py_tree):
        if isinstance(n,ast.Import):
            py_imports.update(a.name.split(".")[0] for a in n.names)
        elif isinstance(n,ast.ImportFrom) and n.module:
            py_imports.add(n.module.split(".")[0])
    allowed={"__future__","dataclasses","functools","math","pathlib","typing"}
    require(py_imports==allowed,"Python reference import closure changed: "+repr(sorted(py_imports)))
    kt_imports=set();forbidden_imports=[]
    for p in ktfiles:
        src=p.read_text(encoding="utf-8")
        for name in re.findall(r"(?m)^\s*import\s+([^\s]+)",src):
            name=name.removesuffix(".*");root=name.split(".")[0]
            kt_imports.add(root)
            if re.search(r"(?:python|normative_reference|REF-41)",name,re.I):forbidden_imports.append((p.name,name))
    require(not forbidden_imports,"Kotlin source imports Python/reference implementation")
    names={n:eval_names(assign(py_tree,n),{}) for n in ("WHEAT","BARLEY","SALT","BITTER","RED")}
    hidden=ast.literal_eval(assign(py_tree,"HIDDEN_COEFF"))
    hidden_expected=(None,)+tuple((2*k+1,3*k+1,4*k+2,4*k+4) for k in range(1,8))
    require(hidden==hidden_expected,"Python hidden-coefficient table no longer matches derived progression")
    hidden_grind=eval_names(assign(py_tree,"HIDDEN_GRIND_STONE"),names)
    visible=eval_names(assign(py_tree,"VISIBLE_GRINDS"),names)
    bowl_primes=ast.literal_eval(assign(py_tree,"BOWL_PRIME"))
    bowl_stir=eval_names(assign(py_tree,"BOWL_STIR_STONE_BY_POSITION"),names)
    sauce=(ktroot/"src/main/kotlin/pastafari/ProductionSauceEngine.kt").read_text(encoding="utf-8")
    gate=(ktroot/"src/main/kotlin/pastafari/ProductionGateYear5000Engine.kt").read_text(encoding="utf-8")
    cutlet=(ktroot/"src/main/kotlin/pastafari/ProductionCutletStructureEngine.kt").read_text(encoding="utf-8")
    months=(ktroot/"src/main/kotlin/pastafari/ProductionMonthStructureEngine.kt").read_text(encoding="utf-8")
    navigator=(ktroot/"src/main/kotlin/pastafari/ProductionYearNavigator.kt").read_text(encoding="utf-8")
    exactint=(ktroot/"src/main/kotlin/pastafari/ExactInt.kt").read_text(encoding="utf-8")
    primes_match=re.search(r"primeSequence\s*=\s*intArrayOf\((.*?)\)",sauce,re.S)
    bowl_match=re.search(r"bowlSeedPrimes\s*=\s*intArrayOf\((.*?)\)",sauce,re.S)
    require(primes_match and bowl_match,"Kotlin sauce sequence declarations missing")
    primes=tuple(map(int,re.findall(r"\d+",primes_match.group(1))))
    kotlin_bowls=tuple(map(int,re.findall(r"\d+",bowl_match.group(1))))
    visible_expected=tuple(tuple(primes[i:i+4])+(i%5,) for i in range(11))
    require(visible==visible_expected,"Python visible grind table differs from Kotlin prime/stones progression")
    require(hidden_grind==tuple(i%5 for i in range(7)),"Python hidden grind stone cycle changed")
    require(bowl_primes==kotlin_bowls[1:],"Python/Kotlin bowl seed primes differ")
    require(bowl_stir==tuple(i%5 for i in range(6)),"Python bowl stir stone cycle changed")
    for fragment in ("m.target.multiplyByInt(2*k+1)","m.distance.multiplyByInt(3*k+1)",
        "m.connection.multiplyByInt(4*k+2)","m.direction.multiplyByInt(4*k+4)",
        "stones[i][grind%5]","stones[i][position%5]",
        "saved(total+149L*ExactInt.of(round.toLong()))"):
        require(fragment in sauce,"Kotlin sauce fingerprint missing: "+fragment)
    py_constants={n:eval_names(assign(py_tree,n),{}) for n in
        ("M","FOUNDATION_DAY","GATE_GAP_MIN","GATE_GAP_MAX","YEAR_MIN_DAYS","YEAR_MAX_DAYS",
         "MIN_GATE_GAPS_PER_YEAR","MIN_CUTLETS","MAX_CUTLETS","MIN_MONTHS","MAX_MONTHS",
         "MIN_MONTH_DAYS","MAX_MONTH_DAYS")}
    require(py_constants["M"]==2**127-1,"Python modulus changed")
    require(str(py_constants["M"]) in sauce,"Kotlin modulus differs")
    require(py_constants["FOUNDATION_DAY"]==-15055671 and "ExactInt.of(-15055671L)" in bridge,
      "foundation coordinate differs")
    require((py_constants["GATE_GAP_MIN"],py_constants["GATE_GAP_MAX"])==(42,963) and "chosen in 42..963" in gate,
      "gate gap bounds differ")
    require((py_constants["YEAR_MIN_DAYS"],py_constants["YEAR_MAX_DAYS"])==(252,5778) and
      "ExactInt.of(252L)" in gate and "ExactInt.of(5778L)" in gate and
      "minLength = ExactInt.of(252L)" in navigator and "maxLength = ExactInt.of(5778L)" in navigator,
      "year-length bounds differ")
    require((py_constants["MIN_GATE_GAPS_PER_YEAR"],py_constants["MIN_CUTLETS"],py_constants["MAX_CUTLETS"])==(6,6,17)
      and "valid=(6..17)" in cutlet,"cutlet/gate-count bounds differ")
    require((py_constants["MIN_MONTHS"],py_constants["MAX_MONTHS"],py_constants["MIN_MONTH_DAYS"],py_constants["MAX_MONTH_DAYS"])==(3,47,4,123)
      and "minMonths=(total+122)/123" in months and "maxMonths=minOf(47,total/4)" in months
      and "lengths.all { it in 4..123 }" in months,"month bounds differ")
    require("def day_count(day: int)" in pysrc and "2 * (day - FOUNDATION_DAY) + 1" in pysrc and
      "2 * (FOUNDATION_DAY - day)" in pysrc and "day > foundation -> (day - foundation).multiplyByInt(2) + 1L" in sauce and
      "(foundation - day).multiplyByInt(2)" in sauce,"day-axis transform fingerprints differ")
    require("abs(target_day - calculation_day) + 1" in pysrc and
      "(targetDay-calculationDay).abs()+1L" in sauce,"distance transform fingerprints differ")
    py_names=("FROZEN_CUTLET_NAMES" in pysrc and "FROZEN_MONTH_NAMES" in pysrc and
      "cutlet_name: str" in pysrc and "month_name: str" in pysrc)
    bridge_numeric=("cutlet.canonicalIndex.toString()" in bridge and "monthIndex.toString()" in bridge)
    bridge_no_catalog="SourceLanguageCatalog" not in bridge
    require(py_names and bridge_numeric and bridge_no_catalog,"name-output boundary changed")
    axis_comment_jdn="JDN" in bridge
    axis_offset_present="1721425" in bridge
    require(axis_comment_jdn and not axis_offset_present and "ExactInt.parse(fields[0])" in bridge,
      "bridge input-axis review changed")
    keypaths=[BRIDGE_PATH,"src/main/kotlin/pastafari/ProductionSauceEngine.kt",
      "src/main/kotlin/pastafari/ProductionGateYear5000Engine.kt",
      "src/main/kotlin/pastafari/ProductionCutletStructureEngine.kt",
      "src/main/kotlin/pastafari/ProductionMonthStructureEngine.kt",
      "src/main/kotlin/pastafari/ProductionMonthWeavingEngine.kt",
      "src/main/kotlin/pastafari/ProductionYearNavigator.kt","src/main/kotlin/pastafari/ExactInt.kt"]
    file_records=[]
    for p in ktpaths:
        q=ktroot/p
        file_records.append({"path":p,"git_blob_sha1":ktblobs[p],"sha256":sha(q.read_bytes()),"bytes":q.stat().st_size})
    total_bytes=sum(x["bytes"] for x in file_records)
    require(total_bytes==274181,"Kotlin source closure byte count changed")
    require(pypath.stat().st_size==39749,"Python reference byte count changed")
    result={
      "schema":"PILOT_SOURCE_SEPARATION_V300/1",
      "python_reference":{"commit":PY_COMMIT,"path":PY_PATH,"git_blob_sha1":pyblob,
        "sha256":sha(pypath.read_bytes()),"bytes":pypath.stat().st_size,"imports":sorted(py_imports),
        "name_result":"DateResult includes frozen Turkish cutlet/month names"},
      "kotlin_production":{"commit":KT_COMMIT,"bridge_path":BRIDGE_PATH,"bridge_blob_sha1":bridgeblob,
        "source_file_count":len(file_records),"source_bytes":total_bytes,
        "imports_roots":sorted(kt_imports),"source_files":file_records,
        "bridge_result":"seven numeric fields; canonical cutlet/month indices; no language-name lookup"},
      "source_separation":{"python_blob_shared_with_kotlin":False,"shared_blob_count":0,
        "python_imports_production_package":False,"kotlin_imports_python_reference":False,
        "verdict":"DISTINCT_SOURCE_CLOSURES"},
      "mathematical_fingerprints":{"same_modulus":True,"same_foundation_day":True,
        "same_gate_gap_bounds":True,"same_year_length_bounds":True,"same_cutlet_bounds":True,
        "same_month_bounds":True,"hidden_coefficients_match":True,"visible_grinds_match":True,
        "bowl_seed_primes_match":True,"stone_cycles_match":True,"day_axis_transform_match":True,
        "distance_transform_match":True,"verdict":"COMMON_CANONICAL_MATHEMATICAL_MODEL"},
      "coordinate_note":{"bridge_comment_calls_inputs_JDN":axis_comment_jdn,
        "bridge_applies_JDN_offset":axis_offset_present,
        "implementation_parses_signed_engine_day_directly":True,
        "verdict":"COMMENT_LABEL_MISMATCH_REQUIRES_DOCUMENTATION_CORRECTION"},
      "name_boundary":{"python_reference_embeds_turkish_names":py_names,
        "kotlin_production_bridge_emits_numeric_indices":bridge_numeric,
        "kotlin_production_bridge_calls_language_catalog":not bridge_no_catalog,
        "v299_kotlin_catalog_renderer_is_separate_from_F":True},
      "decision":{"source_implementation_separation":"SUPPORTED",
        "algorithmic_independence":"UNPROVEN",
        "independent_engine_credit":0,
        "whole_year_credit":0,"native_date_calls":0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH":True,
        "not_a_native_run":True,"not_a_soak_acceptance":True}
    }
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"source-independence-v300.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result
if __name__=="__main__":
    r=run_audit()
    print(json.dumps({k:v for k,v in r.items() if k!="kotlin_production"},ensure_ascii=False,indent=2))
