#!/usr/bin/env python3
"""Pengesah persediaan Q4; tidak melaksanakan atau menghantar Native penuh."""
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

PROJECT = "PC-BRANCH-PHP-MALAY"
PRODUCTION_HEAD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
CANONICAL_SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
QA_Q1_HEAD = "14a7f39f0b74421c6fbf78c6f893e4b9c16ba80a"
QA_Q2_HEAD = "f73d32feea1e7ce8f0d0279fbdd3adb5f2a385a1"
QA_Q3_HEAD = "27d5d0697277a4278c5bc7a6a9635c3d83f7aca7"
Q1_RUN = 48158850584
Q1_ARTIFACT = 16212464388
Q1_DIGEST = "fd93d4f3db96ef81b25d935c303a3c4bd10d3e502a096a9ad59689de968b31a1"
Q2_RUN = 48255064673
Q2_ARTIFACT = 16260901686
Q2_DIGEST = "55bff981dbe71a053fbe245745ca48fbc0eb06e50fc51de98ce8bdabf56cadbb"
Q3_RUN = 48263885939
Q3_ARTIFACT = 16264860590
Q3_DIGEST = "56c27c325f1437f2c9a86e872302bf3b7b855993e3a5a575a52af2164a4fe205"
EXT_RUN = 46142645805
EXT_ARTIFACT = 15263468829
EXT_DIGEST = "27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500"
EXPECTED_SHA = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
Q2_STRUCTURE_SHA = "285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7"

WORKFLOWS = {
    ".github/workflows/canonical-names-lock.yml": "22ab2a9aed7020f8dea8a23dd144ddc169a4b7ee",
    ".github/workflows/php-malay-stage36-discovery18.yml": "44b5c6b756505d0510e7dcb08ecdf12d28a2edc3",
    ".github/workflows/php-malay-stage56-slices.yml": "924e7402d2dbf576bca2d36fd0bcb83a76efc6ae",
    ".github/workflows/php-malay-stage56-unbounded-choice.yml": "05314916cb6e9de3ebd4d410ff9113aa890bbd07",
    ".github/workflows/php-malay-stage56-weaving-b1.yml": "5ad612acda20206d5323efe9f67178076ba7ef19",
    ".github/workflows/stage56-php-malay-cutlet-oracle.yml": "784345975755965957adf2fd38d5d2d1c9720545",
}
CANONICAL_JOBS = [
    "stage55-five-components-native",
    "stage56-structure-provider-native",
    "stage56-production-slices-native",
    "stage56-weaving-frontier-b1-native",
    "stage56-weaving-rank-b2-native",
    "stage56-weaving-adjoint-b3-native",
    "stage56-weaving-ranker-b4-native",
    "stage56-isolated-gmp-qa",
    "stage56-isolated-gmp-medium-qa",
    "stage56-real-year-profile-b5-preflight-native",
    "external-reference-differential",
]
SUCCESS_JOBS = set(CANONICAL_JOBS[:-1])
TIMEOUTS = {
    "stage55-five-components-native": 20,
    "stage56-structure-provider-native": 17,
    "stage56-production-slices-native": 17,
    "stage56-weaving-frontier-b1-native": 16,
    "stage56-weaving-rank-b2-native": 16,
    "stage56-weaving-adjoint-b3-native": 16,
    "stage56-weaving-ranker-b4-native": 16,
    "stage56-isolated-gmp-qa": 65,
    "stage56-isolated-gmp-medium-qa": 20,
    "stage56-real-year-profile-b5-preflight-native": 3,
    "external-reference-differential": 70,
}


