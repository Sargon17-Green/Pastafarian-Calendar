#!/usr/bin/env python3
"""Перевірка виробничого вибору за зафіксованими незалежними доказами рангу й GMP."""
import argparse, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
sys.set_int_max_str_digits(10000)
KEYS=("YEAR_BOUNDARY_STRUCTURE_RESULT","YEAR_BOUNDARY_PROBE_FAILURES",
"YEAR_BOUNDARY_CALENDAR_DATE_COMPARISONS","YEAR_BOUNDARY_CALENDAR_DATE_FULL_BUILD_CALLS",
"YEAR_BOUNDARY_CALENDAR_DATE_REUSED_STRUCTURE_CALLS","YEAR_BOUNDARY_WEAVING_ROOT",
"YEAR_BOUNDARY_WEAVING_RANK1","YEAR_BOUNDARY_WEAVING_LENGTHS","YEAR_BOUNDARY_WEAVING_WORD",
"YEAR_BOUNDARY_WEAVING_TERMINAL_RESIDUAL","YEAR_BOUNDARY_WEAVING_TERMINAL_TOTAL")


def need(ok,msg):
    if not ok: raise SystemExit("WEAVING_PRODUCTION_EVIDENCE_FAIL="+msg)


def read_markers(path):
    got={}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k,v=line.split("=",1)
            if k in KEYS: got.setdefault(k,[]).append(v)
    for k in KEYS: need(len(got.get(k,[]))==1,"Відсутній або повторений маркер "+k)
    return {k:v[0] for k,v in got.items()}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--structure-log",required=True,type=Path)
    p.add_argument("--reference-json",required=True,type=Path)
    p.add_argument("--source-sha",required=True)
    a=p.parse_args()
    head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    parent2=subprocess.check_output(["git","rev-parse","HEAD~2"],text=True).strip()
    need(a.source_sha==head,"Поточний SHA")
    ref=json.loads(a.reference_json.read_text(encoding="utf-8"))
    need(ref["schema"]==1 and ref["project_id"]=="PC-BRANCH-CHAPEL-UKRAINIAN","Ідентичність контрольних даних")
    need(ref["reference_source_sha"]==parent2,"Походження еталонного джерела")
    need(ref["root_bits"]==22470 and ref["root_sha256"]=="925c8a377ab6e61ed5d71f5ca7b7b5b184923308a0b7a27113bbd0085af0c5da","Еталон кореня")
    need(ref["selected_rank0_sha256"]=="8e0af63f025b7bd47520a13164a458484687e2c983137dfaec6546cb6e905c22","Еталон рангу")
    need(ref["selected_word_sha256"]=="7093c6c666dc19642d650fe7fd8a9bbe43cd12238ac4f563ebe668d370eacdda","Еталон слова")
    hist,fresh,bridge=ref["historical_selected_rank_artifact"],ref["source_fresh_selected_rank_artifact"],ref["source_fresh_rank_bridge_artifact"]
    need(hist["id"]==15265091052 and hist["zip_sha256"]=="7178d5d68bb3dcba8bd823d675aea463b7b9816f24dc199f21301e775cf626e3" and hist["independent_gmp_result"]=="PASS","Історичний артефакт")
    need(fresh["id"]==15856633465 and fresh["zip_sha256"]=="36d5b765feeb60ef5866c53d12fab3663b48bb2ffcf700c6090908324647e4b3" and fresh["source_sha"]==parent2 and fresh["independent_gmp_result"]=="PASS","Артефакт актуального джерела")
    need(bridge["id"]==15854629668 and bridge["zip_sha256"]=="65873e0b8de31e99a665825f5335979e543a875aa14ab9c0a1e165d536e67c8a" and bridge["source_sha"]==parent2 and bridge["proof"]=="NORMATIVE_SELECTION_EQUALS_INDEPENDENT_ARITHMETIC" and bridge["native_exit"]==0 and bridge["root_sha256"]==ref["root_sha256"] and bridge["selected_rank0_sha256"]==ref["selected_rank0_sha256"],"Узгодження рангу")
    need(hist["selected_rank0_sha256"]==fresh["selected_rank0_sha256"]==ref["selected_rank0_sha256"],"Розбіжність артефактів рангу")
    need(hist["selected_word_sha256"]==fresh["selected_word_sha256"]==ref["selected_word_sha256"],"Розбіжність артефактів слова")
    d=read_markers(a.structure_log)
    need(d["YEAR_BOUNDARY_STRUCTURE_RESULT"]=="PASS" and d["YEAR_BOUNDARY_PROBE_FAILURES"]=="0","Результат перевірки структури")
    need(d["YEAR_BOUNDARY_CALENDAR_DATE_COMPARISONS"]=="5" and d["YEAR_BOUNDARY_CALENDAR_DATE_FULL_BUILD_CALLS"]=="0" and d["YEAR_BOUNDARY_CALENDAR_DATE_REUSED_STRUCTURE_CALLS"]=="5","Розклад структури")
    lengths=tuple(map(int,d["YEAR_BOUNDARY_WEAVING_LENGTHS"].split(",")))
    need(lengths==tuple(ref["month_lengths"]) and len(lengths)==45 and sum(lengths)==4244,"довжини місяців")
    root=int(d["YEAR_BOUNDARY_WEAVING_ROOT"])
    need(root.bit_length()==ref["root_bits"],"Бітова довжина кореня")
    root_sha=hashlib.sha256(root.to_bytes((root.bit_length()+7)//8,"big")).hexdigest()
    need(root_sha==ref["root_sha256"],"SHA кореня")
    rank1=int(d["YEAR_BOUNDARY_WEAVING_RANK1"])
    need(1<=rank1<=root,"Межі rank1")
    rank0_sha=hashlib.sha256(str(rank1-1).encode("ascii")).hexdigest()
    need(rank0_sha==ref["selected_rank0_sha256"],"SHA вибраного rank0")
    raw=d["YEAR_BOUNDARY_WEAVING_WORD"]
    need(re.fullmatch(r"[1-9][0-9]*(,[1-9][0-9]*)*",raw) is not None,"Кодування слова")
    word=tuple(map(int,raw.split(",")))
    need(len(word)==4244 and Counter(word)==Counter({i+1:n for i,n in enumerate(lengths)}),"Кратності у слові")
    first,last=[],[]
    for sym in range(1,46):
        pos=[i for i,x in enumerate(word) if x==sym]
        need(bool(pos),"Відсутній символ "+str(sym)); first.append(pos[0]); last.append(pos[-1])
    need(all(first[i]<first[i+1] for i in range(44)),"Перші появи FIFO")
    need(all(last[i]<last[i+1] for i in range(44)),"Останні появи FIFO")
    word_sha=hashlib.sha256(raw.encode("ascii")).hexdigest()
    need(word_sha==ref["selected_word_sha256"],"SHA вибраного слова")
    need(d["YEAR_BOUNDARY_WEAVING_TERMINAL_RESIDUAL"]=="0" and d["YEAR_BOUNDARY_WEAVING_TERMINAL_TOTAL"]=="1","Кінцевий інваріант")
    print("WEAVING_PRODUCTION_REFERENCE_ARTIFACTS=HISTORICAL_AND_SOURCE_FRESH_REHASHED")
    print("WEAVING_PRODUCTION_ROOT_BITS=22470")
    print("WEAVING_PRODUCTION_ROOT_SHA256="+root_sha)
    print("WEAVING_PRODUCTION_RANK0_SHA256="+rank0_sha)
    print("WEAVING_PRODUCTION_WORD_SHA256="+word_sha)
    print("WEAVING_PRODUCTION_FIFO_POSITIONS=4244")
    print("WEAVING_PRODUCTION_SELECTION_EVIDENCE=PASS")
    print("WEAVING_PRODUCTION_STAGE6=NOT_CLAIMED")
    return 0


if __name__=="__main__": raise SystemExit(main())
