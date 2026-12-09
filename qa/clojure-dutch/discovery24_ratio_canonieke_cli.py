"""Controleer het historische invoerarchief en voer de canonieke ratio-CLI uit.
De proceslimieten zijn aanvullend; de logische L-voorraad is geen RSS-meting.
"""
import hashlib
import io
import json
import pathlib
import os
import resource
import subprocess
import sys
import zipfile

ARCHIEF_SHA = "6248274e28c22d33d0d97985ab3444e7c541cb12c1580e7878ab21b39617a636"
BRON_SHA = "f7bdac4b655942e05a240c2f3277403f0862e675"
PROJECT = "PC-BRANCH-CLOJURE-DUTCH"
WORTEL_SHA = "e691b2b2e4b0d847a8cb62fb74357d6a7adf1cefeed7f3f9cb90daa637b8c336"
VOORVOEGSEL_SHA = [
    "2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a",
    "3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219",
    "65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b",
]
METRIEKEN = {"S": "5147975", "T": "1557913564107", "DP": "703318", "L": "623670480"}
GEDEELDE_METRIEKEN = {"S": "5295432", "T": "1557915399123", "DP": "703318", "L": "634680536"}
GRENZEN = [
    {"metric": "S", "cap": "5295431", "spent": "5295431", "next": "1"},
    {"metric": "T", "cap": "1557915399122", "spent": "1557915384055", "next": "15068"},
    {"metric": "DP", "cap": "703317", "spent": "703254", "next": "64"},
    {"metric": "L", "cap": "634680535", "spent": "591121124", "next": "43559412"},
]
ENVELOP = {"S": "147457", "T": "1835016", "L": "11010056"}
VOORRAAD_MODEL = "conservatief: invoer-, parser- en uitvoerenvelop vooraf gereserveerd tijdens de kernfase; L is logische voorraad, geen RSS- of V8-meting"
GEINTEGREERDE_W = {"metric": "W", "exact_cap": 17431, "cap": "17430", "spent": "0", "next": "17431"}


def eis(voorwaarde, melding):
    if not voorwaarde:
        raise ValueError(melding)


def archief_invoer(pad):
    with pathlib.Path(pad).open("rb") as bestand:
        ruwe = bestand.read(12462)
    eis(len(ruwe) == 12461, "archiefgrootte")
    eis(hashlib.sha256(ruwe).hexdigest() == ARCHIEF_SHA, "archiefhash")
    with zipfile.ZipFile(io.BytesIO(ruwe)) as archief:
        verwacht = {
            "discovery24_canonical_dp_input.json",
            "discovery24_canonical_dp_result.json",
            "discovery24_dp_python_selftest.log",
        }
        eis(set(archief.namelist()) == verwacht and len(archief.infolist()) == 3, "archiefleden")
        eis(sum(lid.file_size for lid in archief.infolist()) <= 65536, "uitpakgrens")
        eis(archief.testzip() is None, "CRC")
        invoer = archief.read("discovery24_canonical_dp_input.json")
        a = json.loads(invoer)
        b = json.loads(archief.read("discovery24_canonical_dp_result.json"))
    eis(a["project_id"] == b["project_id"] == PROJECT, "projectidentiteit")
    eis(a["source_sha"] == b["source_sha"] == BRON_SHA, "historische bronidentiteit")
    eis(a["profile"] == b["profile"], "profielverschil")
    eis(a["weaving_rank"] == b["weaving_rank"] == a["production_weaving_rank"], "rangverschil")
    eis(a["weaving_total"] == b["production_weaving_total"], "wortelverschil")
    eis(b["status"] == "DP_FEASIBILITY_UNPROVEN", "historische status")
    eis(b["numeric_witness_emitted"] is False and b["stage2_accepted"] is False, "historische toelating")
    return invoer


