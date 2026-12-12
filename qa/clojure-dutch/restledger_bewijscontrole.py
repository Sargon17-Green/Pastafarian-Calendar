#!/usr/bin/env python3
"""Controleer de vastgezette oorspronkelijke ZIP's zonder uitvoering van ingesloten code.
Python 3.11+, geef een map met <artefact-ID>.zip en de afzonderlijke modeluitvoer op.
"""
import hashlib
import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path

if not __debug__:
    raise RuntimeError("Validatie vereist, gebruik geen -O")
sys.set_int_max_str_digits(25000)
PINNEN = {
    "16556535272": [
        "60520047b83bdc66292785abd3c985e3852bcdf579a15d65bb2403c2dba03e58",
        3103,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-next-first-48845088074"
    ],
    "16556430652": [
        "0bd69a76437fd7f9e76f6c0b6a2dc65d9a580c1febb5d0ac757e820cd6b44da4",
        59417,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-base-middle-48845088074"
    ],
    "16556216567": [
        "893830e6a21625e6a067860a40776bafc4900208e01087460eec4e6371adc706",
        26542,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-shifted-minus-23-48845088074"
    ],
    "16556150755": [
        "3818dd849d34eb574bb20cb34e2831793b52c6328714f73e034d0f3cba72ab5f",
        3055,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-base-first-48845088074"
    ],
    "16556145918": [
        "b9376790e0c4e1d8703509f4373724fd863afa26c4bc69ad32c683a7204220db",
        3071,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-previous-last-48845088074"
    ],
    "16555486622": [
        "0ab21cb910cdaa9c02286757881a9fd3639c7c20f0380a11ecb429a3f1cdbd21",
        3067,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-base-last-48845088074"
    ],
    "16554964975": [
        "674917681be13dbbf8c21835806134ce25898f55f8c65388773bbac29c288db5",
        19043,
        "e6cbefed912e93877db151129c2bbc8dfa052d83",
        48845088074,
        "discovery24-v1-shifted-plus-17-48845088074"
    ],
    "16618845464": [
        "4f46aefe49ec4d6c5f432636f6444449961c27b85ef8dc2fed20f1b2e13912a7",
        3113,
        "39783ed59f396bb77b370bfea537a7b314b34bd1",
        48978584282,
        "restledger-v3-small-48978584282"
    ],
    "16618811056": [
        "d0a610696ca2b410955f846d2a04ace6b800ac6410f83af43a62000dcca95857",
        18807,
        "39783ed59f396bb77b370bfea537a7b314b34bd1",
        48978584282,
        "restledger-v3-minus-48978584282"
    ],
    "16618810835": [
        "1431c62a19ce45139568291b88bba6461c2a3158ccd9fbf0820a6c0b6d04a03d",
        26716,
        "39783ed59f396bb77b370bfea537a7b314b34bd1",
        48978584282,
        "restledger-v3-exact-48978584282"
    ],
    "16622537355": [
        "6e0afb12ababad7508977f8614538493d28c0ab0ab8eedad0df002fe223140da",
        19676,
        "ab594b00e02b15c76c9d91efa15f499604cde82b",
        48988335933,
        "restledger-poorten-48988335933"
    ]
}
BRON = "39783ed59f396bb77b370bfea537a7b314b34bd1"
PROJECT = "PC-BRANCH-CLOJURE-DUTCH"
GEVALLEN = {
    "base-first": ("eerste", 1, None, None, [5000,15,1,18,1]),
    "base-middle": ("p2122", 2122, 13056276, 13056276, [5000,14,90,30,68]),
    "base-last": ("laatste", 4244, None, None, [5000,13,218,26,105]),
    "previous-last": ("laatste", 4126, None, None, [4999,15,433,32,121]),
    "next-first": ("p1", 1, 5000000, 0, [5001,9,1,41,1]),
    "shifted-plus-17": ("p520", 520, 5218257, 5218257, [5000,7,17,27,18]),
    "shifted-minus-23": ("p3332", 3332, 8579804, 8579804, [5000,12,480,35,110])}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def lees_edn(tekst):
    # Alleen de subset in de gehashte resultaten. Geen evaluatie of reader-macro's.
    delen = iter(re.findall(r'"(?:[^"\\]|\\.)*"|[{}\[\]]|[^\s,{}\[\]"]+', tekst))
    def lees(x):
        if x in ("{", "["):
            resultaat = {} if x == "{" else []
            sluit = "}" if x == "{" else "]"
            while (y := next(delen)) != sluit:
                if x == "{":
                    assert y.startswith(":") and y[1:] not in resultaat
                    resultaat[y[1:]] = lees(next(delen))
                else:
                    resultaat.append(lees(y))
            return resultaat
        if x.startswith(":"):
            return x[1:]
        if x == "nil":
            return None
        return json.loads(x.removesuffix("N"))
    resultaat = lees(next(delen))
    assert next(delen, None) is None
    return resultaat

