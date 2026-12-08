# Avgrensa måling av vegval og rekneresultat; ikkje eit nytt godkjenningskrav.
import hashlib
import json
import pathlib
import subprocess
import time
import sys

# Den avgrensa potensen har fleire enn 4300 desimalsiffer.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(10000)

ut = pathlib.Path("sprakprov")
ut.mkdir(exist_ok=True)
revisjonar = {
    "B": "96c5db5e46cbd73d4790a8632da630a9f1ed8fb0",
    "C": "5db57961cda847f6ef2b4f25b6c230aadef77db7",
    "D": "c52be53a217697f2cb817e9cc1a0139f560d08ce",
}
fil = "tests/awk_boundary_regression.awk"
grunnfiler = ["src/bigint.awk", "src/normative_oracle.awk",
              "CANONICAL_NAMES_LOCK.sha256", "docs/SOURCE_LANGUAGE_CATALOG.md",
              "src/source_language_catalog.awk", ".github/workflows/canonical-names-lock.yml"]
def git(*ord):
    return subprocess.check_output(["git", *ord])
def tekst(rev, namn):
    return git("show", rev + ":" + namn).decode("utf-8")
def ein(gammal, ny, tekst):
    if tekst.count(gammal) != 1:
        raise ValueError("Ankeret er ikkje eintydig: " + gammal)
    return tekst.replace(gammal, ny)
def lag_prov(kjelde, veg):
    hovud = kjelde.index("BEGIN {\n")
    start = kjelde.index("    # 172-digit to 173-digit transition at M=2^127-1 (V173).")
    if start <= hovud:
        raise ValueError("Uventa rekkjefølgje")
    # Start med eit uavhengig rekna M^171 og køyr V173 uendra før V174.
    modulus = (1 << 127) - 1
    prefiks = kjelde[:hovud]
    hale = kjelde[start:]
    inn = ("BEGIN {\n    oracle_init()\n    M=\"" + str(modulus) +
           "\"\n    WIDE_HUNDRED_SEVENTY_FIRST=\"" + str(modulus**171) + "\"\n")
    prefiks = ein("    CASES++\n", '    CASES++\n    printf "PROV|%s|%s|%s\\n", label, actual, expected\n', prefiks)
    if veg != "B":
        hale = ein("    if (sprakveg_v174() == 1) {\n",
                    '    printf "VEG|%d\\n", sprakveg_v174()\n    if (sprakveg_v174() == 1) {\n        print "GAMAL|1"\n', hale)
    if veg == "D":
        prefiks = ein("function sprakny_v174() {\n",
                       'function sprakny_v174() {\n    print "NY|1"\n', prefiks)
    for tal, namn in [(174, "FOURTH"), (175, "FIFTH")]:
        linjer = [l for l in hale.splitlines() if l.startswith("    WIDE_HUNDRED_SEVENTY_" + namn + "=")]
        if len(linjer) != 1:
            raise ValueError("Uventa potens")
        l = linjer[0]
        hale = ein(l+"\n", l+'\n    printf "POTENS|'+str(tal)+'|%s\\n", WIDE_HUNDRED_SEVENTY_'+namn+'\n', hale)
    return prefiks+inn+hale

for veg, rev in revisjonar.items():
    for namn in grunnfiler:
        if git("show", rev+":"+namn) != git("show", revisjonar["B"]+":"+namn):
            raise ValueError("Grunnfila vart endra: "+namn)
    if veg != "B":
        endra = git("diff", "--name-only", revisjonar["B"], rev).decode().splitlines()
        if endra != [fil]:
            raise ValueError("Uventa endra filer")

rapport = {}
data = {}
for veg, rev in revisjonar.items():
    kjelde = tekst(rev, fil)
    prov = lag_prov(kjelde, veg)
    p = ut / (veg+".awk")
    p.write_text(prov, encoding="utf-8")
    tid = time.monotonic()
    try:
        k = subprocess.run(["awk", "-f", grunnfiler[0], "-f", grunnfiler[1], "-f", str(p)],
                           capture_output=True, timeout=600)
        stdout, stderr, kode = k.stdout, k.stderr, k.returncode
    except subprocess.TimeoutExpired as e:
        stdout, stderr, kode = e.stdout or b"", e.stderr or b"", 124
    (ut/(veg+".ut")).write_bytes(stdout)
    (ut/(veg+".feil")).write_bytes(stderr)
    linjer = stdout.decode("utf-8").splitlines()
    rader = [l.split("|",3)[1:] for l in linjer if l.startswith("PROV|")]
    potensar = [l for l in linjer if l.startswith("POTENS|")]
    vegmerke = [l for l in linjer if l.startswith(("VEG|","GAMAL|","NY|"))]
    rapport[veg] = {"revisjon":rev, "sekund":round(time.monotonic()-tid,3),
                    "status":kode, "prover":len(rader), "vegmerke":vegmerke,
                    "sha256_kjelde":hashlib.sha256(kjelde.encode()).hexdigest(),
                    "sha256_ut":hashlib.sha256(stdout).hexdigest()}
    data[veg] = (rader,potensar,vegmerke)
    (ut/"rapport.json").write_text(json.dumps(rapport,ensure_ascii=False,indent=2),encoding="utf-8")
    print(veg,rapport[veg],flush=True)
    if kode != 0 or any(len(r)!=3 or r[1]!=r[2] for r in rader):
        raise ValueError("Mislykka gjennomføring: "+veg)
    if len(rader) != (12 if veg=="C" else 16):
        raise ValueError("Feil tal på prøver: "+veg)

b,c,d = (data[k] for k in ("B","C","D"))
omsetjing = {
    "wide original 173-digit boundary":"vid opphavleg 173-siffergrense",
    "wide original 174-digit forward rejection":"vid opphavleg 174-siffer avvising framover",
    "wide original 174-digit backward acceptance":"vid opphavleg 174-siffer godkjenning bakover",
    "wide original 174-digit forward wrap":"vid opphavleg 174-siffer omslag framover"
}
venta_d = [([omsetjing.get(r[0],r[0])]+r[1:]) if 4<=i<8 else r
           for i,r in enumerate(b[0])]
if c[0] != b[0][:4]+b[0][8:] or d[0] != venta_d:
    raise ValueError("Prøveradene er ikkje identiske")
if not (b[1]==c[1]==d[1] and len(b[1])==2):
    raise ValueError("Potensane er ikkje identiske")
if b[2]!=[] or c[2]!=["VEG|0"] or d[2]!=["VEG|2","NY|1"]:
    raise ValueError("Vegmerka er ikkje som venta")
rapport["samanlikning"] = {"B_C":12,"B_D":16,"potensar":2,"gamalt_vegval":0,
                           "nytt_vegval":1,"omfang":"V173–V176"}
(ut/"rapport.json").write_text(json.dumps(rapport,ensure_ascii=False,indent=2),encoding="utf-8")
print("Alle avgrensa samanlikningar er godkjende.")
