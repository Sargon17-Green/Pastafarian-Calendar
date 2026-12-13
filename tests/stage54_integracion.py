#!/usr/bin/env python3
"""Etapa 54. Recorrido público del módulo exacto y regresiones del mismo objeto."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import stage53_patch26 as anterior
from stage53_patch26 import q, p, d, NEW

BASE="d1586a07c749a3e799af43d5701336276c367362"
PIN="e32aac476c91a8f1bc40ac21888e448eaf0fc23e"
PINS={**anterior.PINS,
      "tests/stage53_patch26.py":"38e5b834126c0db0b0367f8745ab1d5ac579028b",
      "artifacts/stage53-patch26-acceptance-20261213.md":"57c2f69d1cfb991aeae065e559c245614ab4c887",
      "tests/run_stage02_production_entrypoint.py":"78a66b061d16aa492f48e7e2e42d560be0d13f3d",
      "tests/stage02_production_entrypoint.mjs":"b29d4ab78d629944b2bb5c335ab824cb12a7cf30",
      "tests/run_stage02_b06_boundary_qa.py":"d544991e0d82a8d72d4f9108510bb07dee507456",
      "tests/stage02_b06_boundary_oracle.py":"429b0ff4799004c445e723c8131fcd4597989da8",
      "tests/stage02_calendar_weave_independent_oracle.py":"5793a3a9e310f6515d33fd86362324ba0f577a34",
      "tests/run_stage02_b03_callsite_qa.py":"2a0df9cf48a6ab0e7203af141798c298f4fc5648",
      "tests/run_stage02_b03_alias_safe_qa.py":"9c68e2a1e51f2eec01a9106803c50084c7a0849a",
}


def camino(source):
    limpio=re.sub(r";;[^\n]*","",source)
    assert '(import ' not in limpio and '(memory (export "memory") 1024 12288)' in limpio
    assert '(func (export "calendar_date")' in limpio
    bloques=re.split(r"(?m)^  \(func ",limpio)[1:]
    rutas={}
    for f in bloques:
        nombre=f.split()[0][1:] if f.startswith("$") else f.split('"')[1]
        assert nombre not in rutas
        rutas[nombre]=set(re.findall(r"\(call \$([\w]+)",f))
    visitados=set()
    cola=["calendar_date"]
    while cola:
        x=cola.pop()
        if x not in visitados:
            visitados.add(x)
            cola.extend(rutas[x])
    exigidos="""calendarDateSpaghetti sauceWithScars gestorPiedras work_counts_wide
        oldRemainder oldDayTag oldDistance mutateStonesWrong patch_stones build_hidden
        prior legacyPrior hidden_patch adaptarGota build_visible apply_drops order_from_drop
        oldPermutationUnrank0 installOrderAliases beginShadowBowls legacyStirOne pendingComplete
        tryOrderAt46Latch post_stir12 next46 ask s_choose_short wideDetour puertaConCache
        oldGateQuestionDay rejectYearAfterLegacy patchOpeningRuns year5000_wide ignoreJumpEstimate
        find_target_year_wide previous_year_wide next_year_wide oldCacheGet cacheGetWithActionGuard
        cachePutWithGuard oldStructureSauce structureSaucePatch legacyPositiveCompositions
        s_fi_cutlet_suffix_count namesAfterComparison legacyNameRowWithRepeats VirtualLegacyListCount
        VirtualLegacyListItemAt1 legacyChooseEachDaySeparately weavingPatch s_wp_build s_wf_unrank3
        oldContiguousMonthDayGuess resolve_year_structure_wide validarNombres comprobarParticion
        reservarPaso recuperarPaso s_validate_structure""".split()
    assert not set(exigidos)-visitados,sorted(set(exigidos)-visitados)
    return dict(alcanzables=sorted(visitados),requeridas=exigidos)

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    for path,h in PINS.items():
        q.check(q.ROOT,path,h,BASE)
    run=q.locks(out,BASE)
    old=subprocess.check_output(["git","show",BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    raw=(q.ROOT/q.SRC).read_bytes()
    assert q.blob(old)==PIN and raw==old
    assert q.git("rev-parse",BASE+":"+q.SRC)==PIN
    assert q.git("rev-parse","HEAD:"+q.SRC)==q.blob(raw)==PIN
    (out/"camino.json").write_text(json.dumps(camino(raw.decode()),indent=2)+"\n")
    # La interfaz pública se ensaya en un proceso independiente con sus límites históricos.
    publica=out/"publica"
    subprocess.run([sys.executable,"-B","tests/stage54_cierre.py",str(publica)],
                   check=True,cwd=q.ROOT,timeout=405)
    recibo=json.loads((publica/"native-receipt.json").read_text())
    assert recibo["sha"]==os.environ["GITHUB_SHA"] and recibo["exit"]==0
    assert json.loads((publica/"build.json").read_text())["wat_sha256"]==hashlib.sha256(raw).hexdigest()
    assert not recibo["timed_out"] and not recibo["over_limit"]
    assert recibo["peak_sampled_rss_bytes"]<=1024**3
    assert json.loads((publica/"enumeracion.json").read_text())==dict(palabras=140,diferencias_subconjuntos=98)
    assert len((publica/"native.stdout.jsonl").read_text().splitlines())==6
    fixed=(q.ROOT/d.FIX).read_bytes()
    # Se conserva el arnés anterior sin alterar su anclaje de origen.
    previous=d.BACK
    try:
        d.BACK=NEW
        wat,want=d.prepare(raw.decode())
    finally:
        d.BACK=previous
    (out/"base.wat").write_bytes(old)
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(wat,encoding="utf-8")
    (out/"matriz26.json").write_bytes(fixed)
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for name in ("dut","sonda"):
        run("compilar-"+name,["wat2wasm",str(out/(name+".wat")),"-o",str(out/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(out/(name+".wasm"))])
    for name,values in want.items():
        run(name,["wasmkit","run",str(out/"sonda.wasm"),name],values)
    # Repetir regresiones solo porque cambió el blob del motor.
    reg=out/"parche25"
    reg.mkdir()
    run.__globals__["OUT"]=reg
    pre25=subprocess.check_output(["git","show",p.BASE+":"+q.SRC],cwd=q.ROOT,timeout=30)
    f25=(q.ROOT/p.d.FIX).read_bytes()
    fixtures=json.loads(f25)
    normal,traced,expected=p.prepare(pre25.decode(),raw.decode(),fixtures)
    (reg/"matriz25.json").write_bytes(f25)
    (reg/"esperado.json").write_text(json.dumps(expected,indent=2)+"\n")
    for name,text in [("sonda",normal),("traza",traced)]:
        (reg/(name+".wat")).write_text(text,encoding="utf-8")
        run("compilar-"+name,["wat2wasm",str(reg/(name+".wat")),"-o",str(reg/(name+".wasm"))])
        run("validar-"+name,["wasm-validate",str(reg/(name+".wasm"))])
    for name,values in expected.items():
        run(name,["wasmkit","run",str(reg/"sonda.wasm"),name],values)
        run("traza_"+name,["wasmkit","run",str(reg/"traza.wasm"),name],values)
    reg24=out/"regresion24"
    reg24.mkdir()
    run.__globals__["OUT"]=reg24
    previous=p.d.p.d.probe(reg24,raw,False,run)
    p.d.p.regress(reg24,raw.decode(),run)
    run.__globals__["OUT"]=out
    assert (q.ROOT/q.SRC).read_bytes()==raw and not q.git("status","--porcelain")
    rows=d.matrix()["objetivos"]
    summary=dict(etapa=54,consultas_publicas=5,head=os.environ["GITHUB_SHA"],base=BASE,blob=PIN,
                 sha256=hashlib.sha256(raw).hexdigest(),casos=len(rows),
                 divergencias_reconstruidas=sum(r["real"]!=r["legacy"] for r in rows),
                 campos=5,fuentes=56,registros=56,objetivos25=sum(len(f["expected"]) for f in fixtures),
                 grupos25=len(expected),regresion24=previous,native="PASS",aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)

if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
