#!/usr/bin/env python3
"""Unabhängige Dekodierung der tatsächlich geladenen Definitionen und Rohmarken."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys

QUELLE = "a513337f981f5bf2ecd8092d100e49b767a5f3d9"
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
    ('test/stage15_tests.apl', '1402a8697cacfafd6db427d8ba62bdac5c7918c0', 3),
    ('src/order_legacy.apl', 'dcbee3fa875ef480b3642cd952680e60c9147dea', 4),
    ('test/stage16_tests.apl', '6dc7c9f5bae486d587835fe2ed11d173c9efd5b2', 3),
    ('test/stage17_tests.apl', 'e33b8504e12cccafd8c63f46e74d4e2065a69c70', 2),
    ('src/pour_legacy.apl', 'cf840bc5b09ec3184ae6f3dbc84703ec61b4615d', 6),
    ('test/stage18_tests.apl', 'a8cad2046ef0f2aced72411bbb71d30328a3d810', 5),
    ('test/stage19_tests.apl', '74c0a3007bf9a84cd35743178a94c57a2cf2d56c', 3),
    ('src/stir_legacy.apl', '2b8dc9cb53cf63d3498ae8472afda6ef767760a2', 6),
    ('test/stage20_tests.apl', 'f462752a7b2c7657ff12031593fb9b206b09da92', 6),
    ('test/stage21_tests.apl', '1e05b199b2a759aafcadb704612159cd9cdbb077', 2),
]
GRENZEN = list(range(5, 91, 5)) + list(range(91, 189))
TOKEN = 'APL_GERMAN_STAGE21_PATCH10_V1|SOURCE=a513337f981f5bf2ecd8092d100e49b767a5f3d9|FILES=35|FX=188|PREVIOUS=PASS|DROPS=46|SINGLE_OK=276|CHAIN_OK=276'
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
    fordere(len(namen) == len(set(namen)) == 188 and namen == m["ordered_function_names"] == c["function_names"], "NAMEN_188")
    fordere(c["source_file_count"] == 35 and c["function_count"] == 188 and c["chunk_boundaries"] == GRENZEN
            and c["test_entrypoint"] == "RunStage21Tests" and c["final_expression"] == "SAME_EC_AFTER_TEST", "KANDIDAT")
    fordere(r["runtime_verified"] and r["interpreter_executed"] and r["last_contiguous_after"] == 188
            and not r["noncontiguous_exact"] and r["errors"] == [] and r["process_terminated"]
            and r["marker_seen_before_deadline"] and not r["deadline_elapsed"] and r["elapsed_seconds"] <= 600
            and r["status"] == "NATIVE_PATCH10_GREEN" and r["stage21"] == "NOT_ACCEPTED", "LAUFBELEG")
    raw = (p/"candidate.ws.nars").read_bytes()
    fordere(SHA(raw) == c["candidate_sha256"] == r["candidate_sha256"], "KANDIDAT_SHA")
    rows = [l for l in raw.decode("cp1252").splitlines() if "'{quad}EC {quad}UCS " in l]
    fordere(len(rows) == 1, "LX_EINDEUTIG")
    lx = rows[0].replace("{leftarrow}","←").split("'",1)[1].rsplit("'",1)[0].replace("{quad}","⎕").replace("{diamond}","⋄")
    fordere(len(lx) == c["outer_lx_chars"] and SHA(lx.encode()) == c["outer_lx_sha256"], "LX_SHA")
    teile = lx.split(" ⋄ ")
    zeilen=raw.decode("cp1252").splitlines()
    anzahl=len(GRENZEN)+3
    fordere(zeilen[13]==f"Count={434+anzahl}" and zeilen[397+anzahl]==f"Count={293+anzahl}"
            and zeilen[395]==f":433=V C {len(lx)} 1 {len(lx)} '"+lx.replace("⎕","{quad}").replace("⋄","{diamond}").replace("←","{leftarrow}")+"'"
            and zeilen[409+anzahl]=="11={quad}lx=:433","VERWEISE")
    block=0
    for pos,x in enumerate(teile):
        if pos==len(GRENZEN)+1:
            fordere(x=="QASpurEC←⎕EC QASpurStart","GESCHUETZT")
            continue
        name=f"QABlock{block+1:03d}"
        fordere(x=="⎕EC ⎕UCS "+name and zeilen[691+anzahl+block]==f"{293+block}={name}=:{434+block}","NAME")
        zahlen=zeilen[396+block].split(" ",5)
        fordere(len(zahlen)==6 and re.fullmatch(r"[0-9]+(?: [0-9]+)*",zahlen[5]),"VEKTOR")
        z=len(zahlen[5].split())
        fordere(zahlen[:5]==[f":{434+block}=V","I",str(z),"1",str(z)] and CODE(DECODE(zahlen[5]))==zahlen[5],"FORM")
        teile[pos]="⎕EC ⎕UCS "+zahlen[5]
        block+=1
    fordere(block==anzahl,"BLOCKZAHL")
    del zeilen[691+anzahl:691+anzahl+block]
    del zeilen[395:396+anzahl]
    zeilen[13]="Count=433"
    zeilen[396]="Count=293"
    zeilen[408]="11={quad}lx=:1"
    fordere(SHA((chr(10).join(zeilen)+chr(10)).encode("cp1252"))==c["workspace_source_sha256"]=="2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b","RUECKBAU")
    fordere(len(teile) == len(GRENZEN)+4 and len(c["chunk_records"]) == len(r["checkpoints"]) == 116, "ABSCHNITTE")
    rueckkehr = teile.pop()
    direkt = teile.pop(-2)
    teile_vor = teile.pop(-2)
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
        t = f"APL_GERMAN_STAGE21_CHUNK_V1|SOURCE={QUELLE}|FX=188|AFTER={ende:02d}|NAME={namen[ende-1]}"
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
    fordere(dekodiert == defs,"ALLE_188_DEFINITIONEN")
    win = pathlib.PureWindowsPath(c["marker_path"])
    probes = {k:str(win.with_name(win.stem+"_"+k+".txt")) for k in ('suite', 'zahlen1', 'zahlen2', 'einzel', 'folge', 'zahlen3', 'zahlen4')}
    fordere(c["probe_paths"] == probes,"PROBEPFADE")
    expected = " ⋄ ".join([
        '188 Stage01ChunkAssert 0',
        'RunStage21Tests',
        output('⎕UCS 48+1⍴(188=188 Stage01ChunkAssert 0)', probes['suite']),
        'Stage21QAWerte←Stage21StirProbe',
        output('⍕,Stage21QAWerte[⍳23;]', probes['zahlen1']),
        output('⍕,Stage21QAWerte[23+⍳23;]', probes['zahlen2']),
        output('⎕UCS 48+,(Stage21QAWerte[;13+⍳6]=Stage21QAWerte[;25+⍳6])', probes['einzel']),
        output('⎕UCS 48+,(Stage21QAWerte[;19+⍳6]=Stage21QAWerte[;25+⍳6])', probes['folge']),
        'Stage20QAWerte←Stage20StirProbe',
        output('⍕,Stage20QAWerte[⍳23;]', probes['zahlen3']),
        output('⍕,Stage20QAWerte[23+⍳23;]', probes['zahlen4']),
        marker(TOKEN,c["marker_path"])])
    mat = re.fullmatch(r"⎕EC ⎕UCS ([0-9 ]+)",teile[-1])
    teile = expected.split(" ⋄ ")
    innen = " ⋄ ".join([teile[0],"QASpurEC←⎕EC ⎕UCS "+CODE(teile[1]),
        "QASpurArt←⊃QASpurEC[⎕IO]","QASpurTyp←⊃QASpurEC[⎕IO+1]",
        output("⍕(QASpurArt,QASpurTyp)",str(win.with_name(win.stem+"_qacode.txt"))),
        output("⍕⎕UCS ,⍕QASpurEC",str(win.with_name(win.stem+"_qaantwort.txt"))),
        output("⍕(Testspur19Ort,Testspur19Index)",str(win.with_name(win.stem+"_qaort.txt"))),
        "AssertEqual (⊂3) (⊂QASpurArt) (⊂'Stufeneinstieg ohne Fehler abgeschlossen')",
        "AssertEqual (⊂0 0) (⊂QASpurTyp) (⊂'Fehlertyp des Einstiegs bleibt null')"]+teile[2:])
    folge = " ⋄ ".join(innen.split(" ⋄ ")[2:])
    vor = teile[0]+" ⋄ QASpurStart←⎕UCS "+CODE(teile[1])
    fordere(teile_vor == "⎕EC ⎕UCS "+CODE(vor) and direkt=="QASpurEC←⎕EC QASpurStart","EINZELAUFRUF")
    fordere(mat is not None and DECODE(mat.group(1)) == folge and SHA(expected.encode()) == c["final_inner_sha256"], "FINALPROGRAMM")
    fordere(re.fullmatch(rb" *3 +0 +0 *",(p/"qacode.txt").read_bytes()),"RUECKGABECODE")
    fordere((p/"qaort.txt").read_bytes().split()==[b"19082",b"46"],"ORT")
    voll=DECODE((p/"qaantwort.txt").read_text(encoding="ascii"))
    fordere(re.fullmatch(r" *3 +0 +0 *",voll),"GESAMTRUECKGABE")
    for k,want in {'suite': b'1', 'zahlen1': b'236334424a83de578161a402710a4f2b0a27912e50c77927df322f4beb946574', 'zahlen2': b'a7fd68f5a92e243e2df598a8536ba13503483f3a901fa54e9d0d3b916a0b6947', 'einzel': b'111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111', 'folge': b'111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111', 'zahlen3': b'c261aa6f545924b5db438536ad5189ecbf4ad4e7cdb5178c5beaaf5f0f3903df', 'zahlen4': b'aabb9e481d02369c4bee060c6d5deda9dacf380b0d8679ff28f7f418d667076f'}.items():
        roh=(p/(k+".txt")).read_bytes()
        anzahl={'zahlen1': 713, 'zahlen2': 713, 'zahlen3': 713, 'zahlen4': 713}
        if k in anzahl:
            zahlen=roh.split()
            fordere(len(zahlen)==anzahl[k] and all(re.fullmatch(rb"(?:0|[1-9][0-9]{0,38})x?",s) for s in zahlen),"ZAHLENFORMAT_"+k)
            daten=b" ".join(s.removesuffix(b"x") for s in zahlen)
            fordere(SHA(daten).encode("ascii")==want,"ZAHLEN_SHA_"+k)
        else:
            fordere(roh==want,"NATIVE_PROBE_"+k)
    fordere((p/"final_native_marker.txt").read_bytes() == TOKEN.encode("ascii")
            and r["final_marker"]["sha256"] == SHA(TOKEN.encode("ascii")),"FINALMARKER")
    print("PATCH10_NATIV_BELEGT FX=188/188 CHUNKS=116/116 VORHERIGE_SUITE=PASS SUITE=1 ZAHLEN1=236334424a83de578161a402710a4f2b0a27912e50c77927df322f4beb946574 ZAHLEN2=a7fd68f5a92e243e2df598a8536ba13503483f3a901fa54e9d0d3b916a0b6947 EINZEL=111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111 FOLGE=111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111 ZAHLEN3=c261aa6f545924b5db438536ad5189ecbf4ad4e7cdb5178c5beaaf5f0f3903df ZAHLEN4=aabb9e481d02369c4bee060c6d5deda9dacf380b0d8679ff28f7f418d667076f STUFE=NICHT_ABGENOMMEN")

if __name__ == "__main__":
    main()
