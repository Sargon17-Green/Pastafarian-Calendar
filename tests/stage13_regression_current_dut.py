#!/usr/bin/env python3
"""Regresiones dirigidas sobre el DUT de PATCH06; sin alterar anclas históricas."""
import hashlib, json, pathlib, subprocess, sys
import stage03_patch01_save as s
import stage04_discovery02_day_tag as d
import stage07_patch03_distance as c
from stage02_reconstructed_save_four import run

ROOT = pathlib.Path(__file__).resolve().parents[1]
DUT = ROOT / "src/calendar_production.wat"
PIN = "c24c36b5a02e7d17e58ad943737d7d56c057e516"
PINS = {
    "stage02_reconstructed_save_four.py": "42b77eba7bf37b9f07fb0b4bc3ab95b49bcc7627",
    "stage03_patch01_save.py": "3cd00d2f42c2e3acc77220f3f73eda83353c703a",
    "stage04_discovery02_day_tag.py": "d477db815b50fda24b28ba3a2d4a5dabb799f526",
    "stage05_patch02_day_tag.py": "cbc3474983598e471acfc5d05fe6eed30e3f84b2",
    "stage07_patch03_distance.py": "a25ed7c5b5e0c97ef56e1dab3c8069910bf2815d",
}
def blob(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode()+raw).hexdigest()

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    raw = DUT.read_bytes()
    assert blob(raw) == PIN
    for name, pin in PINS.items():
        assert blob((ROOT/"tests"/name).read_bytes()) == pin, name
    source = raw.decode()
    probes, expected = [], {}
    M = s.M
    for name, x in {"m":M,"2m":2*M,"3m":3*M,"m_plus_1":M+1,"one":1,"m_minus_1":M-1,"2m_plus_1":2*M+1}.items():
        norm = 1+(x-1)%M
        for kind, callee, value in (("legacy","oldRemainder",x%M),("actual","save_big",norm)):
            key = "r01_"+kind+"_"+name
            probes.append(s.probe(key,x,norm,callee))
            expected[key+"_predicate"] = int(value==norm)
            expected[key+"_length"] = len(s.limbs(value))
    F = d.F
    pairs = [("before2",F-2,F-1),("before_reverse",F-1,F-2),("foundation",F,F),
             ("forward",F+1,F+2),("cross",F-1,F+1),("min_max",-(1<<63),(1<<63)-1),("min_control",-(1<<63),F-1)]
    for name, a, b in pairs:
        for i, day in enumerate((a,b)):
            for kind, callee, value in (("legacy","oldDayTag",d.legacy(day)),("actual","day_count_wide",d.norm(day))):
                key = f"r02_{name}_{i}_{kind}"
                checks = [f"(i32.eq (i32.load offset={4*j} (call $count (i32.const 1))) (i32.const {v}))"
                          for j,v in enumerate([len(d.limbs(value))]+d.limbs(value))]
                predicate=checks[0]
                for q in checks[1:]: predicate=f"(i32.and {predicate} {q})"
                probes.append(f'  (func (export "{key}") (result i32) (call $init_m) (call ${callee} (call $w_from_i64 (i64.const {day})) (call $w_from_i64 (i64.const {F})) (call $count (i32.const 1))) {predicate})')
                expected[key]=1
    pairs3=[("before_adj",F-2,F-1),("before_rev",F-1,F-2),("after_adj",F+1,F+2),("equal",F,F),
            ("before_gap",F-3,F-1),("after_gap",F+1,F+4),("cross",F-1,F+1),("cross_rev",F+1,F-1),
            ("extreme",-(1<<63),(1<<63)-1),("min_before",-(1<<63),F-1)]
    for name,a,b in pairs3:
        key="r03_"+name
        n,o=c.normative(a,b),c.legacy(a,b)
        probes += [c.legacy_prepare(key,a,b),c.patched_prepare(key,a,b)]
        for mode, prep, values, want in (("legacy_normative","legacy",n,int(n==o)),("legacy_exact","legacy",o,1),
                                           ("actual_normative","patched",n,1),("actual_legacy","patched",o,int(n==o))):
            export=key+"_"+mode
            probes.append(f'  (func (export "{export}") (result i32) (call ${key}_{prep}_prepare) {c.predicate(values)})')
            expected[export]=want
    assert len(expected)==96
    extra="\n"+"\n".join(probes)+"\n"
    trimmed=source.rstrip()
    assert trimmed.endswith(")")
    overlay=trimmed[:-1]+extra+")"+source[len(trimmed):]
    assert overlay.replace(extra+")",")",1)==source
    (out/"source.wat").write_bytes(raw)
    (out/"probe.wat").write_text(overlay,encoding="utf-8")
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n")
    wasm=out/"probe.wasm"
    run(["wat2wasm",str(out/"probe.wat"),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")
    observed={k:run(["wasmkit","run",str(wasm),k],out,k,v) for k,v in expected.items()}
    assert observed==expected and DUT.read_bytes()==raw
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    rows=[json.loads(x) for x in (out/"cases.jsonl").read_text().splitlines()]
    assert len(rows)==98 and all(x["passed"] and x["rc"]==0 for x in rows)
    (out/"summary.json").write_text(json.dumps(dict(clasificacion="REGRESION_DUT_ACTUAL",blob=PIN,sha256=hashlib.sha256(raw).hexdigest(),resultados=96,comandos=98,save=28,etiquetas=28,distancia=40,observado=observed),indent=2)+"\n")
    print("REGRESION_DUT_ACTUAL_PASS",flush=True)

if __name__=="__main__":
    assert len(sys.argv)==2 and __debug__
    main(pathlib.Path(sys.argv[1]).resolve())