def limieten(t):
    for veld, limiet in (("elapsed-nanos","wall-limit-nanos"),("heap-delta-bytes","heap-delta-limit-bytes"),
                         ("scalar-primitives","scalar-limit"),("bit-work","bit-limit"),
                         ("live-payload-upper-bound-bits","payload-limit"),("max-word-bits","word-bits"),
                         ("dp-cell-writes","dp-cell-write-limit")):
        assert 0 <= t[veld] <= t[limiet]
    assert t["heap-peak-used-bytes"]-t["heap-baseline-bytes"] == t["heap-delta-bytes"]
    assert t["heap-delta-limit-bytes"] == 268435456

def controle_poorten(x, m):
    assert x["kandidaat"] == BRON and x["clojure"] == "1.11.1"
    assert x["result"] == "PASS_RESTLEDGER_POORTEN_QA_ONLY"
    assert x["invoer-sha256"] == "e37f83700c897f12bc9c9cca9dab714e386b87fc2e72083d9b8ed8370ae30f50"
    assert len(x["dagproeven"]) == 4
    assert {a["proef"] for a in x["dagproeven"]} == {"berekeningsdag","doeldag","breuk","zoekbudget"}
    assert all(a["code"] == "restledger-v3-date-mismatch" for a in x["dagproeven"])
    verwacht = {}
    for code, namen in [
        ("restledger-v3-input-mismatch", "profiel positie rang"),
        ("alternative-c-frame-mismatch", "kader-profiel kader-positie kader-rang"),
        ("invalid-weaving-budget", "nul negatief boven-grens niet-geheel ontbreekt"),
        ("leading-zero", "voorloopnul"), ("alternative-c-resource-bound", "scalar bit payload")]:
        verwacht.update(dict.fromkeys(namen.split(), code))
    for a in x["kaderproeven"]:
        naam, fout = a["proef"], a["weigering"]
        assert verwacht.pop(naam) == fout["code"] and a["dp-schrijfacties"] == 0
        assert a["rangdecoderingen"] == int(naam == "kader-rang")
        if naam in ("scalar","bit","payload"):
            assert naam == fout["dimension"] and fout["limit"]+1 == fout["certificate"][naam]
    assert not verwacht
    d = x["datumproef"]
    assert d["invoer"] == [-15055654,-15055654,128,100000] and d["positie"] == 520
    assert d["contract"] == "canonical-p520-restledger-v3"
    assert d["gecontroleerde-kaders"] == 1 and d["gecontroleerde-worteltellingen"] == 2
    assert d["geblokkeerd-werk"] == dict.fromkeys(
        "actieve-selectie suffixtelling restafleiding naamfamilie naamkom naamselectie".split(),0)
    assert d["rang-sha256"] == m["rang_sha256"] and d["totaal-sha256"] == m["totaal_sha256"]
    e = d["weigering"]
    assert not {"month-weaving","month-prefix","date-components","restledger","month-id","day-in-month"} & (set(e)|set(d))
    assert e["code"] == "bounded-prefix-budget-unproven" and e["group"] == "ACTIVE"
    assert e["budget"] == 100000 and e["prefix-length"] == 1 and e["billed-before"] == 0
    assert e["next-charge"] == e["required-next"] == 1+(len(d["profiel"])-1)*(sum(d["profiel"])-1) == 114177
    t = e["alternative-c-telemetry"]
    assert t["dp-cell-writes"] == 0 and e["full-frame-buffer-allocated?"] is False
    return t

