# Avgrensa samanlikning av sju låste revisjonar, V164–V177.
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
    "B": "f8a0d4240d7bf512a3132eaf028e9bd8609c522d",
    "C167": "13806e67d83a1ffc7b61167be85c2bd2993dd9c4",
    "D167": "5057cdc81ad0a40e5ee8222a4a72247215def664",
    "C166": "1895dc2a181819e36840380cb65c7273f7c2f4f0",
    "D166": "11d93f8a2bd6de5831075a320c7542c3baeaf01e",
    "C165": "ab8936361cfa62b98a3b5c0682a476b1e5098513",
    "D165": "2a240c967d6f6da097008134ac55b57ad6c9f3b9"
}
vegval = {
    "B": {"168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "C167": {"167": 0, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "D167": {"167": 2, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "C166": {"166": 0, "167": 2, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "D166": {"166": 2, "167": 2, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "C165": {"165": 0, "166": 2, "167": 2, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2},
    "D165": {"165": 2, "166": 2, "167": 2, "168": 2, "169": 2, "170": 2, "171": 2, "172": 2, "173": 2, "174": 2}
}
fil = "tests/awk_boundary_regression.awk"
grunnfiler = ["src/bigint.awk", "src/normative_oracle.awk",
              "CANONICAL_NAMES_LOCK.sha256", "docs/SOURCE_LANGUAGE_CATALOG.md",
              "src/source_language_catalog.awk", ".github/workflows/canonical-names-lock.yml"]
felt = ["SIXTY_THIRD","SIXTY_FOURTH","SIXTY_FIFTH","SIXTY_SIXTH","SIXTY_SEVENTH","SIXTY_EIGHTH","SIXTY_NINTH","SEVENTIETH","SEVENTY_FIRST","SEVENTY_SECOND","SEVENTY_THIRD","SEVENTY_FOURTH","SEVENTY_FIFTH","SEVENTY_SIXTH"]
modul = (1 << 127) - 1

def git(*ord):
    return subprocess.check_output(["git", *ord])

def ein(gammal, ny, tekst):
    if tekst.count(gammal) != 1:
        raise ValueError("Ankeret er ikkje eintydig: " + gammal)
    return tekst.replace(gammal, ny)

def lag_prov(kjelde, namn):
    hovud = kjelde.index("BEGIN {\n")
    start = kjelde.index("    # Overgang frå 163 til 164 siffer ved M=2^127−1 (V164).\n")
    if start <= hovud:
        raise ValueError("Uventa rekkjefølgje")
    prefiks = kjelde[:hovud]
    hale = kjelde[start:]
    inn = ("BEGIN {\n    oracle_init()\n    M=\"" + str(modul) +
           "\"\n    WIDE_HUNDRED_SIXTY_SECOND=\"" + str(modul**162) + "\"\n")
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
                       for n,f in enumerate(felt,166))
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
                           capture_output=True,timeout=1500,preexec_fn=avgrens)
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
    venta_tal = 52 if namn.startswith("C") else 56
    rapport[namn] = {"revisjon":rev,"sekund":round(time.monotonic()-tid,3),
                     "status":kode,"prover":len(rader),"vegmerke":merke,
                     "sha256_kjelde":hashlib.sha256(kjelde.encode()).hexdigest(),
                     "sha256_ut":hashlib.sha256(stdout).hexdigest()}
    lagre(rapport)
    print(namn,rapport[namn],flush=True)
    if kode!=0 or stderr or len(rader)!=venta_tal or any(len(r)!=3 or r[1]!=r[2] for r in rader):
        raise ValueError("Mislykka gjennomføring: "+namn)
    uavhengige = []
    for n in range(163,177):
        if namn.startswith("C") and n == int(namn[1:])-1:
            continue
        grense = modul**n - sum((n-i)*modul**i for i in range(n))
        bakover = modul**n - sum(i*modul**i for i in range(1,n)) - modul + n + 1
        omslag = modul - (n-1) + sum((i-1)*modul**i for i in range(2,n))
        uavhengige.extend(map(str,(grense,1,bakover,omslag)))
    if [r[1] for r in rader] != uavhengige:
        raise ValueError("Prøveradene samsvarar ikkje med uavhengig heiltalsrekning: "+namn)
    if merke!=venta_merke:
        raise ValueError("Uventa vegmerke: "+namn)
    if potensar!=["POTENS|"+str(n)+"|"+str(modul**n) for n in range(163,177)]:
        raise ValueError("Potensane samsvarar ikkje med heiltalsrekninga: "+namn)
    if linjer[-1]!="BESTÅTT: "+str(venta_tal)+" innebygde AWK-grensepåstandar":
        raise ValueError("Uventa sluttmelding: "+namn)
    data[namn]=rader
    if namn=="B":
        continue
    venta = data["B"]
    if namn.startswith("C"):
        i=(int(namn[1:])-164)*4
        venta=venta[:i]+venta[i+4:]
    if rader!=venta:
        raise ValueError("Prøveradene samsvarar ikkje: "+namn)
rapport["samanlikning"]={"revisjonar":7,"prover":380,"potensar":98,"omfang":"V164–V177"}
lagre(rapport)
print("Alle avgrensa samanlikningar er godkjende.")
