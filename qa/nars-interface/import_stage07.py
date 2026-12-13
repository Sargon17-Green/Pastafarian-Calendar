#!/usr/bin/env python3
"""Isolierter Transport der unveränderten APL-Definitionen."""
import argparse
import hashlib
import json
import pathlib
from stage01_authorized_source import _run_git, _git_blob_sha, parse_function_blocks
from stage01_import_workspace import fx_definition_lines, _codes
from stage01_fx_prefix_probe import PREFIX_HELPER, nested_fx_expression
from chunked_fx_probe import ASSERT_HELPER, marker_write
from lx_workspace_probe import make_canary

QUELLE = "6a0d406e92f883757326d2dcdb3f13dc9c8af4d9"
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
]
GRENZEN = list(range(5, 91, 5)) + list(range(91, 115))
TOKEN = 'APL_GERMAN_STAGE07_PATCH03_V1|SOURCE=6a0d406e92f883757326d2dcdb3f13dc9c8af4d9|FILES=14|FX=114|PREVIOUS=PASS|DIST=8|GRID=49'
SHA = lambda b: hashlib.sha256(b).hexdigest()

def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)

BASIS = "bf5000fa279f3cfaf6607d51c2c92e5bb4b8549c"
ZWEIG = "qa/apl-de-stage07-patch03-quelle-20261213"

