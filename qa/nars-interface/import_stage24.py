#!/usr/bin/env python3
"""Isolierter Transport der unveränderten APL-Definitionen."""
import argparse
import hashlib
import json
import pathlib
import re
from stage01_authorized_source import _run_git, _git_blob_sha, parse_function_blocks
from stage01_import_workspace import fx_definition_lines, _codes
from stage01_fx_prefix_probe import PREFIX_HELPER, nested_fx_expression
from chunked_fx_probe import ASSERT_HELPER, marker_write
from lx_workspace_probe import make_canary

QUELLE = "17e74a26338f1486edad781bd49cb49bdfbeff9b"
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
    ('src/post_stir_legacy.apl', '55570b94f3b4837fe5e923864372e7d3b5658c59', 4),
    ('test/stage22_tests.apl', '1f665b8478ffa6cc0770ba024a133864ec53ac95', 4),
    ('test/stage23_tests.apl', '909061cc0b6b98fa1520c38ced3fbe10ef0e9948', 3),
    ('src/next_bowl_legacy.apl', '1397e65e0cb3aff75eac5a52acb64fe7a8d86b6f', 2),
    ('test/stage24_tests.apl', '16f5e234bcb80dd4acb0572feb76e189a7cfa640', 4),
]
GRENZEN = list(range(5, 91, 5)) + list(range(91, 206))
TOKEN = 'APL_GERMAN_STAGE24_DISCOVERY12_V1|SOURCE=17e74a26338f1486edad781bd49cb49bdfbeff9b|FILES=40|FX=205|PREVIOUS=PASS|ORDERS=720|BAD=3456|WRAP_BAD=576'
SHA = lambda b: hashlib.sha256(b).hexdigest()

def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)

BASIS = "87ad725e8ba36c33c462688d599799732f5dd8f8"
ZWEIG = "qa/apl-de-stage24-discovery12-quelle-20261213"

