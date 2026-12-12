#!/usr/bin/env python3
"""DISCOVERY06: lectura directa reconstruida frente al prior real, sin tocar producción."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "bda1f1e993c0d03c38a7475f25160f96756a26b2"
SRC = "src/calendar_production.wat"
BLOB = "9e4de2af05f35edaf581aae1d77141c009cde6c0"
FIX = "artifacts/stage12-discovery06-expected-20261212.json"
MATRIX = "artifacts/stage02-stage01-regression-matrix-20261206.json"
LOCKS = {
    SRC: BLOB,
    MATRIX: "0f2fcc3943827dfa7fed1137996fa1585f21e304",
    "tests/stage11_patch05_hidden.py": "df7322746e6f98c6b4365f56b01f611cc02703fa",
    "artifacts/stage10-discovery05-hidden-expected-20261208.json": "666c3e89df4a4a310185e1bb103f9b71d39a1b7f",
    "artifacts/stage11-patch05-acceptance-20261211.md": "98aedf1b2bcd139a228990599b78b1e85cc57e3c",
    "src/monster_bootstrap.wat": "a803abe599de3b8df4f9ad0afd1136c2442cb2aa",
    "src/wide_integer.wat": "511e005f4cb47829aeb0d225d590774c64789027",
    "src/source_language_catalog.wat": "736d4359e56273c985728096e35d21ee289ab9c8",
    "oracle/normative_calendar_wide.wat": "70267bb5730678f81d6138a2224d6b8d9a193eb8",
}
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()

def blob(data):
    return hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(label, argv, expected=None):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    try:
        p = subprocess.run(argv, capture_output=True, timeout=30, preexec_fn=cap)
        code, stdout, stderr = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        code, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
    (OUT / (label + ".stdout")).write_bytes(stdout)
    (OUT / (label + ".stderr")).write_bytes(stderr)
    observed = None if expected is None else [
        int(x) for x in re.findall(rb"(?:I32|i32|WasmTypes\.Value\.i32)\((-?\d+)\)", stdout)]
    correct = code == 0 and not stderr and (expected is None or observed == expected)
    record = dict(etiqueta=label, comando=argv, salida=code, esperado=expected,
                  observado=observed, correcto=correct)
    with (OUT / "casos.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(label, code, correct, flush=True)
    if not correct:
        raise SystemExit("DISCOVERY06: " + label)

# Instrumentación temporal: direcciones físicas, no llamadas a los accesos bajo prueba.
# La palabra de longitud vale uno; todas las demás son marcas distintas.
HELPERS = r"""
  (func $qa06_marca (param $p i32) (result i32)
    (if (result i32) (i32.and
        (i32.ge_u (local.get $p) (i32.const 25088))
        (i32.lt_u (local.get $p) (i32.const 28544)))
      (then
        (if (result i32) (i32.eqz (i32.rem_u (i32.sub (local.get $p) (i32.const 25088)) (i32.const 64)))
          (then (i32.const 1))
          (else
            (if (result i32) (i32.eq (i32.rem_u (i32.sub (local.get $p) (i32.const 25088)) (i32.const 64)) (i32.const 4))
              (then (i32.add (i32.const 99996) (local.get $p)))
              (else (i32.add (i32.const 200000) (local.get $p)))))))
      (else (i32.add (i32.const 300000) (local.get $p)))))
  (func $qa06_sembrar (local $p i32)
    (local.set $p (i32.const 25080))
    (block $fin (loop $b
      (br_if $fin (i32.ge_u (local.get $p) (i32.const 28552)))
      (i32.store (local.get $p) (call $qa06_marca (local.get $p)))
      (local.set $p (i32.add (local.get $p) (i32.const 4)))
      (br $b))))
  (func $qa06_inmutable (result i32) (local $p i32)
    (local.set $p (i32.const 25080))
    (block $fin (loop $b
      (br_if $fin (i32.ge_u (local.get $p) (i32.const 28552)))
      (if (i32.ne (i32.load (local.get $p)) (call $qa06_marca (local.get $p)))
        (then (return (i32.const 0))))
      (local.set $p (i32.add (local.get $p) (i32.const 4)))
      (br $b)))
    (i32.const 1))
  ;; Reconstrucción explícita: no se afirma que fuera una función histórica autónoma.
  (func $qa06_legado (param $i i32) (param $back i32) (result i32)
    (call $drop (i32.sub (local.get $i) (local.get $back))))
