#!/usr/bin/env python3
"""Unabhängige Prüfung der Rohmarken, nicht allein des Runner-Berichts."""
import hashlib
import json
import pathlib
import sys

SHA = "48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd"
TOKEN = ("APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE=" + SHA
         + "|FILES=5|FX=95|TEST=STAGE01_PASS").encode("ascii")
BLOBS = ["cb94d203116afa32fb55b8ff74b8569d6e03d02c",
         "50bfa5bce85dda8ea9c58b62c684b312fcb57d86",
         "f47575e1c32d915836fb96556b64b58226b90005",
         "a6aa84274aa2880b053d5dd221b1654dbbd70a2c",
         "ad59192305fef600b9a6d44ec8351c96a886dab3"]


def fordere(ok, fehler):
    if not ok:
        raise ValueError(fehler)


def main():
    p = pathlib.Path(sys.argv[1])
    qa = sys.argv[2]
    lese = lambda n: json.loads((p / n).read_text(encoding="utf-8-sig"))
    m, c, r = lese("source_manifest.json"), lese("progress_candidate.json"), lese("native_fx_progress.json")
    fordere(m["source_commit"] == c["source_commit"] == r["source_commit"] == SHA, "QUELL_SHA")
    fordere(r["qa_commit"] == qa, "QA_SHA")
    fordere([x["git_blob_sha1"] for x in m["ordered_files"]] == BLOBS, "BLOBS")
    namen = m["ordered_function_names"]
    fordere(len(namen) == len(set(namen)) == 95 and c["function_names"] == namen, "INVENTAR")
    fordere(c["test_entrypoint"] == "RunStage01Tests" and c["final_expression"] == "SAME_EC_AFTER_TEST",
            "ORIGINALSUITE")
    fordere(c["source_manifest_sha256"] == m["manifest_sha256"], "MANIFEST_BINDUNG")
    canon = {k: v for k, v in m.items() if k != "manifest_sha256"}
    fordere(hashlib.sha256(json.dumps(canon, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode("utf-8")).hexdigest()
            == m["manifest_sha256"], "MANIFEST_HASH")
    fordere(hashlib.sha256((p / "candidate.ws.nars").read_bytes()).hexdigest()
            == c["candidate_sha256"] == r["candidate_sha256"], "ARBEITSBEREICH_HASH")
    for after in list(range(5, 91, 5)) + [91, 92, 93, 94, 95]:
        want = (f"APL_GERMAN_STAGE01_CHUNK_V1|SOURCE={SHA}|FX=95"
                f"|AFTER={after:02d}|NAME={namen[after-1]}").encode("ascii")
        fordere((p / "checkpoint_files" / f"after_{after:02d}.txt").read_bytes() == want,
                f"FX_MARKER_{after}")
    fordere(len(TOKEN) == 113 and (p / "final_native_marker.txt").read_bytes() == TOKEN, "ABSCHLUSSMARKER")
    fordere(r["runtime_verified"] and r["interpreter_executed"] and r["last_contiguous_after"] == 95
            and not r["noncontiguous_exact"] and r["stage01"] == "NOT_ACCEPTED"
            and r["status"] == "NATIVE_STAGE01_KANDIDAT_PASS", "LAUFBELEG")
    print("FORMFLICKEN_NATIVE_KANDIDAT_PASS FX=95 CHUNKS=23 MARKER_BYTES=113 STUFE=NICHT_ABGENOMMEN")


if __name__ == "__main__":
    main()
