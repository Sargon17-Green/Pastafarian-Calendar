# Avgrensa samanlikning av sju låste revisjonar, V170–V177.
import hashlib
import json
import pathlib
import re
import resource
import subprocess
import sys
import time

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(10000)
ut = pathlib.Path("sprakprov")
ut.mkdir(exist_ok=True)
revisjonar = {
    "B": "3c8574046fc4b6e2d4f028f9b2c6d953f5759df3",
    "C173": "70e998bc328eed935156bdc723b7f72a6736253a",
    "D173": "a047a9eaf3b3333f2322b967abd06e2466a97229",
    "C172": "4d6fc5f3cbccfd9f69f19892ab483a7e683fc350",
    "D172": "cb62603166a6b72fbbe9eb8aa44a89c9d6c61046",
    "C171": "67691d11d6629a99812d6851379b7ba08f3a1aa6",
    "D171": "4a35be3672854b7cad8e8d918e06287cdd850f1a"
}
vegval = {
    "B": {
        "174": 2
    },
    "C173": {
        "173": 0,
        "174": 2
    },
    "D173": {
        "173": 2,
        "174": 2
    },
    "C172": {
        "172": 0,
        "173": 2,
        "174": 2
    },
    "D172": {
        "172": 2,
        "173": 2,
        "174": 2
    },
    "C171": {
        "171": 0,
        "172": 2,
        "173": 2,
        "174": 2
    },
    "D171": {
        "171": 2,
        "172": 2,
        "173": 2,
        "174": 2
    }
}
fil = "tests/awk_boundary_regression.awk"
grunnfiler = ["src/bigint.awk", "src/normative_oracle.awk",
              "CANONICAL_NAMES_LOCK.sha256", "docs/SOURCE_LANGUAGE_CATALOG.md",
              "src/source_language_catalog.awk", ".github/workflows/canonical-names-lock.yml"]
felt = ["SIXTY_NINTH","SEVENTIETH","SEVENTY_FIRST","SEVENTY_SECOND","SEVENTY_THIRD","SEVENTY_FOURTH","SEVENTY_FIFTH","SEVENTY_SIXTH"]
modul = (1 << 127) - 1

def git(*ord):
    return subprocess.check_output(["git", *ord])

def ein(gammal, ny, tekst):
    if tekst.count(gammal) != 1:
        raise ValueError("Ankeret er ikkje eintydig: " + gammal)
    return tekst.replace(gammal, ny)

def lag_prov(kjelde, namn):
    hovud = kjelde.index("BEGIN {\n")
    start = kjelde.index("    # Overgang frå 169 til 170 siffer ved M=2^127−1 (V170).\n")
    if start <= hovud:
        raise ValueError("Uventa rekkjefølgje")
    prefiks = kjelde[:hovud]
    hale = kjelde[start:]
    inn = ("BEGIN {\n    oracle_init()\n    M=\"" + str(modul) +
           "\"\n    WIDE_HUNDRED_SIXTY_EIGHTH=\"" + str(modul**168) + "\"\n")
    prefiks = ein("    CASES++\n", '    CASES++\n    printf "PROV|%s|%s|%s\\n", label, actual, expected\n', prefiks)
    for tal, val in vegval[namn].items():
        veg = "sprakveg_v" + tal
        ny = "sprakny_v" + tal
        anker = "    if (" + veg + "() == 1) {\n"
        hale = ein(anker, '    printf "VEG|'+tal+'|%d\\n", '+veg+'()\n'+anker+
                   '        print "GAMAL|'+tal+'"\n', hale)
        if val == 2:
            anker = "function " + ny + "() {\n"
            prefiks = ein(anker, anker+'    print "NY|'+tal+'"\n', prefiks)
    potensar = "".join('    printf "POTENS|'+str(n)+'|%s\\n", WIDE_HUNDRED_'+f+'\n'
                       for n,f in enumerate(felt,169))
    hale = ein("    if (FAILURES) {\n", potensar+"    if (FAILURES) {\n", hale)
    return prefiks+inn+hale

