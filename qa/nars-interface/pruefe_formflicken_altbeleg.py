#!/usr/bin/env python3
"""Einmalige, unabhängige Nachprüfung des unveränderten alten Native-Archivs."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import zipfile

QUELLE = "48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd"
QA = "cc5cbad5a9b21a4ce401f56bd8aa3a6f64ea289d"
RUN, JOB, ART = 48997422435, 150705839557, 16626047690
ZIP_SHA = "4a5299ccff652d7e836e5a12340a28360dc20327363c84ffe7323f45b0693a64"
BLOBS = [
    ("src/monster_bootstrap.apl", "cb94d203116afa32fb55b8ff74b8569d6e03d02c", 13),
    ("src/normative_oracle.apl", "50bfa5bce85dda8ea9c58b62c684b312fcb57d86", 69),
    ("src/source_language_catalog.apl", "f47575e1c32d915836fb96556b64b58226b90005", 6),
    ("test/stage01_fixtures.apl", "a6aa84274aa2880b053d5dd221b1654dbbd70a2c", 1),
    ("test/stage01_tests.apl", "ad59192305fef600b9a6d44ec8351c96a886dab3", 6),
]
TOKEN = f"APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE={QUELLE}|FILES=5|FX=95|TEST=STAGE01_PASS"
SHA = lambda b: hashlib.sha256(b).hexdigest()
CODE = lambda s: " ".join(str(ord(c)) for c in s)
DECODE = lambda s: "".join(map(chr, map(int, s.split())))


def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)


def git(*args):
    return subprocess.check_output(["git", *args])


def quellen():
    result = []
    for path, blob, count in BLOBS:
        raw = git("show", QUELLE + ":" + path)
        fordere(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, path)
        defs, block = [], None
        for line in raw.decode("utf-8").splitlines():
            if block is None:
                if line.startswith("∇") and line.strip() != "∇":
                    header = line[1:].strip()
                    sig = header.split(";", 1)[0].split("←", 1)[-1].strip().split()
                    name = sig[1] if len(sig) == 3 else sig[0]
                    block = (name, [header])
            elif line.strip() == "∇":
                defs.append(block)
                block = None
            else:
                block[1].append(line)
        fordere(block is None and len(defs) == count, path + "_INVENTAR")
        result.extend(defs)
    return result


def marker(t, path):
    return f"(⎕UCS {CODE(t)}) ⎕NAPPEND ((⎕UCS {CODE(path)}) ⎕NCREATE 0)"


def vector(s):
    entries = re.findall(r"\((?:⎕UCS ([0-9 ]+)|(0⍴⎕UCS 32))\)", s)
    fordere(bool(entries), "VEKTOR")
    return [DECODE(a) if a else "" for a, b in entries]


def main():
    p = pathlib.Path(sys.argv[1])
    rmeta, ameta, jmeta = [json.loads((p / x).read_text()) for x in ("run.json", "artifact.json", "jobs.json")]
    fordere(rmeta["id"] == RUN and rmeta["head_sha"] == QA and rmeta["run_attempt"] == 1
            and rmeta["status"] == "completed" and rmeta["conclusion"] == "failure", "RUN_BINDUNG")
    fordere(ameta["id"] == ART and ameta["size_in_bytes"] == 128258
            and ameta["digest"] == "sha256:" + ZIP_SHA
            and ameta["workflow_run"]["id"] == RUN and ameta["workflow_run"]["head_sha"] == QA, "ARTEFAKT_BINDUNG")
    j = next(x for x in jmeta["jobs"] if x["id"] == JOB)
    steps = {x["name"]: x["conclusion"] for x in j["steps"]}
    fordere(steps["Führe die ursprüngliche Testsuite einmal aus"] == "success"
            and steps["Prüfe die echten Rohmarken unabhängig"] == "failure", "JOB_BINDUNG")
    log = (p / "job.log").read_text(encoding="utf-8", errors="strict")
    fordere(all(x in log for x in (QA, QUELLE, "KeyError: 'qa_commit'",
                "STAGE01_FX_LAST_CONTIGUOUS_AFTER=95", "STAGE01_FINAL_MARKER_EXACT=True")), "LOG_BINDUNG")
    rawzip = (p / "original.zip").read_bytes()
    fordere(len(rawzip) == 128258 and SHA(rawzip) == ZIP_SHA, "ZIP_SHA")
    with zipfile.ZipFile(p / "original.zip") as z:
        names = set(z.namelist())
        fordere(z.testzip() is None and len(names) == len(z.namelist()) == 31, "ZIP_CRC")
        found = set()
        for line in z.read("formbelege.sha256").decode("utf-8-sig").splitlines():
            digest, path = line.split("  ", 1)
            path = path.replace("\\", "/")
            key = next(n for n in names if path.endswith("/" + n))
            fordere(key not in found and SHA(z.read(key)) == digest, "MANIFEST_" + key)
            found.add(key)
        fordere(found == names - {"formbelege.sha256"}, "MANIFEST_30")
        lese = lambda n: json.loads(z.read("formbelege/" + n).decode("utf-8-sig"))
        m, c, r = map(lese, ("source_manifest.json", "progress_candidate.json", "native_fx_progress.json"))
        fordere(m["source_commit"] == c["source_commit"] == r["source_commit"] == QUELLE, "QUELLE")
        # Der alte Bericht hat dieses Feld nicht. Die unveränderte Originaldatei
        # bleibt unverändert; die Bindung stammt aus API, Job und Archiv-Digest.
        fordere("qa_commit" not in r, "ALTBELEG_FORM")
        fordere([x["git_blob_sha1"] for x in m["ordered_files"]] == [b for _, b, _ in BLOBS], "BLOBS")
        canon = {k: v for k, v in m.items() if k != "manifest_sha256"}
        fordere(SHA(json.dumps(canon, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
                == m["manifest_sha256"] == c["source_manifest_sha256"], "QUELLMANIFEST")
        defs = quellen()
        n = [x[0] for x in defs]
        fordere(len(n) == len(set(n)) == 95 and n == m["ordered_function_names"] == c["function_names"], "NAMEN_95")
        fordere(r["runtime_verified"] and r["interpreter_executed"] and r["last_contiguous_after"] == 95
                and not r["noncontiguous_exact"] and r["errors"] == []
                and r["status"] == "NATIVE_STAGE01_KANDIDAT_PASS" and r["stage01"] == "NOT_ACCEPTED", "RECEIPT")
        fordere(len(TOKEN.encode()) == 113 and z.read("formbelege/final_native_marker.txt") == TOKEN.encode()
                and r["final_marker"]["sha256"] == SHA(TOKEN.encode()), "MARKER_113")
        raw = z.read("formbelege/candidate.ws.nars")
        fordere(SHA(raw) == c["candidate_sha256"] == r["candidate_sha256"], "KANDIDAT_SHA")
        lxrows = [l for l in raw.decode("cp1252").splitlines() if "'{quad}EC {quad}UCS " in l]
        fordere(len(lxrows) == 1, "LX")
        lx = lxrows[0].split("'", 1)[1].rsplit("'", 1)[0].replace("{quad}", "⎕").replace("{diamond}", "⋄")
        fordere(len(lx) == c["outer_lx_chars"] and SHA(lx.encode()) == c["outer_lx_sha256"], "LX_SHA")
        chunks = lx.split(" ⋄ ")
        bounds = list(range(5, 91, 5)) + [91, 92, 93, 94, 95]
        fordere(len(chunks) == 24 and c["chunk_boundaries"] == bounds, "ABSCHNITTE")
        actual = []
        for i, outer in enumerate(chunks):
            mat = re.fullmatch(r"⎕EC ⎕UCS ([0-9 ]+)", outer)
            fordere(mat is not None, "LX_FORMAT")
            inner = DECODE(mat.group(1))
            if i == 23:
                fordere(inner == "95 Stage01ChunkAssert 0 ⋄ RunStage01Tests ⋄ " + marker(TOKEN, c["marker_path"]),
                        "ORIGINALSUITE_UNVERAENDERT")
                fordere(SHA(inner.encode()) == c["final_inner_sha256"], "FINAL_SHA")
                continue
            a, q = bounds[i], c["chunk_records"][i]
            t = f"APL_GERMAN_STAGE01_CHUNK_V1|SOURCE={QUELLE}|FX=95|AFTER={a:02d}|NAME={n[a-1]}"
            fordere(z.read(f"formbelege/checkpoint_files/after_{a:02d}.txt") == t.encode(), "ROHMARKE")
            fordere(q["token"] == t and q["after"] == a and SHA(inner.encode()) == q["inner_sha256"], "ABSCHNITT_SHA")
            statements = inner.split(" ⋄ ")
            if i == 0:
                fordere(vector(statements[0]) == [
                    "z←expected Stage01PrefixFix source;actual", "  actual←⎕FX source",
                    "  :If ~expected≡actual", "      ⎕ERROR 'STAGE01_PREFIX_FX_NAME_MISMATCH'",
                    "  :EndIf", "  Stage01PrefixCount←Stage01PrefixCount+1", "  z←actual"
                ], "FX_HELFER")
                fordere(vector(statements[1]) == [
                    "z←expected Stage01ChunkAssert unused", "  :If Stage01PrefixCount≠expected",
                    "      ⎕ERROR 'CHUNK_FX_COUNT_MISMATCH'", "  :EndIf", "  z←Stage01PrefixCount"
                ] and statements[2] == "Stage01PrefixCount←0", "ZAEHL_HELFER")
                statements = statements[3:]
            fordere(statements[-2:] == [f"{a} Stage01ChunkAssert 0", marker(t, q["marker_path"])], "ABSCHNITT_ENDE")
            for stmt in statements[:-2]:
                mat = re.fullmatch(r"\(⎕UCS ([0-9 ]+)\) Stage01PrefixFix \((.*)\)", stmt)
                fordere(mat is not None, "FX_FORMAT")
                actual.append((DECODE(mat.group(1)), vector(mat.group(2))))
        fordere(actual == defs, "ALLE_95_DEFINITIONEN_BYTEGENAU")
    print("ALTBELEG_PASS CRC=31/31 MANIFEST=30/30 FX=95/95 CHUNKS=23/23 MARKER=113 QA_COMMIT_EXTERN_GEBUNDEN")


if __name__ == "__main__":
    main()
