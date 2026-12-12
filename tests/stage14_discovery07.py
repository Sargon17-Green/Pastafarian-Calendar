#!/usr/bin/env python3
"""DISCOVERY07. Sonda temporal del bucle de molienda y de su hipótesis directa."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "02a00a397a3507954ef53f90d4b754002eb733d4"
SRC = "src/calendar_production.wat"
DUT = "c24c36b5a02e7d17e58ad943737d7d56c057e516"
MATRIX = "artifacts/stage02-stage01-regression-matrix-20261206.json"
FIX = "artifacts/stage14-discovery07-expected-20261212.json"
QA = "tests/stage12_discovery06_prior.py"
PINS = {
    QA: "1f34693e5afa3b37fe467875cb8990e469cd41c0",
    MATRIX: "0f2fcc3943827dfa7fed1137996fa1585f21e304",
    FIX: "da91a242cc1e07717dbf39e83848f6c255004e1d",
    "artifacts/stage14-discovery07-contract-20261212.md": "2ca06ed340168f283929ceb66ee07472cc0d44f4",
    "artifacts/stage13-patch06-acceptance-20261212.md": "8dfe932c3af67f5a84bf38db7499f2e861d66711",
    "tests/stage13_patch06_prior.py": "4128f108b9e3aeff16ad4916cbed99b0a76a41ea",
    "tests/stage13_regression_current_dut.py": "9f8e42ce09a39a10d90a5b6059bddfb6d53b1ee1",
    "artifacts/stage12-discovery06-expected-20261212.json": "578203bc67a8172b5f3944a7238b63e90c09e398",
}
GUARDS = {32592: 100241, 32596: 200351, 32840: 300461, 32844: 400571}
DIRECT = "(i32.add (i32.const 32600) (i32.mul (local.get $g) (i32.const 20)))"
ACTUAL = DIRECT.replace("(local.get $g)", "(i32.sub (local.get $g) (i32.const 1))")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30).decode().strip()


def blob(b):
    return hashlib.sha1(("blob %d\0" % len(b)).encode() + b).hexdigest()


def check(root, path, pin, base):
    assert blob((root/path).read_bytes()) == pin, path
    assert git("rev-parse", "HEAD:"+path) == git("rev-parse", base+":"+path) == pin, path


def locks(out, base):
    assert __debug__ and os.environ["GITHUB_REF"] == "refs/heads/WAT+Español"
    assert git("rev-parse", "HEAD") == os.environ["GITHUB_SHA"]
    assert git("rev-parse", "HEAD^") == base and not git("status", "--porcelain")
    for p, h in PINS.items():
        check(ROOT, p, h, base)
    argv = sys.argv[:]
    try:
        sys.argv = [QA, str(out/"auxiliar")]
        qa = runpy.run_path(str(ROOT/QA), run_name="auxiliar")
    finally:
        sys.argv = argv
    for p, h in qa["LOCKS"].items():
        if p != SRC:
            check(ROOT, p, h, base)
    data = (ROOT/MATRIX).read_bytes()
    m = json.loads(data)
    assert len(m["rows"]) == 56
    for r in m["rows"]:
        check(ROOT, r["source"], r["current_blob"], base)
        check(ROOT, r["record"], r["record_blob"], base)
    (out/"matriz.json").write_bytes(data)
    run = qa["run"]
    run.__globals__["OUT"] = out
    return run


def oracle():
    # Anexo A, en el orden del índice canónico. No se lee el segmento del DUT.
    primes = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    rows = [primes[i:i+4]+[1+i%5] for i in range(11)]
    f = json.loads((ROOT/FIX).read_bytes())
    assert f["blob"] == DUT and f["base_fisica"] == 32600 and f["tamano_fila_bytes"] == 20
    assert f["control_indice_cero"]["fila"] == rows[0]
    assert f["control_indice_cero"]["direccion"] == 32600
    assert len(f["casos"]) == 11
    for i, c in enumerate(f["casos"]):
        assert c == dict(g=i+1, direccion_actual=32600+20*i, esperado_actual=rows[i],
                         direccion_directa=32620+20*i, esperado_directo=rows[i+1] if i<10 else None,
                         clasificacion="FILA_DESPLAZADA" if i<10 else "FUERA_DE_TABLA")
    return rows


def table(source):
    assert source.count("(data (i32.const 32600)") == 1
    part = source.split("(data (i32.const 32600)", 1)[1].split(")", 1)[0]
    assert re.fullmatch(r'(?:\s*"(?:\\[a-f0-9]{2})+")+\s*', part)
    raw = bytes.fromhex("".join(re.findall(r"\\([a-f0-9]{2})", part)))
    return [list(row) for row in struct.iter_unpack("<5I", raw)]


def loop(source):
    visible = source.split("(func $build_visible\n", 1)[1].split("(func $fact ", 1)[0]
    start = visible.index("(local.set $g (i32.const 1))")
    end = visible.index("(call $r_square ", start)
    head = visible[start:end].strip()
    tail = next(x.strip() for x in visible.splitlines() if "(br $grind)" in x)
    assert "(br_if $gd (i32.gt_u (local.get $g) (i32.const 11)))" in head
    assert tail == "(local.set $g (i32.add (local.get $g) (i32.const 1))) (br $grind)))"
    return head, tail


def probe(name, head, tail, limit):
    # Extraer el bucle real hasta la lectura de las cinco palabras. Evitar el
    # consumo de una piedra ilegítima. Observar por separado la memoria vecina.
    pos = head.index("(local.set $a ")
    bound = f"(i32.le_u (i32.add (local.get $row) (i32.const 20)) (i32.const {limit}))"
    inside = f"(i32.and (i32.ge_u (local.get $row) (i32.const 32600)) {bound})"
    fields = ["row", "dentro", "a", "b", "c", "d", "kind"]
    names = [x+str(i) for i in range(1,12) for x in fields]
    saved = ["s"+str(p) for p in range(32592,32848,4)]
    declarations = ["(local $"+x+" i32)" for x in ["g"]+fields+names+saved]
    body = [f"(i32.store (i32.const {p}) (i32.const {v}))" for p,v in GUARDS.items()]
    body += [f"(local.set $s{p} (i32.load (i32.const {p})))" for p in range(32592,32848,4)]
    body += [head[:pos], f"(local.set $dentro {inside})",
             "(if (local.get $dentro) (then "+head[pos:]+") (else "+
             " ".join(f"(local.set ${x} (i32.const 777777))" for x in fields[2:])+"))"]
    for i in range(1,12):
        assignments = " ".join(f"(local.set ${x}{i} (local.get ${x}))" for x in fields)
        body.append(f"(if (i32.eq (local.get $g) (i32.const {i})) (then {assignments}))")
    body.append(tail)
    outputs = ["(local.get $"+x+")" for x in names]
    outputs += [f"(i32.load (i32.const {p}))" for p in GUARDS]
    outputs += ["(local.get $g)"]
    equal = "(i32.const 1)"
    for p in range(32592,32848,4):
        equal = f"(i32.and {equal} (i32.eq (local.get $s{p}) (i32.load (i32.const {p}))))"
    outputs.append(equal)
    return (f'  (func (export "{name}") (result '+ " ".join(["i32"]*len(outputs))+")\n    "+
            "\n    ".join(declarations+body+outputs)+")")


def overlay(source, functions):
    trimmed = source.rstrip()
    assert trimmed.endswith(")")
    extra = "\n"+"\n".join(functions)+"\n"
    result = trimmed[:-1]+extra+")"+source[len(trimmed):]
    assert result.count(extra) == 1 and result.replace(extra, "", 1) == source
    return result


def expected(rows, offset):
    want = []
    for i in range(offset, offset+11):
        want += [32600+20*i, int(i<len(rows))]+(rows[i] if i<len(rows) else [777777]*5)
    return want+list(GUARDS.values())+[12,1]


def prepare(source):
    rows = oracle()
    assert table(source) == rows
    head, tail = loop(source)
    assert head.count(ACTUAL) == 1
    direct = head.replace(ACTUAL, DIRECT)
    assert direct.count(DIRECT) == 1
    functions = [probe("actual", head, tail, 32820), probe("directa", direct, tail, 32820)]
    # El control 0 es una inspección física. Solo se lee la zona contigua.
    functions.append('  (func (export "control") (result i32 i32 i32 i32 i32) '+
                     " ".join(f"(i32.load (i32.const {p}))" for p in range(32600,32620,4))+")")
    functions.append('  (func (export "adyacente") (result i32 i32 i32 i32 i32) '+
                     " ".join(f"(i32.load (i32.const {p}))" for p in range(32820,32840,4))+")")
    return overlay(source, functions), dict(actual=expected(rows,0), directa=expected(rows,1), control=rows[0])


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    run = locks(out, BASE)
    check(ROOT,SRC,DUT,BASE)
    raw = (ROOT/SRC).read_bytes()
    instrumented, want = prepare(raw.decode())
    (out/"dut.wat").write_bytes(raw)
    (out/"sonda.wat").write_text(instrumented,encoding="utf-8")
    (out/"matriz07.json").write_bytes((ROOT/FIX).read_bytes())
    (out/"esperado.json").write_text(json.dumps(want,indent=2)+"\n")
    for label in ("dut","sonda"):
        run("compilar-"+label, ["wat2wasm",str(out/(label+".wat")),"-o",str(out/(label+".wasm"))])
        run("validar-"+label, ["wasm-validate",str(out/(label+".wasm"))])
    for label, values in want.items():
        run(label, ["wasmkit","run",str(out/"sonda.wasm"),label],values)
    run("adyacente", ["wasmkit","run",str(out/"sonda.wasm"),"adyacente"])
    adjacent = [int(x) for x in re.findall(rb"i32\((-?\d+)\)", (out/"adyacente.stdout").read_bytes(), re.I)]
    assert len(adjacent) == 5
    assert (ROOT/SRC).read_bytes() == raw and not git("status","--porcelain")
    summary = dict(etapa=14,head=os.environ["GITHUB_SHA"],base=BASE,blob=DUT,
                   sha256=hashlib.sha256(raw).hexdigest(),actuales=11,desplazadas=10,
                   fuera_de_tabla=32820,observacion_sin_valor_normativo=adjacent,
                   control_fisico=0,centinelas=4,palabras_inmutables_por_ruta=64,
                   fuentes=56,registros=56,native="PASS",divergencia="RED_RECONSTRUIDO",
                   aceptacion="PENDIENTE")
    (out/"resumen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary),flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Se requiere una carpeta nueva y aserciones activas.")
    main(Path(sys.argv[1]).resolve())
