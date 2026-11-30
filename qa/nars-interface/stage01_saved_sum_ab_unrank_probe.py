#!/usr/bin/env python3
"""Focused Native NARS2000 A/B unrank probe. It never runs or accepts Stage1."""
from __future__ import annotations
import argparse, hashlib, json, pathlib
from lx_workspace_probe import make_canary
from stage01_authorized_source import SOURCE_COMMIT, HELPER_LINES, _codes, _nested_fx_expression, fx_definition_lines, load_locked_sources

ARTIFACT_RUN_ID=46506120904
ARTIFACT_ID=15420742148
ARTIFACT_ZIP_SHA256="d899451d6072ff1bace635f7b73d1747eb613f8598225f0e7e1ee0af554e0aae"
QA_COMMIT="07cfbd33ebbfe11b6337da6a29b17acc3905823f"
VALUES_SHA="9f4d160586b893b5efaa3221b0d85c202a36723b457824c9fb6f608b88002b57"
NATIVE_SHA="790fcd1162aa02d6accbc9fd85f678a64effdd0da491b65c813930e9b6061b42"
CANDIDATE_SHA="e296f71e04066261d83a7867469c94f35dd422dfa9d43394104148e339d37b04"
HEADER=f"APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE={SOURCE_COMMIT}|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|"
MARKER=f"APL_GERMAN_SAVED_SUM_AB_UNRANK_DIAGNOSTIC_V1|SOURCE={SOURCE_COMMIT}|INPUT_RUN={ARTIFACT_RUN_ID}|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STAGE01=NOT_ACCEPTED"
ORDER_B=[5,1,3,6,2,4]
ORDER=("RegularMod","Factorial","PermutationUnrank1")
LAYOUT={
 "RegularMod":(60,62,["z←d RegularMod x","  z←d|x"]),
 "Factorial":(157,162,["z←Factorial n;i","  z←1x","  :For i :In ⍳n","      z←z×i","  :EndFor"]),
 "PermutationUnrank1":(164,181,[
  "z←PermutationUnrank1 rank1;rank0;remaining;result;slots;block;q;chosen",
  "  :If (rank1<1)∨rank1>720","      ⎕ERROR 'Ein Permutationsrang muss zwischen eins und 720 liegen.'",
  "  :EndIf","  rank0←rank1-1","  remaining←⍳6","  result←⍬","  :While 0<⍴remaining",
  "      slots←⍴remaining","      block←Factorial (slots-1)","      q←⌊rank0÷block",
  "      rank0←block RegularMod rank0","      chosen←remaining[q+1]","      result←result,chosen",
  "      remaining←((q+1)≠⍳⍴remaining)/remaining","  :EndWhile","  z←result"])
}
WRITE_LINES=["z←QAS01Write value;unused","  unused←((,value),⎕UCS 10) ⎕NAPPEND QAS01Tie","  z←1"]
LOG_LINES=["z←label QAS01LogEC ec;status","  status←⊃ec[1]","  QAS01Write (label,'_EC=' , ⍕status)",
 "  QAS01Write (label,'_ET=' , ⍕⊃ec[2])","  :If status∊1 2",
 "      QAS01Write (label,'_PAYLOAD=' , ⍕⊃ec[3])","  :Else",
 "      QAS01Write (label,'_PAYLOAD=NOT_RETURNED')","  :EndIf","  z←1"]

def sha(raw:bytes)->str: return hashlib.sha256(raw).hexdigest()
def read_json(p:pathlib.Path)->dict: return json.loads(p.read_text(encoding="utf-8-sig"))
def manifest_hash(p:pathlib.Path,suffix:str)->str:
 hits=[]
 for line in p.read_text(encoding="utf-8-sig").splitlines():
  if "  " in line:
   h,n=line.split("  ",1)
   if n.replace("\\","/").endswith(suffix): hits.append(h.lower())
 if len(hits)!=1: raise ValueError("PRIOR_MANIFEST_ENTRY_NOT_UNIQUE:"+suffix)
 return hits[0]

