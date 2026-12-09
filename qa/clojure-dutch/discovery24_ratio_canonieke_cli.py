"""Controleer het historische invoerarchief en voer de canonieke ratio-CLI uit.
De proceslimieten zijn aanvullend; dit bewijst geen volledige V8-boekhouding.
"""
import hashlib
import io
import json
import pathlib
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
GRENZEN = [
    {"metric": "S", "cap": "5147974", "spent": "5147974", "next": "1"},
    {"metric": "T", "cap": "1557913564106", "spent": "1557913549039", "next": "15068"},
    {"metric": "DP", "cap": "703317", "spent": "703254", "next": "64"},
    {"metric": "L", "cap": "623670479", "spent": "580111068", "next": "43559412"},
]
ENVELOP = {"S": "147457", "T": "1835016", "L": "11010056"}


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
    resource.setrlimit(resource.RLIMIT_CPU, (240, 245))
    resource.setrlimit(resource.RLIMIT_FSIZE, (65536, 65536))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def controleer_resultaat(uit, invoer, map):
    eis(uit.get("status") == "QA_RATIO_CANONIEK_CLI_PASS", "CLI-status")
    eis(uit.get("stage2_accepted") is False and uit.get("numeric_witness") is None, "geen faseaanvaarding")
    eis(uit.get("invoer_bytes") == len(invoer), "invoeromvang")
    eis(uit.get("wortel_sha256") == WORTEL_SHA, "wortelhash")
    eis(uit.get("metrics") == METRIEKEN, "canonieke metrieken")
    eis(uit.get("grenzen") == GRENZEN, "vier afzonderlijke quotumweigeringen")
    eis(uit.get("legacy") == [82, 4995675, 5002652], "historische weigering")
    eis(uit.get("controle") == {
        "vragen": 8035, "uniekeVragen": 504, "blokken": 8031, "controlepunten": 3
    }, "onafhankelijke scalaire controle")
    eis(uit.get("w_component_exact_en_een_onder") == 4, "vier W-componentproeven")
    eis(uit.get("envelop") == {"exact": ENVELOP, "weigeringen": ["S", "T", "L"]}, "parser-/uitvoerenvelop")
    eis(uit.get("geboekt") == ENVELOP, "geboekte envelop")
    voorvoegsels = uit.get("voorvoegsels", [])
    eis(len(voorvoegsels) == 3, "aantal voorvoegsels")
    eis([x.get("p") for x in voorvoegsels] == [81, 82, 520], "voorvoegselposities")
    eis([x.get("sha256") for x in voorvoegsels] == VOORVOEGSEL_SHA, "drie voorvoegselhashes")
    eis([(x.get("label"), x.get("dag")) for x in voorvoegsels] == [(20, 4), (20, 5), (10, 18)], "voorvoegseldata")
    eis((map / "bron.txt").read_text().strip() != "", "branch-HEAD ontbreekt")
    eis((map / "cli_blob_sha.txt").read_text().strip() == "ad9d06ab4caead02ff530e00dfe9aba44910069d", "CLI-blob")
    eis((map / "gekoppelde_blob_sha.txt").read_text().strip() == "9c16be132e8c13a7b7a7cb00573fc934289d9d05", "gekoppelde bron-blob")
    eis((map / "component_blob_sha.txt").read_text().strip() == "d55253fda353f2ac87e97c1cdcdc55892bfde748", "W-component-blob")
    eis((map / "scalar_blob_sha.txt").read_text().strip() == "f580fe97d063d7fceb2bbe7be61138c7c92bee60", "scalaire bron-blob")
    eis((map / "node_version.txt").read_text().strip().startswith("v22."), "Node-versie")


def main():
    eis(len(sys.argv) == 2, "Geef exact één archiefpad op.")
    archiefpad = pathlib.Path(sys.argv[1]).resolve()
    map = archiefpad.parent
    invoer = archief_invoer(archiefpad)
    cli = pathlib.Path(__file__).resolve().with_name("discovery24_ratio_canonieke_cli.mjs")
    uitvoering = subprocess.run(
        ["node", "--max-old-space-size=512", str(cli)],
        input=invoer,
        capture_output=True,
        timeout=250,
        preexec_fn=begrens,
        check=False,
    )
    if uitvoering.returncode:
        sys.stderr.buffer.write(uitvoering.stderr[:4096])
        raise SystemExit(1)
    eis(len(uitvoering.stdout) <= 16384 and not uitvoering.stderr, "uitvoerlimiet of onverwachte stderr")
    resultaat = json.loads(uitvoering.stdout)
    controleer_resultaat(resultaat, invoer, map)
    resultaat.update({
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
        "cpu_limiet_s": 240,
        "wand_limiet_s": 250,
        "v8_heap_limiet_mib": 512,
        "stage2_accepted": False,
    })
    print(json.dumps(resultaat, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