def bauen(raw, root, marker):
    git = lambda *a: _run_git(root, *a)
    fordere(git("rev-parse", "refs/remotes/origin/"+ZWEIG).decode().strip() == QUELLE, "QUELLZWEIG")
    fordere(git("show", "-s", "--format=%P", QUELLE).decode().strip() == BASIS, "ELTERN")
    fordere(set(git("diff", "--name-only", BASIS, QUELLE).decode().splitlines()) ==
            {'DEVELOPMENT_STAGE.md', 'README.md', 'SPAGHETTI_DEVELOPMENT_HISTORY.md', 'src/next_bowl_legacy.apl', 'test/stage24_tests.apl'}, "QUELLUMFANG")
    inventar, bloecke = [], []
    for pfad, blob, anzahl in DATEIEN:
        roh = git("show", QUELLE+":"+pfad)
        fordere(_git_blob_sha(roh) == blob, "BLOB_"+pfad)
        b = parse_function_blocks(roh.decode("utf-8", errors="strict"), pfad)
        fordere(len(b) == anzahl, "ANZAHL_"+pfad)
        if pfad in ('src/monster_bootstrap.apl', 'src/normative_oracle.apl', 'src/source_language_catalog.apl', 'test/stage01_fixtures.apl', 'test/stage01_tests.apl', 'src/save_legacy.apl', 'test/stage02_tests.apl', 'test/stage03_tests.apl', 'src/day_legacy.apl', 'test/stage04_tests.apl', 'test/stage05_tests.apl', 'src/distance_legacy.apl', 'test/stage06_tests.apl', 'test/stage07_tests.apl', 'src/stones_legacy.apl', 'test/stage08_tests.apl', 'test/stage09_tests.apl', 'src/hidden_legacy.apl', 'test/stage10_tests.apl', 'test/stage11_tests.apl', 'src/prior_legacy.apl', 'test/stage12_tests.apl', 'test/stage13_tests.apl', 'src/grind_legacy.apl', 'test/stage14_tests.apl', 'test/stage15_tests.apl', 'src/order_legacy.apl', 'test/stage16_tests.apl', 'test/stage17_tests.apl', 'src/pour_legacy.apl', 'test/stage18_tests.apl', 'test/stage19_tests.apl', 'src/stir_legacy.apl', 'test/stage20_tests.apl', 'test/stage21_tests.apl', 'src/post_stir_legacy.apl', 'test/stage22_tests.apl', 'test/stage23_tests.apl'):
            fordere(git("show", BASIS+":"+pfad) == roh, "BOOTSTRAP_"+pfad)
        inventar.append({"path": pfad, "git_blob_sha1": blob, "file_sha256": SHA(roh),
                         "function_count": anzahl, "function_names": [x["name"] for x in b]})
        bloecke.extend(b)
    namen = [x["name"] for x in bloecke]
    fordere(len(namen) == len(set(namen)) == 205 and namen[95:] == ['OldRemainder', 'SavePatch', 'MonsterSave', 'Stage02SaveRegression', 'RunStage02Tests', 'RunStage03Tests', 'OldDayTag', 'DayTagWithFoundationScar', 'MonsterDayTag', 'Stage04DayRegression', 'RunStage04Tests', 'RunStage05Tests', 'OldDistance', 'PatchedCounts', 'MonsterDistance', 'Stage06ReferenceDistance', 'Stage06DistanceRegression', 'RunStage06Tests', 'RunStage07Tests', 'MutateStonesWrong', 'StonePatch', 'GetStoneTableThroughLegacyBuilder', 'Stage08StoneRegression', 'RunStage08Tests', 'RunStage09Tests', 'CoeffForHidden', 'HiddenStoneKind', 'BuildHiddenWithBackwardStorage', 'OldHiddenDirect', 'HiddenByNearness', 'MonsterHidden', 'Stage10HiddenRegression', 'RunStage10Tests', 'RunStage11Tests', 'LegacyPrior', 'PriorPatch', 'MonsterPrior', 'Stage12Timeline', 'Stage12LegacyProbe', 'Stage12PriorProbe', 'RunStage12Tests', 'RunStage13Tests', 'LegacyGrindTable', 'LegacyGrindRow', 'MonsterGrindTable', 'VisibleDropStart', 'ApplyLegacyGrind', 'OneVisibleDrop', 'MonsterVisible', 'Stage14LegacyDrop', 'Stage14GrindProbe', 'Stage14DropProbe', 'RunStage14Tests', 'Stage15GrindProbe', 'Stage15VisibleProbe', 'RunStage15Tests', 'OldPermutationUnrank0', 'OldOrderFromValue', 'OrderPatchFromValue', 'MonsterOrderFromValue', 'Stage16OrderRegression', 'Stage16OrderProbe', 'RunStage16Tests', 'Stage17OrderProbe', 'RunStage17Tests', 'InitialBowlsThroughOldFactory', 'LegacyPours', 'InstallOrderAliases', 'BowlByLegacyPosition', 'PatchedPours', 'MonsterPours', 'Stage18ReferencePours', 'Stage18PourRegression', 'Stage18LegacyRegression', 'Stage18PourProbe', 'RunStage18Tests', 'Stage19PourProbe', 'Stage19VisiblePourProbe', 'RunStage19Tests', 'LegacyStirInPlace', 'OldStir', 'OldApplyVisible', 'StirOneDropViaShadow', 'MonsterStir', 'MonsterApplyVisible', 'Stage20ReferenceStir', 'Stage20SequentialStir', 'Stage20StirRegression', 'Stage20LegacyStirRegression', 'Stage20StirProbe', 'RunStage20Tests', 'Stage21StirProbe', 'RunStage21Tests', 'LegacyPostStirStep', 'LegacyPostStir12', 'PostStirWithOrderLatch', 'MonsterPostStir12', 'Stage22ReferenceStep', 'Stage22OrderRegression', 'Stage22PostStirProbe', 'RunStage22Tests', 'Stage23PostStirProbe', 'Stage23LatchProbe', 'RunStage23Tests', 'OldNextBowlFixedName', 'MonsterNextBowl', 'Stage24NextBowlRegression', 'Stage24NextBowlProbe', 'Stage24FoundationProbe', 'RunStage24Tests'], "NAMEN")
    m = {"source_commit": QUELLE, "source_branch": ZWEIG, "ordered_files": inventar,
         "ordered_function_names": namen, "function_count": 205}
    m["manifest_sha256"] = SHA(json.dumps(m, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
    base, meta = make_canary(raw, marker, mode="display")
    p = pathlib.PureWindowsPath(marker)
    abschnitte, records, start = [], [], 0
    for ende in GRENZEN:
        teile = []
        if start == 0:
            teile = ["⎕FX "+nested_fx_expression(PREFIX_HELPER), "⎕FX "+nested_fx_expression(ASSERT_HELPER), "Stage01PrefixCount←0"]
        for b in bloecke[start:ende]:
            teile.append(f"(⎕UCS {_codes(b['name'])}) Stage01PrefixFix "+nested_fx_expression(fx_definition_lines(b)))
        token = f"APL_GERMAN_STAGE24_CHUNK_V1|SOURCE={QUELLE}|FX=205|AFTER={ende:02d}|NAME={namen[ende-1]}"
        pfad = str(p.with_name(f"{p.stem}_after_{ende:02d}.txt"))
        teile += [f"{ende} Stage01ChunkAssert 0", marker_write(token, pfad)]
        innen = " ⋄ ".join(teile)
        abschnitte.append(innen)
        records.append({"after": ende, "fx_in_chunk": ende-start, "name": namen[ende-1], "marker_path": pfad,
                        "token": token, "expected_bytes": len(token.encode("ascii")),
                        "token_sha256": SHA(token.encode("ascii")), "inner_chars": len(innen), "inner_sha256": SHA(innen.encode())})
        start = ende
    probes = {k: str(p.with_name(p.stem+"_"+k+".txt")) for k in ('suite', 'zahlen1', 'zahlen2', 'gleich', 'echt')}
    # Tatsächliche APL-Werte nach der vollständigen Testsuite getrennt aufzeichnen.
    ausgabe = lambda expr, path: f"({expr}) ⎕NAPPEND ((⎕UCS {_codes(path)}) ⎕NCREATE 0)"
    final = " ⋄ ".join([
        '205 Stage01ChunkAssert 0',
        'RunStage24Tests',
        ausgabe('⎕UCS 48+1⍴(205=205 Stage01ChunkAssert 0)', probes['suite']),
        'Stage24QAWerte←Stage24NextBowlProbe',
        ausgabe('⍕,Stage24QAWerte[⍳360;]', probes['zahlen1']),
        ausgabe('⍕,Stage24QAWerte[360+⍳360;]', probes['zahlen2']),
        ausgabe('⎕UCS 48+,(Stage24QAWerte[;6+⍳6]=Stage24QAWerte[;12+⍳6])', probes['gleich']),
        'Stage24QAEcht←Stage24FoundationProbe',
        ausgabe('⎕UCS 48+Stage24QAEcht', probes['echt']),
        marker_write(TOKEN, marker)])
    # Nur der unveränderte Einstieg wird an die innere Fehlerkontrolle übergeben.
    teile = final.split(" ⋄ ")
    # Ein Fehler in einem Belegausdruck darf nicht erst nach dem Gesamttest auffallen.
    bekannt = set()
    for anweisung in teile:
        ziel, trennzeichen, wert = anweisung.partition("←")
        for bezug in re.findall(r"Stage[0-9]+QA[A-Za-z0-9_]+", wert if trennzeichen else anweisung):
            fordere(bezug in bekannt, "LESEN_VOR_ZUWEISUNG_"+bezug)
        if trennzeichen:
            bekannt.add(ziel)
    schutz = [teile[0],"QASpurEC←⎕EC ⎕UCS "+_codes(teile[1]),
        "QASpurArt←⊃QASpurEC[⎕IO]","QASpurTyp←⊃QASpurEC[⎕IO+1]",
        ausgabe("⍕(QASpurArt,QASpurTyp)",str(p.with_name(p.stem+"_qacode.txt"))),
        ausgabe("⍕⎕UCS ,⍕QASpurEC",str(p.with_name(p.stem+"_qaantwort.txt"))),
        ausgabe("⍕(Testspur19Ort,Testspur19Index)",str(p.with_name(p.stem+"_qaort.txt"))),
        "AssertEqual (⊂3) (⊂QASpurArt) (⊂'Stufeneinstieg ohne Fehler abgeschlossen')",
        "AssertEqual (⊂0 0) (⊂QASpurTyp) (⊂'Fehlertyp des Einstiegs bleibt null')"]
    # Erst der erfolgreiche vollständige Ladeabgleich gibt den Originalaufruf frei.
    abschnitte.append(teile[0]+" ⋄ QASpurStart←⎕UCS "+_codes(teile[1]))
    abschnitte.append("QASpurEC←⎕EC QASpurStart")
    abschnitte.append(" ⋄ ".join(schutz[2:]+teile[2:]))
    fordere(len(_codes(abschnitte[-1]))<65000,"ANWEISUNGEN_ZU_LANG")
    # Dieser getrennte Rückkehrbeleg zählt niemals als Endmarke der Suite.
    abschnitte.append(marker_write("LX_ZURUECK", str(p.with_name(p.stem+"_abschluss.txt"))))
    fordere(meta["input_sha256"]=="2eba3f2eb9f826b992ffaf4054db9a09da38f4ae2687168173be4a16fd08b11b"
            and meta["lx_new_global"]==433 and meta["lx_previous_global"]==1 and b"QABlock" not in raw, "VORLAGE")
    variablen,werte,befehle=[],[],[]
    for i,x in enumerate(abschnitte):
        if i==len(abschnitte)-3:
            befehle.append(x)
            continue
        j=len(werte)
        name=f"QABlock{j+1:03d}"
        variablen.append(f"{293+j}={name}=:{434+j}")
        werte.append(f":{434+j}=V I {len(x)} 1 {len(x)} "+_codes(x))
        befehle.append("⎕EC ⎕UCS "+name)
    outer=" ⋄ ".join(befehle)
    serial = outer.replace("←","{leftarrow}").replace("⎕", "{quad}").replace("⋄", "{diamond}")
    fordere(serial.replace("{leftarrow}","←").replace("{quad}", "⎕").replace("{diamond}", "⋄") == outer
            and serial.isascii() and "'" not in serial and '"' not in serial, "LX_SERIALISIERUNG")
    prefix = f":{meta['lx_new_global']}=V C "
    lines = base.decode("cp1252").splitlines(keepends=True)
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    fordere(len(hits) == 1, "LX_EINDEUTIG")
    i = hits[0]
    ending = "\r\n" if lines[i].endswith("\r\n") else "\n" if lines[i].endswith("\n") else ""
    lines[i] = f":{meta['lx_new_global']}=V C {len(outer)} 1 {len(outer)} '{serial}'"+ending
    fordere(i==395 and lines[13].strip()=="Count=433" and lines[396].strip()=="[Vars.0]" and
            lines[397].strip()=="Count=293" and lines[690].strip()=="292=Train28=:334","STRUKTUR")
    lines[13]=f"Count={434+len(werte)}"+ending
    lines[397]=f"Count={293+len(werte)}"+ending
    lines[691:691]=[x+ending for x in variablen]
    lines[396:396]=[x+ending for x in werte]
    kandidat = "".join(lines).encode("cp1252")
    c = {"schema": "APL_GERMAN_STAGE24_CHUNKED_CANDIDATE_V1", "status": "GENERATED_NOT_NATIVE_VALIDATED",
         "native_executed": False, "stage24": "NOT_ACCEPTED", "source_commit": QUELLE,
         "source_file_count": 40, "source_manifest_sha256": m["manifest_sha256"],
         "function_count": 205, "unique_function_count": 205, "function_names": namen,
         "chunk_size": 5, "tail_start": 90, "tail_chunk_size": 1, "chunk_count": len(records),
         "chunk_boundaries": GRENZEN, "chunk_records": records, "test_entrypoint": "RunStage24Tests",
         "final_expression": "SAME_EC_AFTER_TEST", "marker_path": marker, "marker_token": TOKEN,
         "probe_paths": probes, "candidate_sha256": SHA(kandidat), "workspace_source_sha256": meta["input_sha256"],
         "outer_lx_chars": len(outer), "outer_lx_sha256": SHA(outer.encode()), "final_inner_sha256": SHA(final.encode())}
    return kandidat, c, m

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("repo-root", "source", "candidate", "receipt"):
        p.add_argument("--"+key, required=True, type=pathlib.Path)
    p.add_argument("--marker", required=True)
    a = p.parse_args()
    k, c, m = bauen(a.source.read_bytes(), a.repo_root.resolve(), a.marker)
    a.candidate.write_bytes(k)
    a.receipt.write_text(json.dumps(c, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    a.receipt.with_name("source_manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("DISCOVERY12_KANDIDAT", c["candidate_sha256"])