def controleer(mapnaam, nummer, model, gezien):
    digest, grootte, bron, run, naam = PINNEN[nummer]
    pad = mapnaam / (nummer+".zip")
    assert pad.stat().st_size == grootte and sha(pad.read_bytes()) == digest
    with zipfile.ZipFile(pad) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        bestanden = {p:z.read(p) for p in z.namelist()}
    manifest = bestanden.pop("SHA256SUMS").decode().splitlines()
    assert len(manifest) == len(bestanden)
    assert {n.removeprefix("./"):h for h,n in map(str.split,manifest)} == {p:sha(b) for p,b in bestanden.items()}
    assert bestanden["exit.txt"].strip() == b"oracle_EXIT=0"
    identiteit = bestanden["identiteit.txt"].decode().splitlines()
    assert identiteit[0] == bron
    for tijd in ("before", "after"):
        tekst = bestanden["live-"+tijd+".txt"].decode()
        for regel in ("memory.max:\n805306368","memory.swap.max:\n0","cpu.max:\n200000 100000",
                      "pids.max:\n128","oom 0","oom_kill 0","oom_group_kill 0"):
            assert "\n"+regel+"\n" in "\n"+tekst
        piek = int(re.search(r"memory.peak:\n(\d+)",tekst)[1])
        assert 0 < piek <= 805306368
    x = lees_edn(bestanden["resultaat.edn"].decode())
    assert x["project-id"] == PROJECT and x["attempt"] == "1" and x["stage2-accepted?"] is False
    assert x.get("head",x.get("source-sha")) == bron and x.get("run",x.get("run-id")) == str(run)
    t, extra = None, {}
    if run == 48845088074:
        label = x["case"]
        assert x["status"] == "PASS_DISCOVERY24_V1_CASE_ONLY" and x["version"] == "discovery24-v1"
        assert (x["route"], x["position"], x["cap"], x["billed"], x["actual"]) == GEVALLEN[label]
        assert x["actual"] == x["expected"] and x["month-weaving-computed?"] is False
        t = x["telemetry"]
        if x["position"] in model:
            m = model[x["position"]]
            assert m["prefix_sha256"] == x["prefix-sha256"]
            assert sha(bestanden["historisch.zip"]) == m["zip_sha256"]
    else:
        label = x["mode"]
        assert identiteit[1:4] == [str(run),"1",label] and x["integrated?"] is False
        m = model[520]
        if label != "small":
            assert sha(bestanden["historisch.zip"]) == m["zip_sha256"]
            with zipfile.ZipFile(BytesIO(bestanden["historisch.zip"])) as h:
                assert h.testzip() is None and h.read("discovery24_p520_v2_oracle.edn") == bestanden["oracle.edn"]
                brondata = json.loads(h.read("discovery24_canonical_dp_input.json"))
                invoer = lees_edn(bestanden["oracle-input.edn"].decode())
                for sleutel in ("profile","rank","total"):
                    assert invoer[sleutel] == brondata["profile" if sleutel=="profile" else "weaving_"+sleutel]
        if label == "poorten":
            assert run == 48988335933 and sha(bestanden["oracle-input.edn"]) == x["invoer-sha256"]
            assert x["datumproef"]["profiel"] == invoer["profile"]
            t = controle_poorten(x,m)
            extra = {"dag":4, "kader":15, "datum":1, "weigering":x["datumproef"]["weigering"]}
        else:
            assert run == 48978584282 and bron == BRON and x["result"] == "PASS_RESTLEDGER_V3_QA_ONLY"
            d = x["data"]
            if label == "small":
                assert d == dict(profielen=33,woorden=1558,vergelijkingen=17592,grenzen=16015,fouten=2)
            elif label == "exact":
                assert d["velden"] == d["onafhankelijk"] == [5000,7,17,27,18]
                assert len(d["prefix"]) == 520 and d["billed"] == 3455694
                assert sha(",".join(map(str,d["prefix"])).encode()) == m["prefix_sha256"]
                for key, veld in [("root-total","totaal"),("block-total","blok"),("rest-rank","restrang")]:
                    assert sha(str(d["restledger"][key]).encode()) == m[veld+"_sha256"]
                t = d["telemetrie"]
            else:
                assert label == "minus" and d["naamselectie"] is False
                e = d["weigering"]
                assert e["group"] == "ACTIVE" and e["prefix-length"] == 519
                assert e["budget"] == e["billed-before"] == 3455693 and e["required-next"] == 3455694
                t = e["alternative-c-telemetry"]
        if t:
            assert [t[k] for k in ["wall-limit-nanos","dp-cell-write-limit","scalar-limit","bit-limit","payload-limit",
                                   "word-bits"]] == [90000000000,5000000,550000000000,65000000000000000000000,1000000000,85722]
    if t:
        limieten(t)
    assert label not in gezien and label in naam
    gezien.add(label)
    return dict(proef=label, bron=bron, run=run, artefact=int(nummer), bytes=grootte, sha256=digest,
                crc=len(manifest)+1, manifest=len(manifest), piek_bytes=piek, **extra)

if __name__ == "__main__":
    model = {m["positie"]:m for m in json.loads(Path(sys.argv[2]).read_text())["gevallen"]}
    gezien = set()
    resultaten = [controleer(Path(sys.argv[1]),k,model,gezien) for k in PINNEN]
    assert gezien == set(GEVALLEN)|{"small","exact","minus","poorten"}
    print(json.dumps(dict(project=PROJECT, archieven=resultaten, fase2_aanvaard=False), indent=2))