def begrens():
    resource.setrlimit(resource.RLIMIT_CPU, (360, 365))
    resource.setrlimit(resource.RLIMIT_FSIZE, (65536, 65536))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def controleer_resultaat(uit, invoer, map):
    eis(uit.get("status") == "QA_RATIO_CANONIEK_CLI_PASS", "CLI-status")
    eis(uit.get("stage2_accepted") is False and uit.get("numeric_witness") is None, "geen faseaanvaarding")
    eis(uit.get("invoer_bytes") == len(invoer), "invoeromvang")
    eis(uit.get("wortel_sha256") == WORTEL_SHA, "wortelhash")
    eis(uit.get("metrics") == METRIEKEN, "canonieke metrieken")
    eis(uit.get("gedeelde_metrics") == GEDEELDE_METRIEKEN, "gedeelde metrieken")
    eis(uit.get("gedeelde_voorraad") == {
        "precharge": ENVELOP, "metrics": GEDEELDE_METRIEKEN, "model": VOORRAAD_MODEL
    }, "gedeelde parser-/uitvoervoorraad")
    eis(uit.get("ratioW_exact_cap") == 17431 and uit.get("ratioW_max") == 17431, "ratio-W exact")
    eis(uit.get("maxW") == 17566 and uit.get("ratioPeak_bits") == "35438", "W- en piekmetingen")
    eis(uit.get("geintegreerde_W_weigering") == GEINTEGREERDE_W, "geïntegreerde W-weigering")
    eis(uit.get("grenzen") == GRENZEN, "vier gecombineerde quotumweigeringen")
    eis(uit.get("legacy") == [82, 4995675, 5002652], "historische weigering")
    eis(uit.get("controle") == {
        "vragen": 8035, "uniekeVragen": 504, "blokken": 8031, "controlepunten": 3
    }, "onafhankelijke scalaire controle")
    eis(uit.get("w_component_exact_en_een_onder") == 4, "vier W-componentproeven")
    eis(uit.get("envelop") == {"exact": ENVELOP, "weigeringen": ["S", "T", "L"]}, "envelopproeven")
    eis(uit.get("geboekt") == ENVELOP, "envelopboeking")
    voorvoegsels = uit.get("voorvoegsels", [])
    eis(len(voorvoegsels) == 3, "aantal voorvoegsels")
    eis([x.get("p") for x in voorvoegsels] == [81, 82, 520], "voorvoegselposities")
    eis([x.get("sha256") for x in voorvoegsels] == VOORVOEGSEL_SHA, "drie voorvoegselhashes")
    eis([(x.get("label"), x.get("dag")) for x in voorvoegsels] == [(20, 4), (20, 5), (10, 18)], "voorvoegseldata")
    branch_sha = (map / "bron.txt").read_text().strip()
    eis(len(branch_sha) == 40 and all(c in "0123456789abcdef" for c in branch_sha), "branch-HEAD-SHA")
    eis((map / "cli_blob_sha.txt").read_text().strip() == "f76406e3b6467c3259afd03b843354ee04b2af09", "CLI-blob")
    eis((map / "gekoppelde_blob_sha.txt").read_text().strip() == "9ebeac6421753bee28cb565d14d4f786f431ba5f", "gekoppelde bron-blob")
    eis((map / "component_blob_sha.txt").read_text().strip() == "d55253fda353f2ac87e97c1cdcdc55892bfde748", "W-component-blob")
    eis((map / "scalar_blob_sha.txt").read_text().strip() == "f580fe97d063d7fceb2bbe7be61138c7c92bee60", "scalaire bron-blob")
    eis((map / "node_version.txt").read_text().strip().startswith("v22."), "Node-versie")


