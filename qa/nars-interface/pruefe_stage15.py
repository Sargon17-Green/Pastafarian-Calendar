#!/usr/bin/env python3
"""Unabhängige Dekodierung der tatsächlich geladenen Definitionen und Rohmarken."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys

QUELLE = "d4cbf5804e85f7a566f2c851eab86d06d66c3b78"
DATEIEN = [
    ('src/monster_bootstrap.apl', 'cb94d203116afa32fb55b8ff74b8569d6e03d02c', 13),
    ('src/normative_oracle.apl', '50bfa5bce85dda8ea9c58b62c684b312fcb57d86', 69),
    ('src/source_language_catalog.apl', 'f47575e1c32d915836fb96556b64b58226b90005', 6),
    ('test/stage01_fixtures.apl', 'a6aa84274aa2880b053d5dd221b1654dbbd70a2c', 1),
    ('test/stage01_tests.apl', 'ad59192305fef600b9a6d44ec8351c96a886dab3', 6),
    ('src/save_legacy.apl', 'c1f3e2a67935b75a705ee2c1e502ce23de897331', 3),
    ('test/stage02_tests.apl', '8f31b474b0ef22685685886015e38d3389513bbf', 2),
    ('test/stage03_tests.apl', 'ffbabe024eab4b5c6a88dbea8829e88b0c1de201', 1),
    ('src/day_legacy.apl', '40f702f3837fffb99a5a63dbdc3102749c4e4719', 3),
    ('test/stage04_tests.apl', '168783fad69793c9ca335de268d02363ad4e08b1', 2),
    ('test/stage05_tests.apl', 'b8d94f0f9155ab19cbb5048d94d00c619a0e0143', 1),
    ('src/distance_legacy.apl', '7c3f7b14c1d0e8f70cff078723531ba4812d8d85', 3),
    ('test/stage06_tests.apl', 'f68ec024737e6ae75d8a06f46f72f4400fc7778c', 3),
    ('test/stage07_tests.apl', '07fe94d6db7a83090eef150a11bb40420819303f', 1),
    ('src/stones_legacy.apl', 'f66bd1035a1fd56a87923e8498e7ca6284552f78', 3),
    ('test/stage08_tests.apl', '1dac5e844b1e11cdbe7621f00e5a2d0cdbcbadf2', 2),
    ('test/stage09_tests.apl', 'bc8191ef3b455ffb467a81098c16d8f2759e24a6', 1),
    ('src/hidden_legacy.apl', 'c8a3fdfdf3550a27cb3c5fc3f867d80c86cf55a5', 6),
    ('test/stage10_tests.apl', '052141d26225a070a9b4867f09501844e893a609', 2),
    ('test/stage11_tests.apl', '74996bc23b010759d02d75c7b6d7bb2c1c167bd4', 1),
    ('src/prior_legacy.apl', '09ade3c4f713d77ac5d6d89031ae750c240ccfa7', 3),
    ('test/stage12_tests.apl', 'd10015a4ad7237b6e4367ce5f1a6b1d8e8eead9e', 4),
    ('test/stage13_tests.apl', 'a8e8c7cd68a78048875379298d4ef2e70267bd54', 1),
    ('src/grind_legacy.apl', 'd0b8d73e6d6dce7f3aecaa717a614b9b1e9d4669', 7),
    ('test/stage14_tests.apl', '690d8b2a090cb05accd878c063f05def8b8928cb', 4),
    ('test/stage15_tests.apl', '0d543db6916dfac0ed98fc8ec67bd77e8692e3fb', 3),
]
GRENZEN = list(range(5, 91, 5)) + list(range(91, 152))
TOKEN = 'APL_GERMAN_STAGE15_PATCH07_V1|SOURCE=d4cbf5804e85f7a566f2c851eab86d06d66c3b78|FILES=26|FX=151|PREVIOUS=PASS|GRINDS=11|PAIRS=3|DROPS=138'
SHA = lambda b: hashlib.sha256(b).hexdigest()

def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)

CODE = lambda s: " ".join(str(ord(c)) for c in s)
DECODE = lambda s: "".join(map(chr, map(int, s.split())))

def quellen():
    defs = []
    for pfad, blob, anzahl in DATEIEN:
        roh = subprocess.check_output(["git", "show", QUELLE+":"+pfad])
        fordere(hashlib.sha1(b"blob "+str(len(roh)).encode()+b"\0"+roh).hexdigest() == blob, pfad)
        vorher, block = len(defs), None
        for l in roh.decode("utf-8", errors="strict").splitlines():
            if block is None:
                if l.startswith("∇") and l.strip() != "∇":
                    h = l[1:].strip()
                    sig = h.split(";", 1)[0].split("←", 1)[-1].strip().split()
                    block = (sig[1] if len(sig) == 3 else sig[0], [h])
                else:
                    fordere(not l.strip() or l.lstrip().startswith("⍝"), "QUELLE_AUSSERHALB_DEFINITION")
            elif l.strip() == "∇":
                defs.append(block)
                block = None
            else:
                block[1].append(l)
        fordere(block is None and len(defs)-vorher == anzahl, pfad+"_INVENTAR")
    return defs

def output(expr, path):
    return f"({expr}) ⎕NAPPEND ((⎕UCS {CODE(path)}) ⎕NCREATE 0)"

def marker(t, path):
    return output("⎕UCS "+CODE(t), path)

def vector(s):
    e = re.findall(r"\((?:⎕UCS ([0-9 ]+)|(0⍴⎕UCS 32))\)", s)
    fordere(bool(e), "VEKTOR")
    return [DECODE(a) if a else "" for a, b in e]

def main():
    p, qa = pathlib.Path(sys.argv[1]), sys.argv[2]
    fordere(subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip() == qa, "QA_HEAD")
    lese = lambda n: json.loads((p/n).read_text(encoding="utf-8-sig"))
    m,c,r = map(lese, ("source_manifest.json", "progress_candidate.json", "native_fx_progress.json"))
    fordere(m["source_commit"] == c["source_commit"] == r["source_commit"] == QUELLE and r["qa_commit"] == qa, "SHA_BINDUNG")
    fordere([x["git_blob_sha1"] for x in m["ordered_files"]] == [b for _,b,_ in DATEIEN], "BLOBS")
    canon = {k:v for k,v in m.items() if k != "manifest_sha256"}
    fordere(SHA(json.dumps(canon, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
            == m["manifest_sha256"] == c["source_manifest_sha256"], "QUELLMANIFEST")
    defs = quellen()
    namen = [x[0] for x in defs]
    fordere(len(namen) == len(set(namen)) == 151 and namen == m["ordered_function_names"] == c["function_names"], "NAMEN_151")
    fordere(c["source_file_count"] == 26 and c["function_count"] == 151 and c["chunk_boundaries"] == GRENZEN
            and c["test_entrypoint"] == "RunStage15Tests" and c["final_expression"] == "SAME_EC_AFTER_TEST", "KANDIDAT")
    fordere(r["runtime_verified"] and r["interpreter_executed"] and r["last_contiguous_after"] == 151
            and not r["noncontiguous_exact"] and r["errors"] == [] and r["process_terminated"]
            and r["marker_seen_before_deadline"] and not r["deadline_elapsed"] and r["elapsed_seconds"] <= 600
            and r["status"] == "NATIVE_PATCH07_GREEN" and r["stage15"] == "NOT_ACCEPTED", "LAUFBELEG")
    raw = (p/"candidate.ws.nars").read_bytes()
    fordere(SHA(raw) == c["candidate_sha256"] == r["candidate_sha256"], "KANDIDAT_SHA")
    rows = [l for l in raw.decode("cp1252").splitlines() if "'{quad}EC {quad}UCS " in l]
    fordere(len(rows) == 1, "LX_EINDEUTIG")
    lx = rows[0].split("'",1)[1].rsplit("'",1)[0].replace("{quad}","⎕").replace("{diamond}","⋄")
    fordere(len(lx) == c["outer_lx_chars"] and SHA(lx.encode()) == c["outer_lx_sha256"], "LX_SHA")
    teile = lx.split(" ⋄ ")
    fordere(len(teile) == len(GRENZEN)+2 and len(c["chunk_records"]) == len(r["checkpoints"]) == 79, "ABSCHNITTE")
    rueckkehr = teile.pop()
    pf = pathlib.PureWindowsPath(c["marker_path"])
    ziel = str(pf.with_name(pf.stem+"_abschluss.txt"))
    fordere(rueckkehr == "⎕EC ⎕UCS "+CODE(marker("LX_ZURUECK",ziel))
            and (p/"abschluss.txt").read_bytes() == b"LX_ZURUECK", "LX_RUECKKEHR")
    dekodiert, vorher = [], 0
    for i, ende in enumerate(GRENZEN):
        mat = re.fullmatch(r"⎕EC ⎕UCS ([0-9 ]+)", teile[i])
        fordere(mat is not None, "LX_FORMAT")
        innen = DECODE(mat.group(1))
        q,b = c["chunk_records"][i],r["checkpoints"][i]
        t = f"APL_GERMAN_STAGE15_CHUNK_V1|SOURCE={QUELLE}|FX=151|AFTER={ende:02d}|NAME={namen[ende-1]}"
        roh = (p/"checkpoint_files"/f"after_{ende:02d}.txt").read_bytes()
        fordere(roh == t.encode() and b["exact"] and b["after"] == ende and b["sha256"] == SHA(roh)
                and q["after"] == ende and q["fx_in_chunk"] == ende-vorher and q["token"] == t
                and SHA(innen.encode()) == q["inner_sha256"], "ROHMARKE_"+str(ende))
        s = innen.split(" ⋄ ")
        if i == 0:
            fordere(vector(s[0]) == ["z←expected Stage01PrefixFix source;actual","  actual←⎕FX source",
                "  :If ~expected≡actual","      ⎕ERROR 'STAGE01_PREFIX_FX_NAME_MISMATCH'","  :EndIf","  Stage01PrefixCount←Stage01PrefixCount+1","  z←actual"]
                and vector(s[1]) == ["z←expected Stage01ChunkAssert unused","  :If Stage01PrefixCount≠expected",
                "      ⎕ERROR 'CHUNK_FX_COUNT_MISMATCH'","  :EndIf","  z←Stage01PrefixCount"]
                and s[2] == "Stage01PrefixCount←0", "HELFER")
            s = s[3:]
        fordere(s[-2:] == [f"{ende} Stage01ChunkAssert 0",marker(t,q["marker_path"])], "ABSCHNITT_ENDE")
        for stmt in s[:-2]:
            mat = re.fullmatch(r"\(⎕UCS ([0-9 ]+)\) Stage01PrefixFix \((.*)\)",stmt)
            fordere(mat is not None,"FX_FORMAT")
            dekodiert.append((DECODE(mat.group(1)),vector(mat.group(2))))
        vorher = ende
    fordere(dekodiert == defs,"ALLE_151_DEFINITIONEN")
    win = pathlib.PureWindowsPath(c["marker_path"])
    probes = {k:str(win.with_name(win.stem+"_"+k+".txt")) for k in ('suite', 'altzeilen', 'alttropfen', 'zeilen', 'grenzen', 'tropfen')}
    fordere(c["probe_paths"] == probes,"PROBEPFADE")
    expected = " ⋄ ".join([
        '151 Stage01ChunkAssert 0',
        'RunStage15Tests',
        output('⎕UCS 48+1⍴(151=151 Stage01ChunkAssert 0)', probes['suite']),
        'Stage15QAFrueher←Stage14GrindProbe',
        output('⎕UCS 48+Stage15QAFrueher', probes['altzeilen']),
        'Stage15QAAlt←Stage14DropProbe',
        output('⎕UCS 48+Stage15QAAlt', probes['alttropfen']),
        'Stage15QAGrind←Stage15GrindProbe',
        output('⎕UCS 48+Stage15QAGrind', probes['zeilen']),
        'Stage15QAAlle←Stage15VisibleProbe',
        output('⎕UCS 48+Stage15QAAlle', probes['tropfen']),
        'Stage15QATabelle←MonsterGrindTable',
        'Stage15QANull←Stage15QATabelle LegacyGrindRow 0',
        'Stage15QAErste←Stage15QATabelle LegacyGrindRow 1',
        'Stage15QALetzte←Stage15QATabelle LegacyGrindRow 11',
        output('⎕UCS 48+((Stage15QANull=0 0 0 0 0),(Stage15QAErste=3 5 7 11 1),(Stage15QALetzte=37 41 43 47 1))', probes['grenzen']),
        marker(TOKEN,c["marker_path"])])
    mat = re.fullmatch(r"⎕EC ⎕UCS ([0-9 ]+)",teile[-1])
    fordere(mat is not None and DECODE(mat.group(1)) == expected and SHA(expected.encode()) == c["final_inner_sha256"], "FINALPROGRAMM")
    for k,want in {'suite': b'1', 'altzeilen': b'122222222220', 'alttropfen': b'111111111110', 'zeilen': b'111111111111', 'grenzen': b'111111111111111', 'tropfen': b'111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111'}.items():
        fordere((p/(k+".txt")).read_bytes() == want,"NATIVE_PROBE_"+k)
    fordere((p/"final_native_marker.txt").read_bytes() == TOKEN.encode("ascii")
            and r["final_marker"]["sha256"] == SHA(TOKEN.encode("ascii")),"FINALMARKER")
    print("PATCH07_NATIV_BELEGT FX=151/151 CHUNKS=79/79 VORHERIGE_SUITE=PASS SUITE=1 ALTZEILEN=122222222220 ALTTROPFEN=111111111110 ZEILEN=111111111111 GRENZEN=111111111111111 TROPFEN=111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111 STUFE=NICHT_ABGENOMMEN")

if __name__ == "__main__":
    main()