def parse_values(raw:bytes)->dict:
 if sha(raw)!=VALUES_SHA: raise ValueError("SAVED_SUM_AB_VALUES_SHA_MISMATCH")
 lines=raw.decode("ascii").splitlines()
 if not lines or lines[0]!=HEADER: raise ValueError("SAVED_SUM_AB_V2_HEADER_MISMATCH")
 v={}
 for line in lines[1:]:
  if "=" not in line: raise ValueError("SAVED_SUM_AB_FIELD_INVALID")
  k,x=line.split("=",1)
  if k in v: raise ValueError("SAVED_SUM_AB_DUPLICATE_FIELD:"+k)
  v[k]=x.strip()
 required=("A_BOWLS_SHAPE","B_BOWLS_SHAPE","A_SAVED_SHAPE","B_SAVED_SHAPE","A_SAVED_CONTENT_SHAPE",
  "A_SAVED_VALUE","A_CONTENT_MATCH","B_SAVED_VALUE","B_SCALAR_MATCH","A_RANK_SHAPE",
  "A_RANK_CONTENT_SHAPE","A_RANK_VALUE","B_RANK_SHAPE","B_RANK_VALUE","A_UNRANK_STATUS","A_UNRANK_ET")
 if any(k not in v for k in required): raise ValueError("SAVED_SUM_AB_FIELDS_MISSING")
 if (v["A_BOWLS_SHAPE"],v["A_SAVED_SHAPE"],v["A_RANK_SHAPE"],v["B_SAVED_SHAPE"],v["B_RANK_SHAPE"])!=("","","","",""):
  raise ValueError("SAVED_SUM_AB_SCALAR_ENCLOSURE_MISMATCH")
 if v["B_BOWLS_SHAPE"]!="6" or v["A_SAVED_CONTENT_SHAPE"]!="6" or v["A_RANK_CONTENT_SHAPE"]!="6":
  raise ValueError("SAVED_SUM_AB_VECTOR_SHAPE_MISMATCH")
 if v["A_CONTENT_MATCH"]!="1" or v["B_SCALAR_MATCH"]!="1": raise ValueError("SAVED_SUM_AB_REFERENCE_MATCH_FAILED")
 if v["A_UNRANK_STATUS"]!="0" or v["A_UNRANK_ET"]!="0 0": raise ValueError("PRIOR_A_UNRANK_EC_MISMATCH")
 saved_a=[int(x) for x in v["A_SAVED_VALUE"].split()]
 rank_a=[int(x) for x in v["A_RANK_VALUE"].split()]
 saved_b=int(v["B_SAVED_VALUE"]); rank_b=int(v["B_RANK_VALUE"])
 if len(saved_a)!=6 or len(rank_a)!=6: raise ValueError("A_VECTOR_LENGTH_NOT_SIX")
 if rank_a!=[1+((x-1)%720) for x in saved_a] or rank_b!=1+((saved_b-1)%720):
  raise ValueError("SAVED_SUM_AB_RANK_FORMULA_MISMATCH")
 if rank_a!=[167,692,716,197,345,93] or rank_b!=491: raise ValueError("SAVED_SUM_AB_RANKS_CHANGED")
 return {"values":v,"rank_a":rank_a,"rank_b":rank_b,"saved_a":saved_a,"saved_b":saved_b}

