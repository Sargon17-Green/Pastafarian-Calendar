"""Regresiones de esta rama para el blob exacto de un nuevo motor."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
from types import FunctionType

ROOT = Path(__file__).resolve().parents[1]
DUT = ROOT / "src/calendar_production.wat"
BASICAS = "tests/stage13_regression_current_dut.py"
PRIOR = "tests/stage12_discovery06_prior.py"
OCULTAS = "tests/stage11_patch05_hidden.py"
GOTAS = "tests/stage13_patch06_prior.py"
F12 = "artifacts/stage12-discovery06-expected-20261212.json"
F10 = "artifacts/stage10-discovery05-hidden-expected-20261208.json"
F14 = "artifacts/stage14-discovery07-expected-20261212.json"
ANCLAS = {
    BASICAS: "9f8e42ce09a39a10d90a5b6059bddfb6d53b1ee1",
    PRIOR: "1f34693e5afa3b37fe467875cb8990e469cd41c0",
    OCULTAS: "df7322746e6f98c6b4365f56b01f611cc02703fa",
    GOTAS: "4128f108b9e3aeff16ad4916cbed99b0a76a41ea",
    F12: "578203bc67a8172b5f3944a7238b63e90c09e398",
    F10: "666c3e89df4a4a310185e1bb103f9b71d39a1b7f",
    F14: "da91a242cc1e07717dbf39e83848f6c255004e1d",
    "tests/stage02_reconstructed_save_four.py": "42b77eba7bf37b9f07fb0b4bc3ab95b49bcc7627",
    "tests/stage03_patch01_save.py": "3cd00d2f42c2e3acc77220f3f73eda83353c703a",
    "tests/stage04_discovery02_day_tag.py": "d477db815b50fda24b28ba3a2d4a5dabb799f526",
    "tests/stage05_patch02_day_tag.py": "cbc3474983598e471acfc5d05fe6eed30e3f84b2",
    "tests/stage07_patch03_distance.py": "a25ed7c5b5e0c97ef56e1dab3c8069910bf2815d",
}


def blob(datos):
    return hashlib.sha1(f"blob {len(datos)}\0".encode() + datos).hexdigest()


def guardar(ruta, objeto):
    ruta.write_text(json.dumps(objeto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def preparar(g, texto):
    q12 = g["load_qa"](PRIOR, "auxiliar12")
    q11 = g["load_qa"](OCULTAS, "auxiliar11")
    filas = json.loads((ROOT/F12).read_bytes())["filas"]
    assert [(r["i"], r["back"]) for r in filas] == [(i,b) for b in (1,3,7) for i in range(1,47)]
    for r in filas:
        slot = r["i"] - r["back"]
        legado = 25600 + 64*(slot-1)
        actual = legado if slot > 0 else 25472 + 64*slot
        assert r["esperado"] == [legado,1,100000+legado,actual,1,100000+actual]
    grupos = [filas[i:i+12] for i in range(0,len(filas),12)]
    prior = q12["probe"](texto, grupos)
    viejo = "(call $drop (i32.sub (local.get $i) (local.get $back)))"
    nuevo = "(call $legacyPrior (local.get $i) (local.get $back))"
    prefijo = '(func $qa06_legado (param $i i32) (param $back i32) (result i32)\n    '
    assert prior.count(prefijo+viejo) == 1
    prior = prior.replace(prefijo+viejo, prefijo+nuevo)
    esperados = {f"prior-{j:02}": [v for r in grupo for v in r["esperado"]]+[1]
                 for j, grupo in enumerate(grupos)}
    llamadas = {f"prior-{j:02}": ("prior",f"qa06_{j}") for j in range(len(grupos))}

    piedras, coef, casos = q11["build_oracle"](json.loads((ROOT/F10).read_bytes()))
    assert (len(piedras),len(coef),len(casos)) == (46,7,3)
    ocultas = q11["make_probe"](texto,piedras,coef,casos)
    palabras, celda, direccion, salvar = (q11[k] for k in ("words","cell","addr","save"))
    # Las once filas normativas proceden de la matriz congelada antes del parche.
    tabla = [r["esperado_actual"] for r in json.loads((ROOT/F14).read_bytes())["casos"]]
    assert len(tabla) == 11 and all(1 <= t[4] <= 5 for t in tabla)
    funciones = []
    for caso in casos:
        n, cuentas, ocultos = caso["caso"], caso["cuentas"], caso["normativo"]
        clave = f"hidden-{n}"
        llamadas[clave] = ("gotas",f"qa_patch05_{n}")
        esperados[clave] = ([v for x in ocultos for v in palabras(x)] +
                            [v for fila in coef for v in fila] +
                            [v for _,v in q11["GUARDS"]] + [1])
        # Índices lógicos desde -6 hasta 46. Cada gota usa solo sus antecesoras.
        gotas = {-i:v for i,v in enumerate(ocultos)}
        for i, piedra in enumerate(piedras,1):
            u,v,w = (gotas[i-b] for b in (1,3,7))
            x = salvar(sum(a*b for a,b in zip(piedra,cuentas))+u+3*v+5*w+i)
            for a,b,c,d,k in tabla:
                x = salvar(x*x+a*x+b*u+c*v+d*w+piedra[k-1])
            gotas[i] = x

        cuerpo = ["(call $init_m)","(call $build_stones)"]
        for k, cuenta in enumerate(cuentas,1):
            p = direccion("count",k)
            longitud, *miembros = palabras(cuenta)
            cuerpo.append(f"(call $set_len {p} (i32.const {longitud}))")
            cuerpo.extend(f"(call $set_limb {p} (i32.const {j}) (i32.const {m}))"
                          for j,m in enumerate(miembros))
        cuerpo += ["(call $build_hidden)","(call $build_visible)"]
        for inicio in range(1,47,12):
            indices = range(inicio,min(inicio+12,47))
            clave = f"qa13_visible_{n}_{inicio}"
            llamadas[clave] = ("gotas",clave)
            esperados[clave] = [v for i in indices for v in palabras(gotas[i])]
            lecturas = [e for i in indices for e in celda(direccion("drop",i))]
            tipos = " ".join(["i32"]*len(lecturas))
            funciones.append(f'  (func (export "{clave}") (result {tipos})\n' +
                             "\n".join("    "+e for e in cuerpo+lecturas)+")")
    sondas = {"prior": prior, "gotas": g["append"](ocultas,funciones)}
    assert all(s.startswith(texto.rstrip()[:-1]) for s in sondas.values())
    assert len(llamadas) == 27 and llamadas.keys() == esperados.keys()
    return sondas, llamadas, esperados, q12["run"]


def ejecutar(out, pin):
    if not __debug__:
        raise RuntimeError("La verificación requiere aserciones activas.")
    out = Path(out).resolve()
    datos = DUT.read_bytes()
    assert blob(datos) == pin
    for ruta, ancla in ANCLAS.items():
        assert blob((ROOT/ruta).read_bytes()) == ancla, ruta
    out.mkdir(parents=True, exist_ok=False)
    destino = out/"gotas"
    anterior = sys.argv
    try:
        sys.argv = [GOTAS, str(destino)]
        g = runpy.run_path(str(ROOT/GOTAS), run_name="auxiliar13")
    finally:
        sys.argv = anterior
    sondas, llamadas, esperados, run = preparar(g,datos.decode("utf-8"))
    for nombre, ruta in (("prior",F12),("hidden",F10),("tabla",F14)):
        (destino/f"esperado-{nombre}.json").write_bytes((ROOT/ruta).read_bytes())
    guardar(destino/"esperado-visible.json", {k:v for k,v in esperados.items() if k.startswith("qa13_")})
    guardar(destino/"esperados.json", esperados)
    for nombre, fuente in sondas.items():
        (destino/(nombre+".wat")).write_text(fuente,encoding="utf-8")

    # Instancia privada de la batería de 96 resultados con el blob exigido por
    # la etapa llamante. El módulo y su ejecución histórica conservan su ancla.
    qa = runpy.run_path(str(ROOT/BASICAS), run_name="auxiliar96")
    assert qa["PIN"] == g["NEW"] == "c24c36b5a02e7d17e58ad943737d7d56c057e516"
    for nombre in ("s","d","c"):
        assert Path(qa[nombre].__file__).resolve().parent == ROOT/"tests"
    bateria = FunctionType(qa["main"].__code__, dict(qa, PIN=pin))
    bateria(out/"basicas")
    assert (out/"basicas/source.wat").read_bytes() == datos

    # Los dos ejecutores fijados imponen 30 s y 1 GiB por comando, en serie.
    run.__globals__["OUT"] = destino
    for nombre in sondas:
        wasm = str(destino/(nombre+".wasm"))
        run("compilar-"+nombre, ["wat2wasm",str(destino/(nombre+".wat")),"-o",wasm])
        run("validar-"+nombre, ["wasm-validate",wasm])
    for clave, (modulo, funcion) in llamadas.items():
        run(clave, ["wasmkit","run",str(destino/(modulo+".wasm")),funcion], esperados[clave])
    registros = [json.loads(x) for x in (destino/"casos.jsonl").read_text().splitlines()]
    assert len(registros) == 31 and all(r["correcto"] and r["salida"] == 0 for r in registros)
    assert DUT.read_bytes() == datos
    resumen = dict(blob=pin, sha256=hashlib.sha256(datos).hexdigest(), anclas=ANCLAS,
                   basicas=96, prior=138, ocultas=21, coeficientes=28, visibles=138,
                   comandos=129, resultado="PASS")
    guardar(out/"resumen.json", resumen)
    return resumen
