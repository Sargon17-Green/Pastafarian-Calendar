#!/usr/bin/env python3
"""Adjudikasi QA bagi ketidakpadanan koordinat mentah PHP–rujukan.

Skrip ini hanya membaca tiga artifak yang dipinkan. Ia tidak menjalankan PHP,
CI, Native atau Soak. Exit 0 bermaksud rantaian bukti konsisten; ia TIDAK
menukar raw_parity kepada PASS dan TIDAK menerima Stage56.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

PROJECT = "PC-BRANCH-PHP-MALAY"
PHP_HEAD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
PY_HEAD = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
SHIFT = -1721425
ARTIFACTS = {
    "raw": ("27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500",
            "stage56-evidence-files.sha256"),
    "trace": ("bc691ab3ab8941583301a9bd75e4f59658b2ada7a46c3ac586c1b50b6b20c29e",
              "SHA256SUMS"),
    "gate": ("4196b50fe3a470da991109d7d49b358f4b33ab3a5d00cdb8ded7a0c03bfda11d",
             "SHA256SUMS"),
}
FIELDS = {
    "bowls": ("bowls", "bowls"),
    "drop46_order": ("drop46_order", "order"),
    "response_first": ("response_first", "first"),
    "response_step": ("response_step", "step"),
    "next_bowl_id": ("next_bowl_id", "next"),
}
YEARS = (4999, 5000, 5001)
BOUNDARY_SHA = "0b46dcfe1371195bfeff178ae084f0fb4d3a05042101bcb0e5e4fed1e3810018"
CANON_CORE_SHA = "c0f5d18836dc3494affcb8122b863242e35958c7f90928608ccc0f779883a1ef"
GATE_SCRIPT_SHA = "f1a5d5ac71040913fc2f0cf4a5b75de7ebfe65059e36e69bf78a1346b83abd34"
GATE_AMENDMENT_SHA = "4ce36c6c7acede2c28ee69db937ef1fcfc327e1766a2e0b1db14df6dc6d58915"


class Failure(Exception):
    pass


def need(ok, code):
    if not ok:
        raise Failure("REPRO_" + code)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_zip(path, expected_sha, manifest_name):
    need(path.is_file(), "ARTIFACT_MISSING_" + path.name)
    raw = path.read_bytes()
    need(digest(raw) == expected_sha, "ARTIFACT_SHA_" + path.name)
    try:
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()
            names = [x.filename for x in infos]
            need(len(names) == len(set(names)), "ZIP_DUPLICATE")
            need(all(not x.is_dir() for x in infos), "ZIP_DIRECTORY")
            need(z.testzip() is None, "ZIP_CRC")
            need(manifest_name in names, "MANIFEST_MISSING")
            rows = {}
            for line in z.read(manifest_name).decode("utf-8").splitlines():
                m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
                need(m is not None, "MANIFEST_SYNTAX")
                sha, name = m.groups()
                if name.startswith("./"):
                    name = name[2:]
                p = PurePosixPath(name)
                need(not p.is_absolute() and ".." not in p.parts, "ZIP_PATH")
                need(name not in rows, "MANIFEST_DUPLICATE")
                rows[name] = sha
            need(set(rows) == set(names) - {manifest_name}, "MANIFEST_COVERAGE")
            files = {n: z.read(n) for n in rows}
            for n, sha in rows.items():
                need(digest(files[n]) == sha, "MANIFEST_HASH_" + n)
            return files, len(rows)
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        raise Failure("REPRO_ZIP_READ:" + str(exc)) from exc


def txt(files, name):
    need(name in files, "MISSING_" + name)
    return files[name].decode("utf-8").strip()


def js(files, name):
    need(name in files, "MISSING_" + name)
    return json.loads(files[name].decode("utf-8"))


def first_diff(a, b):
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return {"php_length": len(a), "python_length": len(b)}
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                return {"index": i, "php": x, "python": y}
        return None
    return None if a == b else {"php": a, "python": b}


def raw_fields(row):
    return {name: row[left] for name, (left, _) in FIELDS.items()}


def final_fields(year_row, side):
    f = year_row[side]["final"]
    return {
        "bowls": f["bowls"], "drop46_order": f["order"],
        "response_first": f["first"], "response_step": f["step"],
        "next_bowl_id": f["next"],
    }


def elapsed_seconds(value):
    parts = [float(x) for x in value.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 1:
        return parts[0]
    raise Failure("REPRO_TIME_FORMAT")


def run(args):
    raw, raw_n = read_zip(args.raw_artifact, *ARTIFACTS["raw"])
    trace, trace_n = read_zip(args.trace_artifact, *ARTIFACTS["trace"])
    gate, gate_n = read_zip(args.coordinate_gate_artifact, *ARTIFACTS["gate"])

    need(txt(raw, "stage56-php-real-evidence/PROJECT_ID.txt") == PROJECT, "RAW_PROJECT")
    need(txt(raw, "stage56-php-real-evidence/SHA.txt") == PHP_HEAD, "RAW_HEAD")
    need(txt(raw, "stage56-external-evidence/canonical-head.txt") == PY_HEAD, "RAW_ORACLE")
    need(txt(raw, "stage56-php-real-evidence/sauce-php.exit") == "0", "RAW_PHP_EXIT")
    need(txt(raw, "stage56-php-real-evidence/sauce-compare.exit") == "1", "RAW_COMPARE_EXIT")
    need(txt(raw, "stage56-php-real-evidence/sauce-compare.stderr") == "", "RAW_COMPARE_STDERR")

    sauce = js(raw, "stage56-php-real-evidence/sauce-php.json")
    comparison = js(raw, "stage56-php-real-evidence/sauce-compare-report.json")
    td = sauce["foundation_coordinate_diagnostic"]
    cd = comparison["foundation_coordinate_diagnostic"]
    need(sauce["project_id"] == PROJECT and sauce["branch_sha"] == PHP_HEAD and
         sauce["reference_source_commit"] == PY_HEAD, "RAW_IDENTITY")
    need(comparison["status"] == "MISMATCH" and comparison["stage56_accepted"] is False and
         cd["status"] == "PASS" and cd["raw_mismatch_still_fails"] is True and
         cd["php_coordinate_shift"] == SHIFT, "RAW_DIAGNOSTIC")
    need((td["php_origin_jdn"], td["reference_origin_jdn"], td["shift_jdn"],
          td["translated_calculation_jdn"]) == (-15055671, -13334246, SHIFT, -15055671),
         "COORDINATE_ORIGINS")

    tr = js(trace, "trace.json")
    need((tr["project_id"], tr["php_sha"], tr["canonical_sha"], tr["status"],
          tr["raw_parity"], tr["stage56_accepted"]) ==
         (PROJECT, PHP_HEAD, PY_HEAD, "DIAGNOSTIC_PASS", False, False), "TRACE_IDENTITY")
    need(txt(trace, "production-head.txt") == PHP_HEAD and
         txt(trace, "canonical-head.txt") == PY_HEAD and
         txt(trace, "exit-code.txt") == "0" and txt(trace, "stderr.txt") == "",
         "TRACE_RECEIPT")
    need(tr["source_hashes"]["php"]["src/Patches/CanonicalJdnBoundary56.php"] == BOUNDARY_SHA and
         tr["source_hashes"]["canonical"]["implementations/python/pastafari_calendar/core.py"] ==
         CANON_CORE_SHA, "TRACE_SOURCE_PINS")

    gr = js(gate, "report.json")
    need(txt(gate, "project-id.txt") == PROJECT and txt(gate, "prod.head") == PHP_HEAD and
         txt(gate, "canonical.head") == PY_HEAD and txt(gate, "gate.exit") == "0" and
         txt(gate, "gate.stderr") == "", "GATE_RECEIPT")
    need(gr["source_bound_coordinate_parity"] is True and gr["raw_parity"] is False and
         gr["stage56_accepted"] is False and len(gr["rows"]) == 9 and
         all(x["pass_"] is True and x["actual"] == x["expected"] for x in gr["rows"]),
         "GATE_RESULT")
    need(all(x["negative_controls"][k] != x["expected"]["counts"]
             for x in gr["rows"] for k in ("raw", "double", "left_only", "right_only")),
         "GATE_NEGATIVE_CONTROLS")
    need(gr["source_hashes"] == [BOUNDARY_SHA, CANON_CORE_SHA] and
         gr["wall_seconds"] <= 900 and gr["child_cpu_seconds"] <= 900 and
         gr["child_max_rss_kib"] <= 524288, "GATE_PINS_RESOURCES")
    resource = txt(gate, "resource.txt")
    user = re.search(r"^\s*User time \(seconds\):\s*([0-9.]+)$", resource, re.M)
    system = re.search(r"^\s*System time \(seconds\):\s*([0-9.]+)$", resource, re.M)
    wall = re.search(
        r"^\s*Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*([0-9:.]+)$",
        resource, re.M,
    )
    need(user is not None and system is not None and wall is not None,
         "RESOURCE_RECEIPT_PARSE")
    resource_cpu = float(user.group(1)) + float(system.group(1))
    resource_wall = elapsed_seconds(wall.group(1))
    need(resource_cpu <= 900 and resource_wall <= 900 and
         abs(resource_wall - gr["wall_seconds"]) <= 2,
         "RESOURCE_RECEIPT_LIMITS")
    source_lines = txt(gate, "source-sha256.txt").splitlines()
    source_hashes = {line.split("  ", 1)[1].rsplit("/", 1)[-1]:
                     line.split("  ", 1)[0] for line in source_lines}
    need(source_hashes.get("coordinate_parity_gate.py") == GATE_SCRIPT_SHA and
         source_hashes.get("COORDINATE_PARITY_AMENDMENT_A_20261207.md") ==
         GATE_AMENDMENT_SHA, "GATE_SCRIPT_PINS")

    raw_rows = {x["year"]: x for x in sauce["records"]}
    translated_rows = {x["year"]: x for x in td["translated_records"]}
    compare_rows = {x["year"]: x for x in comparison["years"]}
    trace_rows = {x["year"]: x for x in tr["years"]}
    need(all(set(x) == set(YEARS) for x in
             (raw_rows, translated_rows, compare_rows, trace_rows)), "YEAR_COVERAGE")

    results = []
    for year in YEARS:
        r, a, c, t = raw_rows[year], translated_rows[year], compare_rows[year], trace_rows[year]
        need(r["target_jdn"] == a["target_jdn"] == c["target_jdn"] == t["target"],
             "TARGET_" + str(year))
        need(c["status"] == "MISMATCH" and t["status"] == "PASS" and
             t["raw_first_difference"] == {"path": "/counts/0", "php": "3442851", "python": "1"} and
             t["translated_first_difference"] is None, "YEAR_STATUS_" + str(year))
        raw = raw_fields(r)
        adapted = raw_fields(a)
        canonical = final_fields(t, "canonical")
        translated = final_fields(t, "translated")
        need(adapted == translated == canonical, "TRANSLATED_FIELDS_" + str(year))
        need(t["translated"]["drops"] == t["canonical"]["drops"] and
             len(t["translated"]["drops"]) == 46, "DROP_TRACE_" + str(year))
        differences = {field: first_diff(raw[field], canonical[field]) for field in FIELDS}
        mismatch_fields = [field for field, diff in differences.items() if diff is not None]
        need(set(mismatch_fields) == set(c["mismatch_fields"]) and
             c["first_differences"] == differences, "RAW_DIFFERENCES_" + str(year))
        results.append({
            "year": year,
            "raw_mismatch_fields": mismatch_fields,
            "raw_first_differences": differences,
            "translated_fields_match": True,
            "translated_drop_trace_match": True,
            "translated_drop_count": 46,
        })
    need(set().union(*(set(x["raw_mismatch_fields"]) for x in results)) == set(FIELDS),
         "ALL_FIVE_RAW_FIELDS")

    report = {
        "project_id": PROJECT,
        "status": "RAW_COORDINATE_CAUSE_REPRODUCED_NOT_ACCEPTANCE",
        "production_head": PHP_HEAD,
        "canonical_source_commit": PY_HEAD,
        "coordinate_shift_jdn": SHIFT,
        "first_divergence": {"path": "/counts/0", "php": "3442851", "python": "1"},
        "years": results,
        "artifact_pins": {
            "raw_sha256": ARTIFACTS["raw"][0], "raw_manifest_entries": raw_n,
            "trace_sha256": ARTIFACTS["trace"][0], "trace_manifest_entries": trace_n,
            "coordinate_gate_sha256": ARTIFACTS["gate"][0], "gate_manifest_entries": gate_n,
        },
        "coordinate_gate": {
            "source_bound_coordinate_parity": True, "pairs_passed": 9,
            "inner_gate_exit": 0, "ci_job_pass": False,
            "workflow_run_id": 48016876253, "job_id": 147307966070,
            "workflow_run_conclusion": "failure",
            "post_gate_failure": "AttributeError: NoneType.group in the resource-time parser",
            "corrected_resource_parser": "PASS",
            "resource_cpu_seconds": resource_cpu, "resource_wall_seconds": resource_wall,
            "wall_seconds": gr["wall_seconds"], "child_cpu_seconds": gr["child_cpu_seconds"],
            "child_max_rss_kib": gr["child_max_rss_kib"],
        },
        "workflow_runs": {
            "raw_mismatch": {"run_id": 46142645805, "conclusion": "failure",
                             "job_id": 140971780911, "artifact_id": 15263468829},
            "translated_trace": {"run_id": 46183249911, "conclusion": "success",
                                 "job_id": 141097362489, "artifact_id": 15277509886},
        },
        "raw_parity": False,
        "stage56_accepted": False,
        "q4_native_full": "NOT_RUN",
        "production_changed": False,
    }
    out = args.output_dir.resolve()
    need(not out.exists(), "OUTPUT_EXISTS")
    out.mkdir(parents=True)
    data = (json.dumps(report, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")
    (out / "raw-coordinate-reproducer-report.json").write_bytes(data)
    (out / "raw-coordinate-reproducer-report.sha256").write_text(
        digest(data) + "  raw-coordinate-reproducer-report.json\n", encoding="ascii")
    print("RAW_COORDINATE_CAUSE_REPRODUCED_NOT_ACCEPTANCE " + digest(data))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-artifact", required=True, type=Path)
    p.add_argument("--trace-artifact", required=True, type=Path)
    p.add_argument("--coordinate-gate-artifact", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    args = p.parse_args()
    try:
        return run(args)
    except Failure as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print("REPRO_INPUT_ERROR:" + repr(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())