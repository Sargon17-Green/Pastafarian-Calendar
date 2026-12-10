#!/usr/bin/env python3
"""Puerta Native de Stage11/PATCH05: traducción 8-k sin invertir el legado."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = "src/calendar_production.wat"
BASE = "c6c657aaae386193392eb1cc31b406a645fcaaf7"
BASE_BLOB = "8fab85ae4465902523aab72122e2116ad6f1aeea"
FIX = "artifacts/stage10-discovery05-hidden-expected-20261208.json"
FIX_BLOB = "666c3e89df4a4a310185e1bb103f9b71d39a1b7f"
MATRIX = "artifacts/stage02-stage01-regression-matrix-20261206.json"
MATRIX_BLOB = "0f2fcc3943827dfa7fed1137996fa1585f21e304"
M = (1 << 127) - 1
MASK = (1 << 30) - 1
GUARDS = [(25080, 324508639), (25084, 610839776), (25536, 826366246), (25540, 104438169)]
EXPECTED_CHANGED = sorted([
    "src/calendar_production.wat",
    "tests/stage11_patch05_hidden.py",
    "artifacts/stage11-patch05-contract-20261209.md",
    ".github/workflows/wat-stage11-patch05.yml",
    ".github/workflows/canonical-names-lock.yml",
    "DEVELOPMENT_STAGE.md",
])
UNTOUCHED = {
    "src/monster_bootstrap.wat": "a803abe599de3b8df4f9ad0afd1136c2442cb2aa",
    "src/wide_integer.wat": "511e005f4cb47829aeb0d225d590774c64789027",
    "oracle/normative_calendar_wide.wat": "70267bb5730678f81d6138a2224d6b8d9a193eb8",
}
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blob(data):
    return hashlib.sha1((f"blob {len(data)}\0").encode() + data).hexdigest()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(value):
    return 1 + (value - 1) % M


def words(value):
    return [(value.bit_length() + 29) // 30] + [(value >> (30 * j)) & MASK for j in range(5)]


def const(value):
    return f"(i32.const {value})"


def addr(kind, *indices):
    return "(call $" + kind + " " + " ".join(map(const, indices)) + ")"


def cell(pointer):
    return [f"(call $len {pointer})"] + [
        f"(if (result i32) (i32.gt_u (call $len {pointer}) {const(j)}) "
        f"(then (call $limb {pointer} {const(j)})) (else (i32.const 0)))"
        for j in range(5)
    ]


def cell_equals(pointer, value):
    expected = words(value)
    checks = [f"(i32.eq (call $len {pointer}) {const(expected[0])})"]
    for j, word in enumerate(expected[1:]):
        observed = (
            f"(if (result i32) (i32.gt_u (call $len {pointer}) {const(j)}) "
            f"(then (call $limb {pointer} {const(j)})) (else (i32.const 0)))"
        )
        checks.append(f"(i32.eq {observed} {const(word)})")
    return checks


def extract(text, start, end):
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j]


def validate_source(base, candidate):
    assert blob(base) == BASE_BLOB, "El blob base de Stage10 no coincide."
    base_text = base.decode("utf-8")
    candidate_text = candidate.decode("utf-8")

    base_accessor = next(line for line in base_text.splitlines() if line.startswith("  (func $hidden "))
    candidate_accessor = next(line for line in candidate_text.splitlines() if line.startswith("  (func $hidden "))
    assert candidate_accessor == base_accessor, "Se alteró el acceso legacy $hidden."

    table_base = extract(base_text, "  (data (i32.const 32000)", "  (data (i32.const 32500)")
    table_candidate = extract(candidate_text, "  (data (i32.const 32000)", "  (data (i32.const 32500)")
    assert table_candidate == table_base, "Se invirtió o modificó físicamente la tabla legacy."

    hidden_patch = extract(candidate_text, "  (func $hidden_patch ", "  (func $hidden_coeff ")
    assert "(call $hidden (i32.sub (i32.const 8) (local.get $k)))" in hidden_patch
    hidden_coeff = extract(candidate_text, "  (func $hidden_coeff ", "  (func $drop ")
    assert "(local.set $row (i32.sub (i32.const 8) (local.get $k)))" in hidden_coeff
    assert "(i32.sub (local.get $row) (i32.const 1))" in hidden_coeff
    assert "(i32.const 32000)" in hidden_coeff and "(i32.const 16)" in hidden_coeff

    build = extract(candidate_text, "  (func $build_hidden\n", "  (func $prior ")
    assert build.count("(call $hidden_patch (local.get $k))") == 4
    assert build.count("(call $hidden_coeff (local.get $k))") == 1
    assert "(call $hidden (" not in build, "Quedó un acceso directo sin adaptar en build_hidden."
    assert "(local $coeff i32)" in build
    assert build.count("(i32.load (local.get $coeff))") == 1
    for offset in (4, 8, 12):
        assert f"(i32.load (i32.add (local.get $coeff) (i32.const {offset})))" in build

    prior = extract(candidate_text, "  (func $prior ", "  (func $build_visible")
    assert "(then (call $drop (local.get $slot)))" in prior
    assert "(else (call $hidden_patch (i32.sub (i32.const 1) (local.get $slot))))" in prior
    assert "(call $hidden (" not in prior
    assert candidate_text.count("(call $hidden (") == 1, "Quedó una llamada legacy directa fuera del adaptador."

    sauce = candidate_text[candidate_text.index("  (func $sauce_wide"):]
    assert "(call $build_hidden)" in sauce and "(call $build_visible)" in sauce


def build_oracle(fixture):
    assert fixture["proyecto"] == "PC-BRANCH-WAT-SPANISH"
    assert int(fixture["etapa"]) == 10 and int(fixture["modulo"]) == M
    assert fixture["blob_wat"] == "1caa54554edd12c5db994ea4a0cddbc85f347599"
    stones = [[17, 29, 43, 71, 101]]
    for i in range(2, 47):
        w, b, s, m, r = stones[-1]
        stones.append([
            save(w * w + 3 * b + i),
            save(b * b + 5 * s + w),
            save(s * s + 7 * m + b),
            save(m * m + 11 * r + s),
            save(r * r + 13 * w + m),
        ])
    assert stones[:7] == [list(map(int, row)) for row in fixture["piedras"]]

    coefficients = [[2 * k + 1, 3 * k + 1, 4 * k + 2, 4 * k + 4] for k in range(1, 8)]
    assert coefficients == [list(map(int, row)) for row in fixture["coeficientes"]]

    cases = []
    for case in fixture["casos"]:
        counts = list(map(int, case["cuentas"]))
        normative = []
        coefficient_inverted = []
        for k, row in enumerate(stones[:7]):
            def calculate(coeff):
                value = save(counts[0] + sum(a * b for a, b in zip(counts[1:], coeff)) + sum(row))
                for grind, stone_kind in enumerate((0, 1, 2, 3, 4, 0, 1), 1):
                    value = save(value * value + 3 * value + row[stone_kind] + grind)
                return value
            normative.append(calculate(coefficients[k]))
            coefficient_inverted.append(calculate(coefficients[6 - k]))

        assert normative == list(map(int, case["normativo"]))
        assert coefficient_inverted == list(map(int, case["coeficientes_invertidos"]))
        assert normative[::-1] == list(map(int, case["almacenamiento_invertido"]))
        assert coefficient_inverted[::-1] == list(map(int, case["legado_ambas_inversiones"]))
        cases.append({"caso": int(case["caso"]), "cuentas": counts, "normativo": normative})

    assert sum(len(c["divergencias"]) for c in fixture["casos"]) == 18
    assert sum(len(c["divergencias_coeficientes"]) for c in fixture["casos"]) == 12
    assert sum(len(c["divergencias_almacenamiento"]) for c in fixture["casos"]) == 18
    return stones, coefficients, cases


def make_probe(source_text, stones, coefficients, cases):
    functions = []
    for case in cases:
        counts = case["cuentas"]
        normative = case["normativo"]
        body = ["(call $init_m)", "(call $build_stones)"]
        for k, value in enumerate(counts, 1):
            pointer = addr("count", k)
            encoded = words(value)
            body.append(f"(call $set_len {pointer} {const(encoded[0])})")
            for j, limb in enumerate(encoded[1:]):
                body.append(f"(call $set_limb {pointer} {const(j)} {const(limb)})")
        body.extend(f"(i32.store {const(pointer)} {const(value)})" for pointer, value in GUARDS)
        body.append("(call $r_from_u64 (call $drop (i32.const 1)) (i64.const 424242))")
        body.append("(call $build_hidden)")

        checks = []
        for k, value in enumerate(normative, 1):
            checks += cell_equals(addr("prior", 1, k), value)
            checks += cell_equals(addr("hidden", k), normative[7 - k])
        for k, value in enumerate(counts, 1):
            checks += cell_equals(addr("count", k), value)
        for row_index, row in enumerate(stones[:7], 1):
            for kind, value in enumerate(row, 1):
                checks += cell_equals(addr("stone", row_index, kind), value)
        checks += cell_equals(addr("prior", 2, 1), 424242)

        body.append("(local.set $ok (i32.const 1))")
        body.extend(
            f"(local.set $ok (i32.and (local.get $ok) {check}))" for check in checks
        )

        expressions = []
        for k in range(1, 8):
            expressions += cell(addr("hidden_patch", k))
        for k in range(1, 8):
            pointer = f"(call $hidden_coeff (i32.const {k}))"
            for offset in (0, 4, 8, 12):
                expressions.append(
                    f"(i32.load {pointer})" if offset == 0
                    else f"(i32.load (i32.add {pointer} (i32.const {offset})))"
                )
        expressions += [f"(i32.load {const(pointer)})" for pointer, _ in GUARDS]
        expressions.append("(local.get $ok)")
        result_types = " ".join(["i32"] * len(expressions))
        functions.append(
            f'  (func (export "qa_patch05_{case["caso"]}") (result {result_types}) (local $ok i32)\n'
            + "\n".join("    " + item for item in body + expressions)
            + ")"
        )

    suffix = "\n" + "\n".join(functions) + "\n"
    trimmed = source_text.rstrip()
    assert trimmed.endswith(")")
    return trimmed[:-1] + suffix + ")" + source_text[len(trimmed):]


def run(label, args, expected=None):
    def cap():
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    try:
        process = subprocess.run(args, capture_output=True, timeout=30, preexec_fn=cap)
        code, stdout, stderr = process.returncode, process.stdout, process.stderr
    except subprocess.TimeoutExpired as error:
        code, stdout, stderr = 124, error.stdout or b"", error.stderr or b""
    (OUT / (label + ".stdout")).write_bytes(stdout)
    (OUT / (label + ".stderr")).write_bytes(stderr)
    actual = None
    if expected is not None:
        actual = [int(value) for value in re.findall(rb"(?:I32|i32|WasmTypes\.Value\.i32)\((-?\d+)\)", stdout)]
    correct = code == 0 and not stderr and (expected is None or actual == expected)
    record = {"etiqueta": label, "comando": list(map(str, args)), "salida": code,
              "esperado": expected, "observado": actual, "correcto": correct}
    with (OUT / "casos.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(label, code, correct, flush=True)
    if not correct:
        raise SystemExit("STAGE11_PATCH05: " + label)
    return actual


def main():
    assert git("rev-parse", "HEAD").decode().strip() == os.environ["GITHUB_SHA"]
    assert os.environ.get("GITHUB_REF") == "refs/heads/WAT+Español"
    assert git("rev-parse", "HEAD^").decode().strip() == BASE
    assert git("rev-parse", BASE + ":" + SRC).decode().strip() == BASE_BLOB
    assert not git("status", "--porcelain")
    assert "[stage11-patch05]" in git("log", "-1", "--format=%B").decode()
    changed = sorted(git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").decode().splitlines())
    assert changed == EXPECTED_CHANGED, changed
    development = (ROOT / "DEVELOPMENT_STAGE.md").read_text(encoding="utf-8")
    assert "CURRENT_STAGE=11" in development and "CURRENT_KIND=PATCH" in development and "CURRENT_PATCH=05" in development
    assert "PATCH05_NATIVE=PENDING_EXECUTION" in development and "PATCH05_ACCEPTANCE=NOT_ACCEPTED" in development
    canonical = (ROOT / ".github/workflows/canonical-names-lock.yml").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/wat-stage11-patch05.yml").read_text(encoding="utf-8")
    assert "[stage11-patch05]" in canonical and "wat-stage11-patch05.yml" in canonical
    assert "workflow_call:" in workflow and "stage11_patch05_hidden.py" in workflow
    for path, expected_blob in UNTOUCHED.items():
        assert git("rev-parse", "HEAD:" + path).decode().strip() == expected_blob, path

    base = git("show", BASE + ":" + SRC)
    candidate = (ROOT / SRC).read_bytes()
    assert blob(candidate) == git("rev-parse", "HEAD:" + SRC).decode().strip()
    validate_source(base, candidate)

    fixture_bytes = (ROOT / FIX).read_bytes()
    assert blob(fixture_bytes) == FIX_BLOB
    fixture = json.loads(fixture_bytes)
    stones, coefficients, cases = build_oracle(fixture)
    matrix_bytes = (ROOT / MATRIX).read_bytes()
    assert blob(matrix_bytes) == MATRIX_BLOB
    matrix = json.loads(matrix_bytes)
    assert len(matrix["rows"]) == 56
    for row in matrix["rows"]:
        assert git("rev-parse", "HEAD:" + row["source"]).decode().strip() == row["current_blob"]
        assert git("rev-parse", "HEAD:" + row["record"]).decode().strip() == row["record_blob"]

    (OUT / "base-stage10.wat").write_bytes(base)
    (OUT / "candidato-stage11.wat").write_bytes(candidate)
    (OUT / "oraculo-stage10.json").write_bytes(fixture_bytes)
    (OUT / "matriz-regresion-stage01.json").write_bytes(matrix_bytes)
    (OUT / "identidad.txt").write_text(
        "PROJECT_ID=PC-BRANCH-WAT-SPANISH\n"
        f"BRANCH={os.environ.get('GITHUB_REF_NAME')}\n"
        f"BASE={BASE}\nHEAD={os.environ['GITHUB_SHA']}\n"
        f"SOURCE_BLOB={blob(candidate)}\nFIXTURE_BLOB={blob(fixture_bytes)}\n",
        encoding="utf-8"
    )
    (OUT / "sha256.txt").write_text(
        f"{sha(candidate)}  {SRC}\n{sha(fixture_bytes)}  {FIX}\n",
        encoding="utf-8"
    )

    run("compilar-dut", ["wat2wasm", str(ROOT / SRC), "-o", str(OUT / "dut.wasm")])
    run("validar-dut", ["wasm-validate", str(OUT / "dut.wasm")])
    probe_text = make_probe(candidate.decode("utf-8"), stones, coefficients, cases)
    probe_path = OUT / "probe-stage11.wat"
    probe_path.write_text(probe_text, encoding="utf-8")
    probe_wasm = OUT / "probe-stage11.wasm"
    run("compilar-probe", ["wat2wasm", str(probe_path), "-o", str(probe_wasm)])
    run("validar-probe", ["wasm-validate", str(probe_wasm)])

    for case in cases:
        expected = [value for item in case["normativo"] for value in words(item)]
        expected += [value for row in coefficients for value in row]
        expected += [value for _, value in GUARDS]
        expected += [1]
        run(
            f"caso-{case['caso']}",
            ["wasmkit", "run", str(probe_wasm), f"qa_patch05_{case['caso']}"],
            expected,
        )

    result = {
        "proyecto": "PC-BRANCH-WAT-SPANISH",
        "etapa": 11,
        "parche": "PATCH05",
        "base": BASE,
        "head": os.environ["GITHUB_SHA"],
        "blob_fuente": blob(candidate),
        "sha256_fuente": sha(candidate),
        "fixture_blob": blob(fixture_bytes),
        "matriz_stage01_blob": blob(matrix_bytes),
        "fuentes_stage01_verificadas": 56,
        "registros_stage01_verificados": 56,
        "casos": len(cases),
        "gotas_logicas_exactas": 21,
        "lecturas_prior_exactas": 21,
        "almacenamiento_fisico_inverso_conservado": 21,
        "coeficientes_exactos": 28,
        "piedras_y_cuentas_inmutables": True,
        "ruta_prior_visible_conservada": True,
        "centinelas": 4,
        "compilacion_y_validacion": "PASS",
        "native": "PASS",
        "aceptacion_stage11": "PENDIENTE_DE_ADJUDICACION_CI",
        "stage02_semantico": "PUERTA_CANONICA_SEPARADA",
    }
    (OUT / "resumen.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert not git("status", "--porcelain")


if __name__ == "__main__":
    main()