def wajib(ok, code):
    if not ok:
        raise RuntimeError("Q4_PREFLIGHT_" + code)


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def git_blob(path):
    raw = Path(path).read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def baca(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def semak_manifest(root, manifest, prefix=None):
    root = Path(root)
    rows = []
    for line in Path(manifest).read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if prefix and name.startswith(prefix):
            name = name[len(prefix):]
        if name.startswith("./"):
            name = name[2:]
        path = root / name
        wajib(path.is_file() and sha_file(path) == digest, "MANIFEST_" + name)
        rows.append(name)
    wajib(bool(rows) and len(rows) == len(set(rows)), "MANIFEST_COUNT")
    return rows


def semak_sums(root, sums_file):
    root = Path(root)
    rows = []
    for line in Path(sums_file).read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = root / name
        wajib(path.is_file() and sha_file(path) == digest, "SHA256SUMS_" + name)
        rows.append(name)
    wajib(bool(rows) and len(rows) == len(set(rows)), "SHA256SUMS_COUNT")
    return rows


def semak_zip(path, target):
    with zipfile.ZipFile(path) as z:
        wajib(z.testzip() is None, "ZIP_CRC_" + Path(path).name)
        z.extractall(target)


def semak_run(run, run_id, head, branch, conclusion):
    wajib(run["id"] == run_id and run["status"] == "completed" and
          run["conclusion"] == conclusion and run["head_sha"] == head and
          run["head_branch"] == branch, "RUN_" + str(run_id))


def semak_artifak(meta, artifact_id, digest, run_id, head):
    wajib(meta["id"] == artifact_id and meta["expired"] is False and
          meta["digest"] == "sha256:" + digest and
          meta["workflow_run"]["id"] == run_id and
          meta["workflow_run"]["head_sha"] == head, "ARTIFAK_" + str(artifact_id))


def job_map(jobs):
    return {job["name"]: job for job in jobs["jobs"]}


def semak_job(jobs, name, conclusion):
    item = job_map(jobs).get(name)
    wajib(item is not None and item["status"] == "completed" and
          item["conclusion"] == conclusion, "JOB_" + name)
    return item


def blok_kerja(source, job_id):
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines) if line == "  " + job_id + ":"), None)
    wajib(start is not None, "JOB_TIDAK_DITEMUI_" + job_id)
    end = next((i for i in range(start + 1, len(lines))
                if re.match(r"^  [A-Za-z0-9_-]+:\s*$", lines[i])), len(lines))
    return "\n".join(lines[start:end])