def read_prior(root:pathlib.Path)->dict:
 e=root/"stage01_chunked_evidence"; mf=root/"stage01_chunked_evidence.sha256"
 vp=e/"suite_saved_sum_ab_values.txt"; np=e/"native_fx_progress.json"; cp=e/"progress_candidate.json"
 if not all(p.is_file() for p in (mf,vp,np,cp)): raise ValueError("PRIOR_NATIVE_ARTIFACT_FILE_MISSING")
 for suffix,digest in {
  "stage01_chunked_evidence/suite_saved_sum_ab_values.txt":VALUES_SHA,
  "stage01_chunked_evidence/native_fx_progress.json":NATIVE_SHA,
  "stage01_chunked_evidence/progress_candidate.json":CANDIDATE_SHA}.items():
  if manifest_hash(mf,suffix)!=digest: raise ValueError("PRIOR_NATIVE_MANIFEST_SHA_MISMATCH:"+suffix)
 n=read_json(np); c=read_json(cp)
 if (n.get("source_commit")!=SOURCE_COMMIT or n.get("qa_commit")!=QA_COMMIT or n.get("count")!=95
  or n.get("stage01")!="NOT_ACCEPTED" or n.get("last_contiguous_after")!=95
  or len(n.get("checkpoints",[]))!=23 or any(x.get("exact") is not True for x in n.get("checkpoints",[]))
  or n.get("suite_start_exact") is not True or n.get("suite_return_exact") is not False
  or n.get("suite_ec")!="0" or n.get("final_marker",{}).get("exact") is not False
  or "SAVED_SUM_AB_METADATA_CONTRACT_FAILED" not in n.get("errors",[])):
  raise ValueError("PRIOR_NATIVE_PROGRESS_CONTRACT_MISMATCH")
 if (c.get("source_commit")!=SOURCE_COMMIT or c.get("candidate_sha256")!=n.get("candidate_sha256")
  or c.get("function_count")!=95 or c.get("chunk_count")!=23 or c.get("saved_sum_ab_header")!=HEADER
  or c.get("saved_sum_ab_a_extraction")!="bowlsA←⊃args[1]"
  or c.get("saved_sum_ab_b_extraction")!="bowlsB←⊃⊃args[1]"
  or c.get("saved_sum_ab_diagnostic_only") is not True
  or c.get("saved_sum_ab_execution_scope")!="QAS01SavedSumABMain_OWN_VALUE_TIE"
  or len(c.get("saved_sum_ab_input_values",[]))!=6):
  raise ValueError("PRIOR_SAVED_SUM_AB_CANDIDATE_CONTRACT_MISMATCH")
 return {**parse_values(vp.read_bytes()),"native":n,"candidate":c}

def select_functions(loaded:dict)->dict:
 found={b["name"]:b for b in loaded["blocks"]}; out={}
 for name in ORDER:
  if name not in found: raise ValueError("LOCKED_FUNCTION_MISSING:"+name)
  b=found[name]; start,end,expected=LAYOUT[name]
  if b["path"]!="src/normative_oracle.apl" or b["start_line"]!=start or b["end_line"]!=end or fx_definition_lines(b)!=expected:
   raise ValueError("LOCKED_FUNCTION_ANCHOR_MISMATCH:"+name)
  out[name]=b
 return out

def probe_main(ra:list[int],rb:int)->list[str]:
 return [
  "z←QAS01UnrankProbeMain;aEC;bEC;rankA;rankB",
  "  ⎕IO←1 ⋄ ⎕CT←0",
  "  rankA←⊂"+" ".join(map(str,ra)),
  "  rankB←"+str(rb),
  "  QAS01Write 'A_RANK_SHAPE=' , ⍕⍴rankA",
  "  QAS01Write 'A_RANK_CONTENT_SHAPE=' , ⍕⍴⊃rankA",
  "  QAS01Write 'A_RANK_VALUE=' , ⍕rankA",
  "  QAS01Write 'B_RANK_SHAPE=' , ⍕⍴rankB",
  "  QAS01Write 'B_RANK_VALUE=' , ⍕rankB",
  "  aEC←⎕EC ⎕UCS "+_codes("QAS01OrderA←PermutationUnrank1 rankA"),
  "  bEC←⎕EC ⎕UCS "+_codes("QAS01OrderB←PermutationUnrank1 rankB"),
  "  QAS01LogEC 'A_UNRANK' aEC",
  "  QAS01LogEC 'B_UNRANK' bEC",
  "  :If (⊃aEC[1])∊1 2",
  "      QAS01Write 'A_ORDER_SHAPE=' , ⍕⍴QAS01OrderA",
  "      QAS01Write 'A_ORDER=' , ⍕QAS01OrderA",
  "  :Else",
  "      QAS01Write 'A_ORDER=NOT_RETURNED'",
  "  :EndIf",
  "  :If (⊃bEC[1])∊1 2",
  "      QAS01Write 'B_ORDER_SHAPE=' , ⍕⍴QAS01OrderB",
  "      QAS01Write 'B_ORDER=' , ⍕QAS01OrderB",
  "  :Else",
  "      QAS01Write 'B_ORDER=NOT_RETURNED'",
  "  :EndIf",
  "  z←1"
 ]