"""

def probe(source, groups):
    snippets = [HELPERS]
    for j, group in enumerate(groups):
        n = 6 * len(group) + 1
        body = [f'  (func (export "qa06_{j}") (result {" ".join(["i32"] * n)})',
                "    (local $l i32) (local $p i32)", "    (call $qa06_sembrar)"]
        for row in group:
            args = f'(i32.const {row["i"]}) (i32.const {row["back"]})'
            body += [f"    (local.set $l (call $qa06_legado {args}))",
                     f"    (local.set $p (call $prior {args}))"]
            for var in ("$l", "$p"):
                body += [f"    (local.get {var})", f"    (i32.load (local.get {var}))",
                         f"    (i32.load offset=4 (local.get {var}))"]
        body += ["    (call $qa06_inmutable))"]
        snippets.append("\n".join(body))
    trimmed = source.rstrip()
    assert trimmed.endswith(")")
    suffix = "\n" + "\n".join(snippets) + "\n"
    result = trimmed[:-1] + suffix + ")" + source[len(trimmed):]
    assert result.replace(suffix, "", 1) == source
    return result

def main():
    head = git("rev-parse", "HEAD")
    assert head == os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REF"] == "refs/heads/WAT+Español"
    assert git("rev-parse", "HEAD^") == BASE
    assert not git("status", "--porcelain")
    for path, pinned in LOCKS.items():
        assert blob((ROOT / path).read_bytes()) == pinned, path
        assert git("rev-parse", BASE + ":" + path) == pinned, path
    source = (ROOT / SRC).read_bytes()
    fix_bytes = (ROOT / FIX).read_bytes()
    fixture = json.loads(fix_bytes)
    assert fixture["proyecto"] == "PC-BRANCH-WAT-SPANISH" and fixture["etapa"] == 12
    assert fixture["base"] == BASE and fixture["blob_dut"] == BLOB
    rows = fixture["filas"]
    assert [(r["i"], r["back"]) for r in rows] == [(i,b) for b in (1,3,7) for i in range(1,47)]
    # Validación independiente de las expectativas semánticas: mapa lógico por ranura.
    visible = dict(enumerate(range(25600,28544,64),1))
    oculto = dict(zip(range(0,-7,-1),range(25472,25087,-64)))
    for r in rows:
        s = r["i"] - r["back"]
        assert r["slot"] == s
        if s > 0:
            p = l = visible[s]
            clase = "visible"
        else:
            p = oculto[s]
            l = 25536 if s == 0 else oculto[s+1]
            clase = "hueco" if s == 0 else "oculta_desplazada"
        assert r["clase"] == clase
        assert r["esperado"] == [l,1,100000+l,p,1,100000+p]
    counts = {k: sum(r["clase"] == k for r in rows) for k in ("visible","hueco","oculta_desplazada")}
    assert counts == {"visible":127,"hueco":3,"oculta_desplazada":8}
    assert {r["slot"] for r in rows if r["slot"] <= 0} == set(range(-6,1))
    matrix_bytes = (ROOT / MATRIX).read_bytes()
    matrix = json.loads(matrix_bytes)
    assert len(matrix["rows"]) == 56
    for row in matrix["rows"]:
        assert git("rev-parse", "HEAD:" + row["source"]) == row["current_blob"]
        assert git("rev-parse", "HEAD:" + row["record"]) == row["record_blob"]
        assert blob((ROOT / row["source"]).read_bytes()) == row["current_blob"]
        assert blob((ROOT / row["record"]).read_bytes()) == row["record_blob"]
    (OUT / "dut.wat").write_bytes(source)
    (OUT / "esperado.json").write_bytes(fix_bytes)
    (OUT / "matriz-stage01.json").write_bytes(matrix_bytes)
    groups = [rows[j:j+12] for j in range(0,len(rows),12)]
    pp = OUT / "sonda.wat"
    pp.write_bytes(probe(source.decode("utf-8"), groups).encode("utf-8"))
    dw, pw = OUT / "dut.wasm", OUT / "sonda.wasm"
    run("compilar-dut", ["wat2wasm", str(OUT / "dut.wat"), "-o", str(dw)])
    run("validar-dut", ["wasm-validate", str(dw)])
    run("compilar-sonda", ["wat2wasm", str(pp), "-o", str(pw)])
    run("validar-sonda", ["wasm-validate", str(pw)])
    for j, group in enumerate(groups):
        expected = [v for r in group for v in r["esperado"]] + [1]
        run(f"grupo-{j:02}", ["wasmkit","run",str(pw),f"qa06_{j}"], expected)
    assert not git("status", "--porcelain")
    result = dict(proyecto="PC-BRANCH-WAT-SPANISH", etapa=12, head=head, base=BASE,
                  blob_dut=BLOB, sha256_dut=sha(source), sha256_fixture=sha(fix_bytes),
                  clasificacion="RECONSTRUCCION_AISLADA_NO_ORIGINAL", pares=138,
                  visibles_exactos=127, hueco_divergente=3, ocultas_desplazadas=8,
                  slots_ocultos=7, grupos=len(groups), palabras_inmutables_por_grupo=868,
                  fuentes_stage01=56, registros_stage01=56, native="PASS_EXPECTED_RED",
                  aceptacion="PENDIENTE_ADJUDICACION", stage11="ACCEPTED_GREEN")
    (OUT / "resumen.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