def bauen(raw, root, marker):
    git = lambda *a: _run_git(root, *a)
    fordere(git("rev-parse", "refs/remotes/origin/"+ZWEIG).decode().strip() == QUELLE, "QUELLZWEIG")
    fordere(git("show", "-s", "--format=%P", QUELLE).decode().strip() == BASIS, "ELTERN")
    fordere(set(git("diff", "--name-only", BASIS, QUELLE).decode().splitlines()) ==
            {'DEVELOPMENT_STAGE.md', 'README.md', 'SPAGHETTI_DEVELOPMENT_HISTORY.md', 'src/distance_legacy.apl', 'test/stage06_tests.apl', 'test/stage07_tests.apl'}, "QUELLUMFANG")
    inventar, bloecke = [], []
    for pfad, blob, anzahl in DATEIEN:
        roh = git("show", QUELLE+":"+pfad)
        fordere(_git_blob_sha(roh) == blob, "BLOB_"+pfad)
        b = parse_function_blocks(roh.decode("utf-8", errors="strict"), pfad)
        fordere(len(b) == anzahl, "ANZAHL_"+pfad)
        if pfad in ('src/monster_bootstrap.apl', 'src/normative_oracle.apl', 'src/source_language_catalog.apl', 'test/stage01_fixtures.apl', 'test/stage01_tests.apl', 'src/save_legacy.apl', 'test/stage02_tests.apl', 'test/stage03_tests.apl', 'src/day_legacy.apl', 'test/stage04_tests.apl', 'test/stage05_tests.apl'):
            fordere(git("show", BASIS+":"+pfad) == roh, "BOOTSTRAP_"+pfad)
        inventar.append({"path": pfad, "git_blob_sha1": blob, "file_sha256": SHA(roh),
                         "function_count": anzahl, "function_names": [x["name"] for x in b]})
        bloecke.extend(b)
    namen = [x["name"] for x in bloecke]
    fordere(len(namen) == len(set(namen)) == 114 and namen[95:] == ['OldRemainder', 'SavePatch', 'MonsterSave', 'Stage02SaveRegression', 'RunStage02Tests', 'RunStage03Tests', 'OldDayTag', 'DayTagWithFoundationScar', 'MonsterDayTag', 'Stage04DayRegression', 'RunStage04Tests', 'RunStage05Tests', 'OldDistance', 'PatchedCounts', 'MonsterDistance', 'Stage06ReferenceDistance', 'Stage06DistanceRegression', 'RunStage06Tests', 'RunStage07Tests'], "NAMEN")
    m = {"source_commit": QUELLE, "source_branch": ZWEIG, "ordered_files": inventar,
         "ordered_function_names": namen, "function_count": 114}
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
        token = f"APL_GERMAN_STAGE07_CHUNK_V1|SOURCE={QUELLE}|FX=114|AFTER={ende:02d}|NAME={namen[ende-1]}"
        pfad = str(p.with_name(f"{p.stem}_after_{ende:02d}.txt"))
        teile += [f"{ende} Stage01ChunkAssert 0", marker_write(token, pfad)]
        innen = " ⋄ ".join(teile)
        abschnitte.append(innen)
        records.append({"after": ende, "fx_in_chunk": ende-start, "name": namen[ende-1], "marker_path": pfad,
                        "token": token, "expected_bytes": len(token.encode("ascii")),
                        "token_sha256": SHA(token.encode("ascii")), "inner_chars": len(innen), "inner_sha256": SHA(innen.encode())})
        start = ende
    probes = {k: str(p.with_name(p.stem+"_"+k+".txt")) for k in ('alt', 'referenz', 'aktiv', 'gleichheit', 'felder')}
    # Tatsächliche APL-Werte nach der vollständigen Testsuite getrennt aufzeichnen.
    ausgabe = lambda expr, path: f"({expr}) ⎕NAPPEND ((⎕UCS {_codes(path)}) ⎕NCREATE 0)"
    final = " ⋄ ".join([
        '114 Stage01ChunkAssert 0',
        'RunStage07Tests',
        'Stage07QAF←¯15055671x',
        'Stage07QAC←Stage07QAF+0 0 1 ¯1 ¯2 ¯1 1 0',
        'Stage07QAT←Stage07QAF+0 1 0 0 ¯1 1 ¯1 2',
        'Stage07QAAlt←Stage07QAC OldDistance¨Stage07QAT',
        'Stage07QARef←Stage07QAC Stage06ReferenceDistance¨Stage07QAT',
        'Stage07QANeu←Stage07QAC MonsterDistance¨Stage07QAT',
        'Stage07QAGleich←Stage07QAF PatchedCounts Stage07QAF',
        'Stage07QAHin←Stage07QAF PatchedCounts (Stage07QAF+1)',
        'Stage07QAZurueck←(Stage07QAF+1) PatchedCounts Stage07QAF',
        ausgabe('⎕UCS 47+(0 1 2 3 4 5⍳Stage07QAAlt)', probes['alt']),
        ausgabe('⎕UCS 47+(0 1 2 3 4 5⍳Stage07QARef)', probes['referenz']),
        ausgabe('⎕UCS 47+(0 1 2 3 4 5⍳Stage07QANeu)', probes['aktiv']),
        ausgabe('⎕UCS 48+Stage07QANeu=Stage07QARef', probes['gleichheit']),
        ausgabe('⎕UCS 47+(0 1 2 3 4 5⍳(Stage07QAGleich,Stage07QAHin,Stage07QAZurueck))', probes['felder']),
        marker_write(TOKEN, marker)])
    abschnitte.append(final)
    outer = " ⋄ ".join("⎕EC ⎕UCS "+_codes(x) for x in abschnitte)
    serial = outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    fordere(serial.replace("{quad}", "⎕").replace("{diamond}", "⋄") == outer
            and serial.isascii() and "'" not in serial and '"' not in serial, "LX_SERIALISIERUNG")
    prefix = f":{meta['lx_new_global']}=V C "
    lines = base.decode("cp1252").splitlines(keepends=True)
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    fordere(len(hits) == 1, "LX_EINDEUTIG")
    i = hits[0]
    ending = "\r\n" if lines[i].endswith("\r\n") else "\n" if lines[i].endswith("\n") else ""
    lines[i] = f":{meta['lx_new_global']}=V C {len(outer)} 1 {len(outer)} '{serial}'"+ending
    kandidat = "".join(lines).encode("cp1252")
    c = {"schema": "APL_GERMAN_STAGE07_CHUNKED_CANDIDATE_V1", "status": "GENERATED_NOT_NATIVE_VALIDATED",
         "native_executed": False, "stage07": "NOT_ACCEPTED", "source_commit": QUELLE,
         "source_file_count": 14, "source_manifest_sha256": m["manifest_sha256"],
         "function_count": 114, "unique_function_count": 114, "function_names": namen,
         "chunk_size": 5, "tail_start": 90, "tail_chunk_size": 1, "chunk_count": len(records),
         "chunk_boundaries": GRENZEN, "chunk_records": records, "test_entrypoint": "RunStage07Tests",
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
    print("PATCH03_KANDIDAT", c["candidate_sha256"])
