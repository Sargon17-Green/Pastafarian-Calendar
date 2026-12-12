#!/usr/bin/env python3
"""PATCH06: ruta visible delegada al legado, oculta intacta; regresión completa de gotas."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "50ea2bfd944b1f80ce43f3bf607d1d26bd812443"
OLD = "9e4de2af05f35edaf581aae1d77141c009cde6c0"
NEW = "c24c36b5a02e7d17e58ad943737d7d56c057e516"
SRC = "src/calendar_production.wat"
TEST12 = "tests/stage12_discovery06_prior.py"
TEST11 = "tests/stage11_patch05_hidden.py"
FIX12 = "artifacts/stage12-discovery06-expected-20261212.json"
FIX11 = "artifacts/stage10-discovery05-hidden-expected-20261208.json"
MATRIX = "artifacts/stage02-stage01-regression-matrix-20261206.json"
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()

def blob(b):
    return hashlib.sha1(("blob %d\0" % len(b)).encode() + b).hexdigest()

def load_qa(path, name):
    old_argv = sys.argv[:]
    try:
        sys.argv = [str(ROOT / path), str(OUT / name)]
        return runpy.run_path(str(ROOT / path), run_name=name)
    finally:
        sys.argv = old_argv

def append(source, functions):
    trimmed = source.rstrip()
    assert trimmed.endswith(")")
    suffix = "\n" + "\n".join(functions) + "\n"
    result = trimmed[:-1] + suffix + ")" + source[len(trimmed):]
    assert result.replace(suffix, "", 1) == source
    return result

def main():
    head = git("rev-parse","HEAD")
    assert head == os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REF"] == "refs/heads/WAT+Español"
    assert git("rev-parse","HEAD^") == BASE
    assert not git("status","--porcelain")
    pins = {
        TEST12: "1f34693e5afa3b37fe467875cb8990e469cd41c0",
        TEST11: "df7322746e6f98c6b4365f56b01f611cc02703fa",
        FIX12: "578203bc67a8172b5f3944a7238b63e90c09e398",
        FIX11: "666c3e89df4a4a310185e1bb103f9b71d39a1b7f",
        MATRIX: "0f2fcc3943827dfa7fed1137996fa1585f21e304",
        "artifacts/stage12-discovery06-acceptance-20261212.md": "e95dcba2670812d7782aca634cea2abf9062434f",
    }
    for p,h in pins.items():
        assert blob((ROOT/p).read_bytes()) == h and git("rev-parse",BASE+":"+p) == h,p
    q12 = load_qa(TEST12,"auxiliar_stage12")
    q11 = load_qa(TEST11,"auxiliar_stage11")
    for p,h in q12["LOCKS"].items():
        if p != SRC:
            assert blob((ROOT/p).read_bytes()) == h and git("rev-parse",BASE+":"+p) == h,p
    source = (ROOT/SRC).read_bytes()
    original = subprocess.check_output(["git","show",BASE+":"+SRC],cwd=ROOT)
    assert blob(source) == NEW and blob(original) == OLD
    text = source.decode("utf-8")
    legado = "  ;; PATCH06: conservar la lectura legacy directa, incluso su supuesto incorrecto.\n  (func $legacyPrior (param $i i32) (param $back i32) (result i32)\n    (call $drop (i32.sub (local.get $i) (local.get $back))))\n\n"
    nueva = "(then (call $legacyPrior (local.get $i) (local.get $back)))"
    anterior = "(then (call $drop (local.get $slot)))"
    assert text.count(legado) == text.count(nueva) == 1
    assert text.count("(call $legacyPrior ") == 1
    assert text.replace(legado,"",1).replace(nueva,anterior,1).encode("utf-8") == original

    # Puerta Stage01: las 112 referencias y los bytes permanecen exactos.
    matrix_bytes = (ROOT/MATRIX).read_bytes()
    matrix = json.loads(matrix_bytes)
    assert len(matrix["rows"]) == 56
    for row in matrix["rows"]:
        for p,h in ((row["source"],row["current_blob"]),(row["record"],row["record_blob"])):
            assert blob((ROOT/p).read_bytes()) == h and git("rev-parse","HEAD:"+p) == h,p

    fixture = json.loads((ROOT/FIX12).read_bytes())
    rows = fixture["filas"]
    assert [(r["i"],r["back"]) for r in rows] == [(i,b) for b in (1,3,7) for i in range(1,47)]
    for r in rows:
        s = r["i"]-r["back"]
        l = 25600+64*(s-1)
        p = l if s>=1 else 25472+64*s
        assert r["esperado"] == [l,1,100000+l,p,1,100000+p]
    groups = [rows[i:i+12] for i in range(0,len(rows),12)]
    # Se prueba el legado versionado real, no la reconstrucción de DISCOVERY06.
    sonda = q12["probe"](text,groups)
    reconstructed = '(func $qa06_legado (param $i i32) (param $back i32) (result i32)\n    (call $drop (i32.sub (local.get $i) (local.get $back))))'
    real = '(func $qa06_legado (param $i i32) (param $back i32) (result i32)\n    (call $legacyPrior (local.get $i) (local.get $back)))'
    assert sonda.count(reconstructed) == 1
    sonda = sonda.replace(reconstructed,real,1)

    # Reutilización de las pruebas de la propia rama: oráculo de piedras y ocultas
    # previamente adjudicado. El nuevo oráculo de visibles sigue el anexo, no el DUT.
    fixture11 = json.loads((ROOT/FIX11).read_bytes())
    stones,coefficients,cases = q11["build_oracle"](fixture11)
    hidden_probe = q11["make_probe"](text,stones,coefficients,cases)
    save,words,addr,cell = (q11[k] for k in ("save","words","addr","cell"))
    tabla = [(3,5,7,11,0),(5,7,11,13,1),(7,11,13,17,2),
             (11,13,17,19,3),(13,17,19,23,4),(17,19,23,29,0),
             (19,23,29,31,1),(23,29,31,37,2),(29,31,37,41,3),
             (31,37,41,43,4),(37,41,43,47,0)]
    expected = {}
    functions = []
    for case in cases:
        counts,hidden = case["cuentas"],case["normativo"]
        drops = {}
        for i,row in enumerate(stones,1):
            def prior(back):
                slot = i-back
                return drops[slot] if slot>=1 else hidden[-slot]
            p1,p3,p7 = (prior(b) for b in (1,3,7))
            x = save(sum(a*b for a,b in zip(row,counts))+p1+3*p3+5*p7+i)
            for a,b,c,d,k in tabla:
                x = save(x*x+a*x+b*p1+c*p3+d*p7+row[k])
            drops[i] = x
        body = ["(call $init_m)","(call $build_stones)"]
        for k,v in enumerate(counts,1):
            p = addr("count",k)
            w = words(v)
            body.append(f"(call $set_len {p} (i32.const {w[0]}))")
            body.extend(f"(call $set_limb {p} (i32.const {j}) (i32.const {limb}))" for j,limb in enumerate(w[1:]))
        body += ["(call $build_hidden)","(call $build_visible)"]
        for start in range(1,47,12):
            indices = range(start,min(start+12,47))
            label = f"qa13_visible_{case['caso']}_{start}"
            expressions = [v for i in indices for v in cell(addr("drop",i))]
            expected[label] = [v for i in indices for v in words(drops[i])]
            functions.append(f'  (func (export "{label}") (result {" ".join(["i32"]*len(expressions))})\n'
                             + "\n".join("    "+x for x in body+expressions)+")")
    full_probe = append(hidden_probe,functions)

    # Todos los oráculos se fijan antes de cualquier ejecución nativa.
    (OUT/"esperado-visible.json").write_text(json.dumps(expected,indent=2)+"\n",encoding="utf-8")
    (OUT/"esperado-prior.json").write_bytes((ROOT/FIX12).read_bytes())
    (OUT/"esperado-hidden.json").write_bytes((ROOT/FIX11).read_bytes())
    (OUT/"matriz-stage01.json").write_bytes(matrix_bytes)
    (OUT/"base.wat").write_bytes(original)
    (OUT/"dut.wat").write_bytes(source)
    (OUT/"prior.wat").write_text(sonda,encoding="utf-8")
    (OUT/"gotas.wat").write_text(full_probe,encoding="utf-8")

    # Usar la misma puerta de límites, registro bruto y comparación de Stage12.
    run = q12["run"]
    # runpy mantiene las variables globales de las funciones en su propio diccionario.
    run.__globals__["OUT"] = OUT
    for label in ("dut","prior","gotas"):
        w,p = OUT/(label+".wat"),OUT/(label+".wasm")
        run("compilar-"+label,["wat2wasm",str(w),"-o",str(p)])
        run("validar-"+label,["wasm-validate",str(p)])
    for j,group in enumerate(groups):
        want = [v for r in group for v in r["esperado"]]+[1]
        run(f"prior-{j:02}",["wasmkit","run",str(OUT/"prior.wasm"),f"qa06_{j}"],want)
    for case in cases:
        want = [v for x in case["normativo"] for v in words(x)]
        want += [v for row in coefficients for v in row]
        want += [v for _,v in q11["GUARDS"]]+[1]
        run(f"hidden-{case['caso']}",["wasmkit","run",str(OUT/"gotas.wasm"),f"qa_patch05_{case['caso']}"],want)
    for label,want in expected.items():
        run(label,["wasmkit","run",str(OUT/"gotas.wasm"),label],want)
    assert not git("status","--porcelain")
    result=dict(proyecto="PC-BRANCH-WAT-SPANISH",etapa=13,head=head,base=BASE,
                blob_anterior=OLD,blob_dut=NEW,sha256_dut=hashlib.sha256(source).hexdigest(),
                prior_normativo=138,legado_visible=127,legado_divergente_preservado=11,
                grupos_prior=12,centinelas_inmutables=True,ocultas_exactas=21,
                coeficientes_exactos=28,visibles_completas=138,
                fuentes_stage01=56,registros_stage01=56,native="PASS",
                aceptacion="PENDIENTE_ADJUDICACION")
    (OUT/"resumen.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