def build_candidate(raw_ws:bytes,artifact_root:pathlib.Path,repo_root:pathlib.Path,values_path:str,marker_path:str):
 prior=read_prior(artifact_root); loaded=load_locked_sources(repo_root); blocks=select_functions(loaded)
 main=probe_main(prior["rank_a"],prior["rank_b"])
 helper="⎕FX "+_nested_fx_expression(WRITE_LINES); logger="⎕FX "+_nested_fx_expression(LOG_LINES)
 fix_helper="⎕FX "+_nested_fx_expression(HELPER_LINES)
 main_source="(⎕UCS "+_codes("QAS01UnrankProbeMain")+") Stage01Fix "+_nested_fx_expression(main)
 parts=[
  "⎕IO←1 ⋄ ⎕CT←0",
  f"QAS01Tie←(⎕UCS {_codes(values_path)}) ⎕NCREATE 0",
  "QAS01WriteName←"+helper,
  "QAS01LogECName←"+logger,
  "QAS01Write 'WRITE_HELPER_FX=' , ⍕QAS01WriteName",
  "QAS01Write 'LOG_HELPER_FX=' , ⍕QAS01LogECName",
  "QAS01Write 'SOURCE_COMMIT="+SOURCE_COMMIT+"'",
  "QAS01Write 'INPUT_ARTIFACT_RUN_ID="+str(ARTIFACT_RUN_ID)+"'",
  "QAS01Write 'INPUT_ARTIFACT_ZIP_SHA256="+ARTIFACT_ZIP_SHA256+"'",
  "QAS01Write 'INPUT_VALUES_SHA256="+VALUES_SHA+"'",
  "QAS01Write 'STEP=BEFORE_STAGE01_FIX_COMPILE'",
  "QAS01Stage01FixCompileEC←⎕EC ⎕UCS "+_codes("QAS01Stage01FixName←"+fix_helper),
  "QAS01Write 'STEP=AFTER_STAGE01_FIX_COMPILE'",
  "QAS01LogEC 'STAGE01_FIX_HELPER_COMPILE' QAS01Stage01FixCompileEC",
  "Stage01FXCount←0",
  "QAS01Write 'STAGE01_FIX_HELPER=' , ⍕QAS01Stage01FixName",
  "QAS01RegularCompileEC←⎕EC ⎕UCS "+_codes("(⎕UCS "+_codes("RegularMod")+") Stage01Fix "+_nested_fx_expression(fx_definition_lines(blocks["RegularMod"]))),
  "QAS01LogEC 'REGULAR_MOD_COMPILE' QAS01RegularCompileEC",
  "QAS01FactorialCompileEC←⎕EC ⎕UCS "+_codes("(⎕UCS "+_codes("Factorial")+") Stage01Fix "+_nested_fx_expression(fx_definition_lines(blocks["Factorial"]))),
  "QAS01LogEC 'FACTORIAL_COMPILE' QAS01FactorialCompileEC",
  "QAS01UnrankCompileEC←⎕EC ⎕UCS "+_codes("(⎕UCS "+_codes("PermutationUnrank1")+") Stage01Fix "+_nested_fx_expression(fx_definition_lines(blocks["PermutationUnrank1"]))),
  "QAS01LogEC 'PERMUTATION_UNRANK1_COMPILE' QAS01UnrankCompileEC",
  "QAS01MainCompileEC←⎕EC ⎕UCS "+_codes(main_source),
  "QAS01LogEC 'MAIN_COMPILE' QAS01MainCompileEC",
  "QAS01MainCallEC←⎕EC ⎕UCS "+_codes("QAS01UnrankProbeMain"),
  "QAS01LogEC 'MAIN_CALL' QAS01MainCallEC"
 ]
 body=" ⋄ ".join(parts)
 top_level=("QAS01OuterEC←⎕EC ⎕UCS "+_codes(body)
  +" ⋄ QAS01Write 'OUTER_EC=' , ⍕⊃QAS01OuterEC[1]"
  +" ⋄ QAS01Write 'OUTER_ET=' , ⍕⊃QAS01OuterEC[2]"
  +" ⋄ QAS01Write 'OUTER_RESULT=' , ⍕QAS01OuterEC"
  +" ⋄ QAS01Write 'OUTER_EM=' , ⍕⎕EM"
  +f" ⋄ (⎕UCS {_codes(MARKER)}) ⎕NAPPEND ((⎕UCS {_codes(marker_path)}) ⎕NCREATE 0)")
 outer="⎕EC ⎕UCS "+_codes(top_level)
 base,meta=make_canary(raw_ws,marker_path,mode="display")
 serialized=outer.replace("⎕","{quad}").replace("⋄","{diamond}")
 if serialized.replace("{diamond}","⋄").replace("{quad}","⎕")!=outer or not serialized.isascii() or "'" in serialized or '"' in serialized:
  raise ValueError("LX_SERIALIZATION_CONTRACT_FAILED")
 gid=meta["lx_new_global"]; prefix=f":{gid}=V C "; bl=base.decode("cp1252").splitlines(keepends=True); cl=list(bl); hits=[]
 for i,line in enumerate(cl):
  if line.startswith(prefix):
   ending="\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
   cl[i]=f":{gid}=V C {len(outer)} 1 {len(outer)} '{serialized}'"+ending; hits.append(i)
 if len(hits)!=1: raise ValueError("LX_GLOBAL_NOT_UNIQUE")
 candidate="".join(cl).encode("cp1252"); reverse=list(cl); reverse[hits[0]]=bl[hits[0]]
 if "".join(reverse).encode("cp1252")!=base: raise ValueError("NONLOCAL_WORKSPACE_MUTATION")
 functions=[{"name":n,"path":blocks[n]["path"],"start_line":blocks[n]["start_line"],"end_line":blocks[n]["end_line"],
  "definition_sha256":sha("\n".join(fx_definition_lines(blocks[n])).encode())} for n in ORDER]
 receipt={
  "schema":"APL_GERMAN_SAVED_SUM_AB_UNRANK_CANDIDATE_V1","status":"GENERATED_NOT_NATIVE_VALIDATED",
  "native_executed":False,"stage01":"NOT_ACCEPTED","source_commit":SOURCE_COMMIT,
  "source_manifest_sha256":loaded["manifest"]["manifest_sha256"],"qa_commit":QA_COMMIT,
  "input_artifact_run_id":ARTIFACT_RUN_ID,"input_artifact_id":ARTIFACT_ID,"input_artifact_zip_sha256":ARTIFACT_ZIP_SHA256,
  "input_values_sha256":VALUES_SHA,"input_saved_sum_ab_header":HEADER,"rank_a":prior["rank_a"],"rank_a_shape":[],
  "rank_a_content_shape":[6],"rank_b":prior["rank_b"],"rank_b_shape":[],"expected_b_order":ORDER_B,
  "function_count":3,"function_names":list(ORDER),"functions":functions,"final_expression":"A_B_UNRANK_ONLY",
  "original_stage01_tests_executed":False,"original_stage01_acceptance_token_present":False,"production_source_modified":False,
  "values_path":values_path,"marker_path":marker_path,"marker_token":MARKER,
  "workspace_source_sha256":meta["input_sha256"],"candidate_sha256":sha(candidate),
  "outer_lx_sha256":sha(outer.encode()),"outer_lx_characters":len(outer),"serialized_workspace_characters":len(serialized),
  "lx_previous_global":meta["lx_previous_global"],"lx_new_global":gid
 }
 return candidate,receipt

def main():
 p=argparse.ArgumentParser()
 p.add_argument("--repo-root",type=pathlib.Path,required=True);p.add_argument("--source",type=pathlib.Path,required=True)
 p.add_argument("--artifact-root",type=pathlib.Path,required=True);p.add_argument("--candidate",type=pathlib.Path,required=True)
 p.add_argument("--receipt",type=pathlib.Path,required=True);p.add_argument("--values",required=True);p.add_argument("--marker",required=True)
 a=p.parse_args()
 candidate,receipt=build_candidate(a.source.read_bytes(),a.artifact_root.resolve(),a.repo_root.resolve(),a.values,a.marker)
 a.candidate.parent.mkdir(parents=True,exist_ok=True);a.receipt.parent.mkdir(parents=True,exist_ok=True)
 a.candidate.write_bytes(candidate);a.receipt.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print("SAVED_SUM_AB_UNRANK_CANDIDATE_ONLY "+receipt["candidate_sha256"]);print("STAGE01=NOT_ACCEPTED")

if __name__=="__main__": main()