def main():
    eis(len(sys.argv) == 2, "Geef exact één archiefpad op.")
    archiefpad = pathlib.Path(sys.argv[1]).resolve()
    map = archiefpad.parent
    invoer = archief_invoer(archiefpad)
    cli = pathlib.Path(__file__).resolve().with_name("discovery24_ratio_canonieke_cli.mjs")
    meetpad = map / "v8_meetpunten.jsonl"
    levenspad = map / "levensduur.json"
    eis(not meetpad.exists() and not levenspad.exists(), "meetbestand bestaat al")
    uitvoering = subprocess.run(
        ["node", "--max-old-space-size=512", str(cli)],
        input=invoer,
        env={**os.environ, "PC_RATIO_MEETPAD": str(meetpad), "PC_RATIO_LEVENSPAD": str(levenspad)},
        capture_output=True,
        timeout=370,
        preexec_fn=begrens,
        check=False,
    )
    (map / "node_resultaat.json").write_bytes(uitvoering.stdout)
    (map / "node_stderr.log").write_bytes(uitvoering.stderr)
    if uitvoering.returncode:
        sys.stderr.buffer.write(uitvoering.stderr[:4096])
        raise SystemExit(1)
    eis(len(uitvoering.stdout) <= 16384 and not uitvoering.stderr, "uitvoerlimiet of onverwachte stderr")
    eis(hashlib.sha256(uitvoering.stdout).hexdigest() == "db9402823d002e4438dfd02eeedd9d8bc950292bc41d9c744ad695c308ba19b7", "gewijzigde canonieke uitvoer")
    resultaat = json.loads(uitvoering.stdout)
    controleer_resultaat(resultaat, invoer, map)
    meetbytes = meetpad.read_bytes()
    eis(len(meetbytes) <= 16384, "telemetrieomvang")
    metingen = [json.loads(regel) for regel in meetbytes.splitlines()]
    fasen = ["begin", "invoer", "parser", "kern_voor", "kern_na", "scalair_voor", "scalair_na",
             "weigering_S", "weigering_T", "weigering_DP", "weigering_L",
             "ratio_W_voor", "ratio_W_na", "component_W_na", "einde"]
    eis([m["fase"] for m in metingen] == fasen, "meetpuntvolgorde")
    vorige_tijd = -1
    vorige_rss = 0
    limiet = metingen[0]["heap_size_limit"]
    for m in metingen:
        for k in ("rss", "heapUsed", "heapTotal", "external", "arrayBuffers", "heap_size_limit", "maxRSS_KiB"):
            eis(type(m[k]) is int and m[k] >= 0, "ongeldige meting " + k)
        tijd = int(m["ns"])
        eis(tijd > vorige_tijd and m["maxRSS_KiB"] >= vorige_rss, "niet-monotone tijd of RSS-piek")
        eis(0 < m["heapUsed"] <= m["heapTotal"] <= limiet and m["heap_size_limit"] == limiet, "heapgrens")
        eis(m["rss"] <= 1073741824 and m["maxRSS_KiB"] * 1024 <= 1073741824, "RSS-grens")
        vorige_tijd, vorige_rss = tijd, m["maxRSS_KiB"]
    eis(512 * 2**20 <= limiet <= 640 * 2**20, "onverwachte V8-heaplimiet")
    samenvatting = {
        "meetpunten": len(metingen), "eenheid": "bytes behalve maxRSS_KiB en ns",
        "maxima_op_meetpunten": {k: max(m[k] for m in metingen) for k in
            ("rss", "heapUsed", "heapTotal", "external", "arrayBuffers")},
        "proces_RSS_piek_bytes": vorige_rss * 1024, "heap_size_limit": limiet,
        "logische_L_bytes": int(GEDEELDE_METRIEKEN["L"]) // 8,
        "logische_envelop_bytes": int(ENVELOP["L"]) // 8,
        "telemetrie_sha256": hashlib.sha256(meetbytes).hexdigest(),
        "geen_doorlopende_heap_piekmeting": True
    }
    (map / "v8_samenvatting.json").write_text(json.dumps(samenvatting, sort_keys=True) + "\n")
    # Onafhankelijke herberekening van het vaste model en iedere journaalmutatie.
    ruwe_levensduur = levenspad.read_bytes()
    eis(len(ruwe_levensduur) <= 32768, "levensduurbewijsomvang")
    lv = json.loads(ruwe_levensduur)
    meta = 512 + 32 * (64 + 32 * 16)
    interval = 2 * (4096 + 64) + 64
    s = {"gedeeld": 512 + 64 * (520 + 3) + meta,
         "h": 1024 + interval + 3 * (2 * interval + 64 * (33 + 8)),
         "x": 1024 + 7 * (85722 + 64) + 2 * meta}
    cap = 2*s["gedeeld"] + s["h"] + 2*s["x"]
    eis(lv["status"] == "QA_LEVENSDUUR_PASS" and lv["oracle_buiten_meter"] is True and lv["oude_L_ongewijzigd"] is True, "levensduurstatus")
    eis(lv["proef"]["cap"] == cap, "grensberekening")
    def herleid(b, grens):
        actief = {}
        stand = piek = 0
        eis(b["cap"] == grens and b["specificatie"] == s, "levensduurspecificatie")
        for r in b["gebeurtenissen"]:
            sleutel = r["sleutel"]
            eigenaar, k = sleutel.split("/")
            eis(k in s and r["delta"] == s[k], "slotomvang")
            if r["actie"] == "boek":
                eis(sleutel not in actief, "dubbele boeking")
                actief[sleutel] = s[k]
                stand += s[k]
            else:
                eis(r["actie"] == "los" and actief.pop(sleutel, None) == s[k], "vrijgave")
                stand -= s[k]
            eis(0 <= stand <= grens and stand == r["stand"], "journaalstand")
            piek = max(piek, stand)
        eis(not actief and stand == b["stand"] == 0 and b["eigenaars"] == [] and piek == b["piek"], "eindstand")
        return piek, stand, list(actief.keys())
    eis(herleid(lv["werkelijk"], cap) == (cap, 0, []), "werkelijke exacte piek")
    eis(herleid(lv["proef"]["exact"], cap) == (cap, 0, []), "synthetische exacte piek")
    eis(herleid(lv["proef"]["na_weigering"], cap-1) == (cap-s["x"], 0, []), "synthetische piek voor weigering")
    eis(lv["proef"]["weigering"] == {"metric":"LEVENS_L","cap":cap-1,"spent":cap-s["x"],"next":s["x"],"werk_uitgevoerd":False}, "weigering vóór werk")
    gebeurtenissen = lv["werkelijk"]["gebeurtenissen"]
    eis([r["sleutel"] for r in gebeurtenissen if r["actie"] == "boek" and r["sleutel"].endswith("/gedeeld")] == [k+"/gedeeld" for k in ("hoofd","S","T","DP","L","W")], "zes aanroepen")
    eis(gebeurtenissen[-2]["sleutel"] == "hoofd/x" and gebeurtenissen[-1]["sleutel"] == "hoofd/gedeeld", "hoofduitkomst blijft gereserveerd")
    ids = ["hoofd", "S", "T", "DP", "L", "W"]
    for ident in ids:
        for soort in ("gedeeld", "h", "x"):
            geboekt = sum(r["actie"] == "boek" and r["sleutel"] == ident + "/" + soort for r in gebeurtenissen)
            vrijgegeven = sum(r["actie"] == "los" and r["sleutel"] == ident + "/" + soort for r in gebeurtenissen)
            eis(geboekt == vrijgegeven == 1, "volledige aanroepvrijgave " + ident + "/" + soort)
    obs = lv["werkelijk"]["observaties"]
    for ident in ids:
        compact = [o for o in obs if o["id"] == ident and o["fase"] == "compact"]
        eis(len(compact) == 1, "compacte werkmeting " + ident)
        c = compact[0]
        eis(int(c["peakL"]) >= int(c["handoffL"]) > 0 and c["rowsAfter"] == 0 and c["cacheAfter"] == 0,
            "compacte tijdelijke voorraad " + ident)
    exact_obs = [o for o in obs if o["id"] == "hoofd" and o["fase"] == "exact"]
    eis(len(exact_obs) == 1, "exacte hoofdmeting")
    xobs = exact_obs[0]
    eis(int(xobs["peakL"]) >= int(xobs["handoffL"]) > 0 and xobs["rowsAfter"] == 0 and xobs["cacheAfter"] == 0,
        "exacte tijdelijke voorraad")
    for ident in ids[1:]:
        mislukt = [o for o in obs if o["id"] == ident and o.get("status") == "weigering"]
        eis(len(mislukt) == 1 and mislukt[0]["fase"] == "exact" and mislukt[0]["metric"] == ident,
            "exacte faseweigering " + ident)
        l = mislukt[0]["logicalL"]
        eis(isinstance(l, dict) and 0 <= int(l["live"]) <= int(l["peak"]) <= int(l["cap"]),
            "logische tijdelijke voorraad bij weigering " + ident)
    ge = lv["geintegreerde_weigering"]
    verwacht_behouden = s["gedeeld"] + s["x"]
    verwacht_spent = verwacht_behouden + s["gedeeld"] + s["h"]
    eis(ge["cap"] == cap-1, "geintegreerde één-onder-cap")
    eis(ge["weigering"] == {"metric": "LEVENS_L", "cap": cap-1, "spent": verwacht_spent,
                             "next": s["x"], "numeric_witness": None}, "geintegreerde weigering")
    eis(ge["compacte_fase_uitgevoerd"] is True and ge["exacte_fase_begonnen"] is False
        and ge["exacte_boeking"] is False, "weigering vóór exacte fase")
    gc = ge["compacte_observatie"]
    eis(gc["id"] == "een-onder" and gc["fase"] == "compact"
        and int(gc["peakL"]) >= int(gc["handoffL"]) > 0
        and gc["rowsAfter"] == 0 and gc["cacheAfter"] == 0, "tijdelijk werk één-onder")
    eis(ge["voor_vrijgave"] == {"stand": verwacht_behouden, "piek": verwacht_spent,
                                 "eigenaars": ["basis/gedeeld", "basis/x"]}, "basis blijft behouden")
    eis(herleid(ge["na_vrijgave"], cap-1) == (verwacht_spent, 0, []), "geïntegreerde opruiming")
    ge_obs = ge["na_vrijgave"]["observaties"]
    eis(sum(o["id"] == "een-onder" and o["fase"] == "compact" for o in ge_obs) == 1
        and sum(o["id"] == "een-onder" and o["fase"] == "exact" for o in ge_obs) == 0,
        "geen exacte fase bij één-onder")
    ge_fail = [o for o in ge_obs if o["id"] == "een-onder" and o.get("status") == "weigering"]
    eis(len(ge_fail) == 1 and ge_fail[0]["fase"] == "levensduur"
        and ge_fail[0]["metric"] == "LEVENS_L", "geïntegreerd weigeringsbewijs")
    eis((map / "levensduur_blob_sha.txt").read_text().strip() == "fbd8ce6bd4d5e0b03b6a7886cc9b805bc1deaffb", "levensduurblob")
    cgroup = {"status":"niet_beschikbaar"}
    try:
        regel = next(x for x in pathlib.Path("/proc/self/cgroup").read_text().splitlines() if x.startswith("0::"))
        cg = pathlib.Path("/sys/fs/cgroup") / regel[3:].lstrip("/")
        peak = int((cg / "memory.peak").read_text().strip())
        stat = (cg / "memory.stat").read_text()
        eis(0 < peak <= 1073741824 and len(stat) <= 16384, "cgroupgrens")
        (map / "cgroup_memory.stat").write_text(stat)
        cgroup = {"status":"gemeten_voor_afsluiting","memory_peak_bytes":peak,"memory_stat_sha256":hashlib.sha256(stat.encode()).hexdigest()}
    except (OSError, StopIteration):
        pass
    (map / "cgroup_samenvatting.json").write_text(json.dumps(cgroup, sort_keys=True)+"\n")
    resultaat.update({
        "levensduur": {"cap_bits":cap,"piek_bits":lv["werkelijk"]["piek"],"stand_bits":0,
                       "weigering":lv["proef"]["weigering"],"sha256":hashlib.sha256(ruwe_levensduur).hexdigest()},
        "cgroup": cgroup,
        "v8_telemetrie": samenvatting,
        "archief_sha256": ARCHIEF_SHA,
        "archief_crc": "3/3",
        "historische_bron_sha": BRON_SHA,
        "branch_head_sha": (map / "bron.txt").read_text().strip(),
        "cli_blob_sha": (map / "cli_blob_sha.txt").read_text().strip(),
        "gekoppelde_blob_sha": (map / "gekoppelde_blob_sha.txt").read_text().strip(),
        "component_blob_sha": (map / "component_blob_sha.txt").read_text().strip(),
        "scalar_blob_sha": (map / "scalar_blob_sha.txt").read_text().strip(),
        "node_version": (map / "node_version.txt").read_text().strip(),
        "resultaat_sha256": hashlib.sha256(uitvoering.stdout).hexdigest(),
        "node_exit": uitvoering.returncode,
        "cpu_limiet_s": 360,
        "wand_limiet_s": 370,
        "v8_heap_limiet_mib": 512,
        "stage2_accepted": False,
    })
    print(json.dumps(resultaat, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
