#!/usr/bin/env python3
"""Статична перевірка ізольованого коміту інтеграції плетіння Chapel із відмовою за відсутності доказів."""
import hashlib, json, os, subprocess
from pathlib import Path
BASE="1d92348a0037ff40ae2235de1133058051c50c81"
REF_SRC="ef4b2f2617cf9d4502c887ab3d3874dfc41ac9f2"
EXPECTED={
".github/workflows/canonical-names-lock.yml","research/WEAVING_PRODUCTION_INTEGRATION_GATE.md",
"src/NormativeOracle.chpl","test/run_checked_resource_gate.py","test/run_year_boundary_probe.sh",
"test/weaving_production_integration_evidence.py","test/weaving_production_reference.json",
"test/weaving_production_static_gate.py","test/year_boundary_probe.chpl"}


def git(*args): return subprocess.check_output(["git",*args],text=True).strip()
def need(ok,msg):
    if not ok: raise SystemExit("WEAVING_PRODUCTION_STATIC_FAIL="+msg)
def block(text,marker):
    start=text.index(marker); opening=text.index("{",start); depth=0
    for i in range(opening,len(text)):
        if text[i]=="{": depth+=1
        elif text[i]=="}":
            depth-=1
            if depth==0: return text[start:i+1]
    raise ValueError("Незакритий блок "+marker)


def main():
    head=git("rev-parse","HEAD"); parent=git("rev-parse","HEAD^"); parent2=git("rev-parse","HEAD~2")
    need(parent==BASE,"Точний батьківський коміт")
    need(parent2==REF_SRC,"Походження еталона")
    need(not git("status","--porcelain"),"Робоче дерево містить незбережені зміни")
    branch=os.environ.get("GITHUB_REF","")
    need(not branch or branch=="refs/heads/Chapel+Українська-мова","Хибна гілка")
    changed=set(git("diff","--name-only",BASE,head).splitlines())
    need(changed==EXPECTED,"Змінені шляхи "+repr(sorted(changed^EXPECTED)))
    need(not git("diff","--check",BASE,head),"Помилки пробільних символів")
    base=git("show",BASE+":src/NormativeOracle.chpl")
    refsrc=git("show",REF_SRC+":src/NormativeOracle.chpl")
    need(base==refsrc,"Змінилася база актуального джерела")
    src=Path("src/NormativeOracle.chpl").read_text(encoding="utf-8")
    need(block(base,"  record SparseWeavingCounter {")==block(src,"  record SparseWeavingCounter {"),"Змінено API лічильника")
    select=src[src.index("  proc chooseMonthWeavingEvidence("):src.index("\n  proc chooseMonthWeaving(",src.index("  proc chooseMonthWeavingEvidence("))]
    wrapper=src[src.index("  proc chooseMonthWeaving("):src.index("\n  proc chooseMonthNameIndices(",src.index("  proc chooseMonthWeaving("))]
    need(select.count("sparseWeavingSetup(")==1 and select.count("sparseWeavingUnrankFromState(")==1,"Одноразова підготовка та відновлення за рангом")
    need("chooseRank(stream,root)" in select and "rank1 < 1 || rank1 > root" in select,"Семантика рангу")
    need("writeln(" not in select,"Налагоджувальний вивід у виробничому коді")
    need("chooseMonthWeavingEvidence" in wrapper and "sparseWeavingSetup(" not in wrapper,"Обгортка не використовує спільний маршрут")
    need(src.count("proc sparseWeavingForward(")==1 and src.count("sparseWeavingForward(")==4,"Три місця виклику прямого переходу")
    need(src.count("proc sparseWeavingTransposeWindowed(")==1 and src.count("sparseWeavingTransposeWindowed(")==2,"Одне місце виклику транспонування")
    need(src.count("sparseWeavingTransfer(")==3 and src.count("sparseWeavingTranspose(")==1,"Збереження запасного маршруту")
    for marker in ("ADAPTER_ROOT","ADAPTER_RANK1","ADAPTER_WORD","adapterCsv"): need(marker not in src,"Дослідницький маркер потрапив у виробничий код")
    probe=Path("test/year_boundary_probe.chpl").read_text(encoding="utf-8")
    for marker in ("sparseWeavingTransposeWindowed(packed,n,k,spec)","sparseWeavingForwardSingleton(packed,n,k,spec)","sparseWeavingForwardWindowed(packed,n,k,spec)","chooseMonthWeavingEvidence(r, structure.monthLengths)","YEAR_BOUNDARY_WEAVING_WORD="): need(marker in probe,"Спостерігач перевірки "+marker)
    runner=Path("test/run_year_boundary_probe.sh").read_text(encoding="utf-8")
    for marker in ("run_checked_resource_gate.py","--researchOnly=true","--structureOnly=true","weaving_production_integration_evidence.py","524288","240"): need(marker in runner,"Обов’язкова умова запуску "+marker)
    workflow=Path(".github/workflows/canonical-names-lock.yml").read_text(encoding="utf-8")
    need("fetch-depth: 0" in workflow and "python3 test/weaving_production_static_gate.py" in workflow,"Статична перевірка робочого процесу")
    fixture=json.loads(Path("test/weaving_production_reference.json").read_text(encoding="utf-8"))
    need(fixture["reference_source_sha"]==parent2,"Джерело контрольних даних")
    digest=hashlib.sha256(src.encode("utf-8")).hexdigest()
    print("WEAVING_PRODUCTION_STATIC_PARENT="+parent)
    print("WEAVING_PRODUCTION_STATIC_HEAD="+head)
    print("WEAVING_PRODUCTION_SOURCE_SHA256="+digest)
    print("WEAVING_PRODUCTION_STATIC_CHANGED_PATHS="+str(len(changed)))
    print("WEAVING_PRODUCTION_STATIC_RESULT=PASS")
    return 0


if __name__=="__main__": raise SystemExit(main())