def avgrens():
    resource.setrlimit(resource.RLIMIT_AS, (2*1024**3, 2*1024**3))

def lagre(rapport):
    (ut/"rapport.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")

rapport = {}
data = {}
for namn, rev in revisjonar.items():
    for grunnfil in grunnfiler:
        grunnlag = git("show", revisjonar["B"]+":"+grunnfil)
        if git("show",rev+":"+grunnfil) != grunnlag or pathlib.Path(grunnfil).read_bytes()!=grunnlag:
            raise ValueError("Grunnfila vart endra: "+grunnfil)
    if namn != "B":
        endra = git("diff","--name-only",revisjonar["B"],rev).decode().splitlines()
        if endra != [fil]:
            raise ValueError("Uventa endra filer")
    kjelde = git("show", rev+":"+fil).decode("utf-8")
    prov = lag_prov(kjelde, namn)
    p = ut/(namn+".awk")
    p.write_text(prov,encoding="utf-8")
    tid = time.monotonic()
    try:
        k = subprocess.run(["awk","-f",grunnfiler[0],"-f",grunnfiler[1],"-f",str(p)],
                           capture_output=True,timeout=1200,preexec_fn=avgrens)
        stdout, stderr, kode = k.stdout,k.stderr,k.returncode
    except subprocess.TimeoutExpired as e:
        stdout, stderr, kode = e.stdout or b"",e.stderr or b"",124
    (ut/(namn+".ut")).write_bytes(stdout)
    (ut/(namn+".feil")).write_bytes(stderr)
    linjer = stdout.decode("utf-8").splitlines()
    rader = [l.split("|",3)[1:] for l in linjer if l.startswith("PROV|")]
    potensar = [l for l in linjer if l.startswith("POTENS|")]
    merke = [l for l in linjer if l.startswith(("VEG|","GAMAL|","NY|"))]
    venta_merke = []
    for tal,val in sorted(vegval[namn].items(),key=lambda x:int(x[0])):
        venta_merke.append("VEG|"+tal+"|"+str(val))
        if val==2: venta_merke.append("NY|"+tal)
    venta_tal = 28 if namn.startswith("C") else 32
    rapport[namn] = {"revisjon":rev,"sekund":round(time.monotonic()-tid,3),
                     "status":kode,"prover":len(rader),"vegmerke":merke,
                     "sha256_kjelde":hashlib.sha256(kjelde.encode()).hexdigest(),
                     "sha256_ut":hashlib.sha256(stdout).hexdigest()}
    lagre(rapport)
    print(namn,rapport[namn],flush=True)
    if kode!=0 or stderr or len(rader)!=venta_tal or any(len(r)!=3 or r[1]!=r[2] for r in rader):
        raise ValueError("Mislykka gjennomføring: "+namn)
    if merke!=venta_merke:
        raise ValueError("Uventa vegmerke: "+namn)
    if potensar!=["POTENS|"+str(n)+"|"+str(modul**n) for n in range(169,177)]:
        raise ValueError("Potensane samsvarar ikkje med heiltalsrekninga: "+namn)
    if linjer[-1]!="BESTÅTT: "+str(venta_tal)+" innebygde AWK-grensepåstandar":
        raise ValueError("Uventa sluttmelding: "+namn)
    data[namn]=rader
    if namn=="B":
        continue
    venta = data["B"]
    if namn.startswith("C"):
        i=(int(namn[1:])-170)*4
        venta=venta[:i]+venta[i+4:]
    if rader!=venta:
        raise ValueError("Prøveradene samsvarar ikkje: "+namn)
rapport["samanlikning"]={"revisjonar":7,"prover":212,"potensar":56,"omfang":"V170–V177"}
lagre(rapport)
print("Alle avgrensa samanlikningar er godkjende.")