def main():
    wajib(len(sys.argv) == 4, "PENGGUNAAN_INPUT_PRODUCTION_OUTPUT")
    inp, production, out = (Path(x).resolve() for x in sys.argv[1:])
    wajib(inp.is_dir() and production.is_dir() and not out.exists(), "LOKASI")
    out.mkdir(parents=True)
    q3_dir = out / "q3-artifact"
    ext_dir = out / "external-artifact"
    q2_dir = out / "q2-artifact"
    q1_dir = out / "q1-freeze"
    q3_dir.mkdir()
    ext_dir.mkdir()
    q2_dir.mkdir()
    q1_dir.mkdir()

    q1_run = baca(inp / "q1-run.json")
    q1_jobs = baca(inp / "q1-jobs.json")
    q1_meta = baca(inp / "q1-artifact-metadata.json")
    q2_run = baca(inp / "q2-run.json")
    q2_jobs = baca(inp / "q2-jobs.json")
    q2_meta = baca(inp / "q2-artifact-metadata.json")
    q3_run = baca(inp / "q3-run.json")
    q3_jobs = baca(inp / "q3-jobs.json")
    q3_meta = baca(inp / "q3-artifact-metadata.json")
    ext_run = baca(inp / "external-run.json")
    ext_jobs = baca(inp / "external-jobs.json")
    ext_meta = baca(inp / "external-artifact-metadata.json")

    semak_run(q1_run, Q1_RUN, QA_Q1_HEAD, "PHP+Bahasa-Melayu-source-shape-qa", "success")
    semak_job(q1_jobs, "Pembekuan Q1 bebas", "success")
    semak_artifak(q1_meta, Q1_ARTIFACT, Q1_DIGEST, Q1_RUN, QA_Q1_HEAD)
    semak_job(q2_jobs, "Kelayakan Q2 terhad", "success")
    semak_run(q2_run, Q2_RUN, QA_Q2_HEAD, "PHP+Bahasa-Melayu-source-shape-qa", "success")
    semak_artifak(q2_meta, Q2_ARTIFACT, Q2_DIGEST, Q2_RUN, QA_Q2_HEAD)
    semak_job(q3_jobs, "Kelayakan Q3 penolakan dan pemulihan", "success")
    semak_run(q3_run, Q3_RUN, QA_Q3_HEAD, "PHP+Bahasa-Melayu-source-shape-qa", "success")
    semak_artifak(q3_meta, Q3_ARTIFACT, Q3_DIGEST, Q3_RUN, QA_Q3_HEAD)
    semak_run(ext_run, EXT_RUN, PRODUCTION_HEAD, "PHP+Bahasa-Melayu", "failure")
    for name in SUCCESS_JOBS:
        semak_job(ext_jobs, name, "success")
    semak_job(ext_jobs, "external-reference-differential", "failure")
    semak_artifak(ext_meta, EXT_ARTIFACT, EXT_DIGEST, EXT_RUN, PRODUCTION_HEAD)

    q3_zip = inp / "q3-artifact.zip"
    ext_zip = inp / "external-artifact.zip"
    wajib(sha_file(q3_zip) == Q3_DIGEST, "Q3_ZIP_DIGEST")
    wajib(sha_file(ext_zip) == EXT_DIGEST, "EXTERNAL_ZIP_DIGEST")
    semak_zip(q3_zip, q3_dir)
    semak_zip(ext_zip, ext_dir)
    q3_manifest = semak_manifest(q3_dir, q3_dir / "MANIFEST.sha256")
    q3_candidate = q3_dir / "q3-candidate"
    q3_sums = semak_sums(q3_candidate, q3_candidate / "SHA256SUMS")
    q3_report = baca(q3_candidate / "q3-report.json")
    q3_provenance = baca(q3_candidate / "provenance.json")
    q3_resource = q3_provenance["q3"]
    wajib(q3_provenance["runner_exit"] == 0 and q3_provenance["cleanup"] is True and
          q3_provenance["overlay_reverse_exact"] is True and
          q3_provenance["stage56_accepted"] is False and
          q3_provenance["q3_accepted"] is False and
          q3_provenance["status"] == "Q3_NEGATIVE_RECOVERY_PASS_NOT_STAGE56_ACCEPTANCE",
          "Q3_PROVENANCE")
    wajib(q3_report["status"] == "Q3_FAIL_CLOSED_PASS" and
          q3_report["stage55_invalid"] == 6 and q3_report["stage55_budgets"] == 2 and
          q3_report["stage55_recoveries"] == 1 and q3_report["stage55_positive_targets"] == 0 and
          q3_report["provider_invalid_cases"] == 8 and q3_report["gate_invalid_cases"] == 3 and
          q3_report["patch22_mismatch"] == 1 and q3_report["coordinate_underflow"] == 1 and
          q3_report["coordinate_overflow"] == 1 and q3_report["rank_cases"] == 2 and
          q3_report["rank_bounds"] == 4 and q3_report["cache_failure_recovery"] == 1 and
          q3_report["nonmutation"] is True and q3_report["oracle_loaded"] is False,
          "Q3_REPORT")
    wajib(q3_resource["address_space_bytes"] == 536870912 and q3_resource["enomem"] == 0 and
          q3_resource["cpu_s"] <= 900 and q3_resource["wall_s"] <= 900 and
          q3_resource["rss_kib"] <= 524288, "Q3_RESOURCE")

    q2_zip = q3_dir / "q2-artifact.zip"
    wajib(sha_file(q2_zip) == Q2_DIGEST, "Q2_NESTED_ZIP_DIGEST")
    semak_zip(q2_zip, q2_dir)
    q2_manifest = semak_manifest(
        q2_dir, q2_dir / "MANIFEST.sha256",
        "/home/runner/work/_temp/q2-evidence/"
    )
    q1_zip = q2_dir / "q1-freeze-artifact.zip"
    wajib(sha_file(q1_zip) == Q1_DIGEST, "Q1_NESTED_ZIP_DIGEST")
    semak_zip(q1_zip, q1_dir)
    wajib((q1_dir / "MANIFEST.sha256").read_bytes() ==
          (q2_dir / "q1-freeze" / "MANIFEST.sha256").read_bytes(),
          "Q1_NESTED_MANIFEST_COPY")
    q1_manifest = semak_manifest(q1_dir, q1_dir / "MANIFEST.sha256")
    q2_candidate = q2_dir / "q2-candidate"
    semak_sums(q2_candidate, q2_candidate / "SHA256SUMS")
    q2_prov = baca(q2_candidate / "provenance.json")
    q2_compare = baca(q2_dir / "q2-comparison.json")
    q2_structure = baca(q2_dir / "q2-structure.json")
    q2_actual = baca(q2_candidate / "actual.json")
    wajib(sha_file(q2_dir / "expected.json") == EXPECTED_SHA and
          sha_file(q2_dir / "q2-structure.json") == Q2_STRUCTURE_SHA,
          "Q2_EXPECTED_SHA")
    wajib(q2_prov["runner_exit"] == 0 and q2_prov["cleanup"] is True and
          q2_prov["status"] == "CALON_SELESAI_AUDIT_BEBAS_DIPERLUKAN" and
          q2_prov["stage56_accepted"] is False and q2_prov["q2_accepted"] is False,
          "Q2_PROVENANCE")
    wajib(q2_compare["status"] == "Q2_NINE_TARGETS_COMPARISON_ONLY" and
          q2_compare["target_count"] == 9 and q2_compare["component_count"] == 45 and
          q2_compare["year_seams"] == 2 and q2_compare["stage56_accepted"] is False,
          "Q2_COMPARISON")
    wajib(q2_structure["status"] == "Q2_STRUCTURE_PYTHON_ONLY" and
          q2_structure["internal_seam_count"] == 19 and
          q2_structure["internal_seam_target_count"] == 38 and
          q2_structure["internal_seam_component_count"] == 190,
          "Q2_STRUCTURE")
    wajib(q2_actual.get("status") == "Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE",
          "Q2_ACTUAL_STATUS_" + repr(q2_actual.get("status")))
    wajib(len(q2_actual.get("records", [])) == 9,
          "Q2_ACTUAL_RECORDS_" + str(len(q2_actual.get("records", []))))
    wajib(len(q2_actual.get("internal_seams", [])) == 19,
          "Q2_ACTUAL_SEAMS_" + str(len(q2_actual.get("internal_seams", []))))

    q1_nested_meta = baca(q2_dir / "q1-artifact-metadata.json")
    q1_nested_run = baca(q2_dir / "q1-run.json")
    wajib(q1_nested_meta["id"] == Q1_ARTIFACT and
          q1_nested_meta["digest"] == "sha256:" + Q1_DIGEST and
          q1_nested_run["id"] == Q1_RUN and q1_nested_run["conclusion"] == "success",
          "Q1_NESTED_IDENTITY")

    ext_manifest = semak_manifest(ext_dir, ext_dir / "stage56-evidence-files.sha256")
    differential = baca(ext_dir / "stage56-external-evidence/differential-report.json")
    sauce = baca(ext_dir / "stage56-php-real-evidence/sauce-compare-report.json")
    gates = baca(ext_dir / "stage56-external-evidence/external-gates.json")
    wajib(differential["status"] == "EXTERNAL_SEMANTIC_DIFFERENTIAL_PASS_NOT_PHP_B5" and sauce["status"] == "MISMATCH" and
          sauce["stage56_accepted"] is False and
          sauce["foundation_coordinate_diagnostic"]["status"] == "PASS" and
          sauce["foundation_coordinate_diagnostic"]["raw_mismatch_still_fails"] is True,
          "RAW_DIFFERENTIAL_STATUS")
    years = {item["year"]: item for item in sauce["years"]}
    wajib(set(years) == {4999, 5000, 5001}, "RAW_DIFFERENTIAL_YEARS")
    for year in (4999, 5000, 5001):
        wajib(years[year]["status"] == "MISMATCH" and
              {"bowls", "drop46_order", "response_first", "next_bowl_id"}.issubset(
                  set(years[year]["mismatch_fields"])),
              "RAW_DIFFERENTIAL_FIELDS_" + str(year))
    wajib(gates["status"] == "EXTERNAL_GATE_WITNESS_QA_ONLY_NOT_PHP_PRODUCTION" and
          gates["independent_scroll_oracle"] == "NOT_ASSESSED_HERE" and
          gates["php_production_export"] == "NOT_GENERATED_HERE",
          "EXTERNAL_GATE_SCOPE")

    workflow_inventory = []
    for rel, expected_blob in WORKFLOWS.items():
        path = production / rel
        wajib(path.is_file() and git_blob(path) == expected_blob, "WORKFLOW_BLOB_" + rel)
        source = path.read_text(encoding="utf-8")
        workflow_inventory.append({
            "path": rel,
            "git_blob": expected_blob,
            "branch_filter": "PHP+Bahasa-Melayu" in source,
            "workflow_dispatch": "workflow_dispatch:" in source,
        })
    wajib(all(item["branch_filter"] for item in workflow_inventory), "WORKFLOW_BRANCH_FILTERS")
    dispatch = {item["path"]: item["workflow_dispatch"] for item in workflow_inventory}
    wajib(dispatch[".github/workflows/canonical-names-lock.yml"] is False and
          dispatch[".github/workflows/php-malay-stage56-slices.yml"] is True and
          dispatch[".github/workflows/php-malay-stage56-unbounded-choice.yml"] is True and
          dispatch[".github/workflows/php-malay-stage56-weaving-b1.yml"] is True and
          dispatch[".github/workflows/stage56-php-malay-cutlet-oracle.yml"] is False,
          "WORKFLOW_DISPATCH_INVENTORY")
    canonical = (production / ".github/workflows/canonical-names-lock.yml").read_text(encoding="utf-8")
    wajib("on:\n  push:\n  pull_request:" in canonical and
          "workflow_dispatch:" not in canonical, "CANONICAL_TRIGGER")
    job_inventory = []
    for job_id in CANONICAL_JOBS:
        block = blok_kerja(canonical, job_id)
        wajib("refs/heads/PHP+Bahasa-Melayu" in block, "CANONICAL_BRANCH_" + job_id)
        wajib(re.search(r"^    needs:", block, re.M) is None, "CANONICAL_NEEDS_" + job_id)
        timeout = re.search(r"^    timeout-minutes:\s*(\d+)\s*$", block, re.M)
        wajib(timeout is not None and int(timeout.group(1)) == TIMEOUTS[job_id],
              "CANONICAL_TIMEOUT_" + job_id)
        job_inventory.append({
            "id": job_id,
            "timeout_minutes": int(timeout.group(1)),
            "branch_filter": "PHP+Bahasa-Melayu",
            "needs": [],
        })
    wajib(not re.search(r"^  (stage56-q4-full-native|q4-full-native):", canonical, re.M),
          "Q4_FULL_JOB_ALREADY_EXISTS")

    result = {
        "project_id": PROJECT,
        "status": "Q4_PREPARED_NOT_DISPATCHED",
        "production_branch": "PHP+Bahasa-Melayu",
        "production_head": PRODUCTION_HEAD,
        "canonical_source_commit": CANONICAL_SOURCE,
        "qa_branch": "PHP+Bahasa-Melayu-source-shape-qa",
        "q1": {"run_id": Q1_RUN, "artifact_id": Q1_ARTIFACT, "digest": Q1_DIGEST, "status": "PASS"},
        "q2": {"run_id": Q2_RUN, "artifact_id": Q2_ARTIFACT, "digest": Q2_DIGEST, "status": "LIMITED_PASS_NOT_ACCEPTANCE"},
        "q3": {"run_id": Q3_RUN, "artifact_id": Q3_ARTIFACT, "digest": Q3_DIGEST, "status": "NEGATIVE_RECOVERY_PASS_NOT_ACCEPTANCE",
               "stage55_negative_cases": 6, "stage55_budget_cases": 2, "stage55_recovery_cases": 1,
               "resource": q3_resource},
        "external_semantic_differential": {
            "run_id": EXT_RUN,
            "status": "EXTERNAL_SEMANTIC_DIFFERENTIAL_PASS_NOT_PHP_B5"
        },
        "external_raw_differential": {"run_id": EXT_RUN, "artifact_id": EXT_ARTIFACT,
                                      "digest": EXT_DIGEST, "status": "MISMATCH",
                                      "years": [4999, 5000, 5001],
                                      "raw_mismatch_still_fails": True},
        "workflow_inventory": workflow_inventory,
        "canonical_stage56_jobs": job_inventory,
        "canonical_stage56_jobs_have_needs": False,
        "q4_full_integration_job_exists": False,
        "full_native_dispatched": False,
        "workflow_dispatch_invoked": False,
        "production_mutated": False,
        "stage56_accepted": False,
        "dispatch_ready": False,
        "dispatch_blockers": [
            "Perbandingan mentah masih MISMATCH bagi tahun 4999, 5000 dan 5001.",
            "Q1-Q3 ialah pintu terhad dan bukan penerimaan Stage56.",
            "Pelaksanaan Native Q4 penuh tidak termasuk dalam kebenaran persediaan ini."
        ],
        "q3_manifest_files": len(q3_manifest),
        "q3_candidate_sums_files": len(q3_sums),
        "q2_manifest_files": len(q2_manifest),
        "q1_manifest_files": len(q1_manifest),
        "external_manifest_files": len(ext_manifest),
    }
    (out / "q4-preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8"
    )
    md = [
        "# Persediaan Q4",
        "",
        "**Q4_PREPARED_NOT_DISPATCHED — Stage56 NOT_ACCEPTED.**",
        "",
        f"- HEAD pengeluaran: `{PRODUCTION_HEAD}`.",
        f"- Q1: run `{Q1_RUN}`, artifak `{Q1_ARTIFACT}` — PASS.",
        f"- Q2: run `{Q2_RUN}`, artifak `{Q2_ARTIFACT}` — PASS terhad sahaja.",
        f"- Q3: run `{Q3_RUN}`, artifak `{Q3_ARTIFACT}` — ujian negatif/pemulihan lulus sahaja.",
        f"- Perbandingan mentah: run `{EXT_RUN}` — MISMATCH bagi 4999, 5000 dan 5001.",
        "",
        "Q4 penuh tidak dihantar. Tiada workflow_dispatch, tiada perubahan pengeluaran, tiada gabungan atau keluaran.",
        "Perbandingan mentah kekal sebagai penghalang; diagnostik anjakan koordinat tidak mengatasinya.",
        "",
        "Pelaksanaan Q4 kelak mesti menggunakan satu proses integrasi penuh, oracle bebas berasingan, PHP 8.3.37 64-bit, had 512 MiB, CPU/masa dinding 900 saat, watchdog 898 saat, jejak peruntukan dan semakan ENOMEM.",
    ]
    (out / "q4-preparation.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Q4_PREPARED_NOT_DISPATCHED q1=PASS q2=LIMITED_PASS q3=NEGATIVE_RECOVERY_PASS raw_differential=MISMATCH full_native=NOT_RUN")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, AssertionError, RuntimeError, zipfile.BadZipFile, StopIteration) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
