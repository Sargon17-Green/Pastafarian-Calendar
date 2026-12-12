#!/usr/bin/env python3
"""Nur QA: alte gesperrte Ladeordnung mit freigegebenen Formflicken binden."""
import argparse
import hashlib
import json
import pathlib

import stage01_authorized_source as alt
import stage01_chunked_import as transport

BASIS = "b93ba0b9e4e15ba8fa7903b8bff827763b39507c"
KANDIDAT = "48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd"
QUELLZWEIG = "qa/apl-de-stage01-formflicken-quelle-20261212"
BLOBS = {
    "src/monster_bootstrap.apl": "cb94d203116afa32fb55b8ff74b8569d6e03d02c",
    "src/normative_oracle.apl": "50bfa5bce85dda8ea9c58b62c684b312fcb57d86",
    "src/source_language_catalog.apl": "f47575e1c32d915836fb96556b64b58226b90005",
    "test/stage01_fixtures.apl": "a6aa84274aa2880b053d5dd221b1654dbbd70a2c",
    "test/stage01_tests.apl": "ad59192305fef600b9a6d44ec8351c96a886dab3",
}
MARKER = "APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE=" + KANDIDAT + "|FILES=5|FX=95|TEST=STAGE01_PASS"


def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)


def laden(root):
    # Die bisherigen Sperren werden nicht umgangen: erst vollständig prüfen.
    vorher = alt.load_locked_sources(root)
    git = lambda *a: alt._run_git(root, *a)
    fordere(git("rev-parse", "refs/remotes/origin/" + QUELLZWEIG).decode().strip() == KANDIDAT,
            "KANDIDAT_ZWEIG_DRIFT")
    fordere(git("show", "-s", "--format=%P", KANDIDAT).decode().strip() == BASIS,
            "KANDIDAT_ELTERN")
    fordere(git("diff", "--name-only", BASIS, KANDIDAT).decode().splitlines()
            == ["src/normative_oracle.apl", "test/stage01_tests.apl"], "KANDIDAT_UMFANG")
    dateien, bloecke, namen = [], [], []
    for pfad, _, anzahl in alt.SOURCE_FILES:
        roh = git("show", KANDIDAT + ":" + pfad)
        blob = alt._git_blob_sha(roh)
        fordere(blob == BLOBS[pfad], "KANDIDAT_BLOB_" + pfad)
        neu = alt.parse_function_blocks(roh.decode("utf-8", errors="strict"), pfad)
        fn = [b["name"] for b in neu]
        original = next(f for f in vorher["manifest"]["ordered_files"] if f["path"] == pfad)
        fordere(len(neu) == anzahl and fn == original["function_names"], "KANDIDAT_INVENTAR_" + pfad)
        dateien.append({"path": pfad, "git_blob_sha1": blob, "file_sha256": hashlib.sha256(roh).hexdigest(),
                        "function_count": anzahl, "function_names": fn})
        namen.extend(fn)
        for b in neu:
            bloecke.append({"path": pfad, **b})
    fordere(len(namen) == len(set(namen)) == 95 and namen == vorher["manifest"]["ordered_function_names"],
            "KANDIDAT_95")
    manifest = {k: v for k, v in vorher["manifest"].items() if k != "manifest_sha256"}
    manifest.update(source_commit=KANDIDAT, source_branch=QUELLZWEIG, ordered_files=dateien)
    manifest["manifest_sha256"] = hashlib.sha256(json.dumps(
        manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    return {"manifest": manifest, "blocks": bloecke}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True, type=pathlib.Path)
    parser.add_argument("--source", required=True, type=pathlib.Path)
    parser.add_argument("--candidate", required=True, type=pathlib.Path)
    parser.add_argument("--receipt", required=True, type=pathlib.Path)
    parser.add_argument("--marker", required=True)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    geladen = laden(root)
    # Enger Monkey-Patch des alten QA-Transports; keine APL-Funktion wird ersetzt.
    transport.load_locked_sources = lambda r: geladen if r.resolve() == root else laden(r)
    transport.SOURCE_COMMIT = KANDIDAT
    transport.STAGE01_MARKER = MARKER
    fordere(len(MARKER.encode("ascii")) == 113, "MARKER_113")
    kandidat, beleg = transport.build_stage01_chunked(args.source.read_bytes(), root, args.marker)
    fordere(beleg["function_count"] == 95 and beleg["chunk_count"] == 23 and
            beleg["test_entrypoint"] == "RunStage01Tests" and beleg["final_expression"] == "SAME_EC_AFTER_TEST",
            "IMPORT_VERTRAG")
    args.candidate.write_bytes(kandidat)
    args.receipt.write_text(json.dumps(beleg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.receipt.with_name("source_manifest.json").write_text(
        json.dumps(geladen["manifest"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FORMFLICKEN_KANDIDAT_ERSTELLT", beleg["candidate_sha256"])


if __name__ == "__main__":
    main()
