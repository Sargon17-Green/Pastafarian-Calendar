#!/usr/bin/env python3
"""Persediaan Q4 yang dipinkan; mengasingkan input calon daripada oracle."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import urllib.request
import zipfile

REPO = "Sargon17-Green/Pastafarian-Calendar"
QA_BRANCH = "PHP+Bahasa-Melayu-source-shape-qa"
PRODUCTION_HEAD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
Q4_PREP_RUN = 48266702402
Q4_PREP_HEAD = "0dc46ca5efd6344d9e5241749a40ecdef5d494ad"
Q4_PREP_ARTIFACT = 16264314560
Q4_PREP_NAME = "php-malay-q4-preparation-0dc46ca5efd6344d9e5241749a40ecdef5d494ad"
Q4_PREP_SHA256 = "08ca5e1730c1c0120f7624a0742bfc720a00f9c2f0d91884dea5885b6e7568a9"
Q4_PREFLIGHT_BLOB = "6e5263cc50817a95ff8796b191bd40f94827ebfa"
INPUT_SHA256 = "ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e"
EXPECTED_SHA256 = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
STRUCTURE_SHA256 = "285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7"


def require(condition, code):
    if not condition:
        raise RuntimeError("Q4_PREFLIGHT_" + code)


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], timeout=30)


def verify_clean(root, expected):
    require(git(root, "rev-parse", "HEAD").decode().strip() == expected, "HEAD")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"), "DIRTY")


def api_json(path):
    token = os.environ.get("GH_TOKEN")
    require(bool(token), "GH_TOKEN")
    request = urllib.request.Request(
        "https://api.github.com/repos/" + REPO + "/" + path,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "PC-BRANCH-PHP-MALAY-Q4",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        require(response.status == 200, "API_STATUS")
        return json.loads(response.read())


def verify_manifest(root, manifest_name, allow_nested_manifests=False):
    root = Path(root)
    manifest = root / manifest_name
    require(manifest.is_file(), "MANIFEST_MISSING_" + manifest_name)
    listed = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        parts = line.split("  ", 1)
        require(len(parts) == 2, "MANIFEST_FORMAT")
        digest, name = parts
        name = name.removeprefix("./")
        rel = PurePosixPath(name)
        require(not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,
                "MANIFEST_PATH")
        require(name not in listed, "MANIFEST_DUPLICATE")
        path = root.joinpath(*rel.parts)
        require(path.is_file() and sha_file(path) == digest, "MANIFEST_HASH_" + name)
        listed.add(name)
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p != manifest and not (
            allow_nested_manifests and p.name == "MANIFEST.sha256" and p.parent != root
        )
    }
    require(listed == actual and bool(listed), "MANIFEST_COVERAGE")
    return len(listed)


def extract_safe(archive, destination):
    with zipfile.ZipFile(archive) as zf:
        require(zf.testzip() is None, "ZIP_CRC")
        names = set()
        for info in zf.infolist():
            name = info.filename
            rel = PurePosixPath(name)
            mode = info.external_attr >> 16
            require(name not in names, "ZIP_DUPLICATE")
            names.add(name)
            require(not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,
                    "ZIP_PATH")
            require(not stat.S_ISLNK(mode), "ZIP_SYMLINK")
        zf.extractall(destination)


def write_manifest(root):
    root = Path(root)
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS"):
        rows.append(sha_file(path) + "  " + path.relative_to(root).as_posix())
    require(rows, "OUTPUT_MANIFEST_EMPTY")
    (root / "SHA256SUMS").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(rows)


def copy_checked(source, destination, expected_sha, label):
    source = Path(source)
    require(source.is_file() and sha_file(source) == expected_sha, label + "_SHA")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(source.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qa-root", required=True, type=Path)
    parser.add_argument("--production-root", required=True, type=Path)
    parser.add_argument("--preparation-zip", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--expected-qa-head", required=True)
    args = parser.parse_args()

    qa = args.qa_root.resolve(strict=True)
    production = args.production_root.resolve(strict=True)
    archive = args.preparation_zip.resolve(strict=True)
    output = args.output.resolve()
    require(qa != production and output != qa and output != production and
            qa not in output.parents and production not in output.parents and
            not output.exists(), "LOCATIONS")
    verify_clean(qa, args.expected_qa_head)
    verify_clean(production, PRODUCTION_HEAD)
    require(sha_file(archive) == Q4_PREP_SHA256, "PREPARATION_ARCHIVE_SHA")
    require(git(qa, "rev-parse", "HEAD:tools/stage56_gmp_qa/q4_preflight_20261209.py").decode().strip()
            == Q4_PREFLIGHT_BLOB, "Q4_PREFLIGHT_SCRIPT_BLOB")

    run = api_json("actions/runs/" + str(Q4_PREP_RUN))
    artifact = api_json("actions/artifacts/" + str(Q4_PREP_ARTIFACT))
    require(run.get("id") == Q4_PREP_RUN and run.get("status") == "completed" and
            run.get("conclusion") == "success" and run.get("head_branch") == QA_BRANCH and
            run.get("head_sha") == Q4_PREP_HEAD, "PREPARATION_RUN_IDENTITY")
    workflow_run = artifact.get("workflow_run") or {}
    require(artifact.get("id") == Q4_PREP_ARTIFACT and
            artifact.get("name") == Q4_PREP_NAME and artifact.get("expired") is False and
            artifact.get("digest") == "sha256:" + Q4_PREP_SHA256 and
            workflow_run.get("id") == Q4_PREP_RUN and
            workflow_run.get("head_sha") == Q4_PREP_HEAD, "PREPARATION_ARTIFACT_IDENTITY")

    output.mkdir(parents=True)
    extracted = output / "preparation"
    extracted.mkdir()
    extract_safe(archive, extracted)
    outer_count = verify_manifest(extracted, "MANIFEST.sha256")
    output_manifest_count = verify_manifest(extracted / "q4-output", "MANIFEST.sha256", allow_nested_manifests=True)

    q4_input = extracted / "q4-input"
    require(q4_input.is_dir(), "INPUT_DIRECTORY")
    preflight_out = output / "verified-prior-evidence"
    command = [
        sys.executable, "-B",
        str(qa / "tools/stage56_gmp_qa/q4_preflight_20261209.py"),
        str(q4_input), str(production), str(preflight_out),
    ]
    result = subprocess.run(command, cwd=qa, capture_output=True, timeout=180)
    (output / "q4-preflight.stdout.txt").write_bytes(result.stdout)
    (output / "q4-preflight.stderr.txt").write_bytes(result.stderr)
    (output / "q4-preflight.exit.txt").write_text(str(result.returncode) + "\n")
    require(result.returncode == 0 and not result.stderr, "PRIOR_EVIDENCE_PREFLIGHT")
    preflight = json.loads((preflight_out / "q4-preflight.json").read_text(encoding="utf-8"))
    require(preflight.get("status") == "Q4_PREPARED_NOT_DISPATCHED" and
            preflight.get("production_head") == PRODUCTION_HEAD and
            preflight.get("q1", {}).get("status") == "PASS" and
            preflight.get("q2", {}).get("status") == "LIMITED_PASS_NOT_ACCEPTANCE" and
            preflight.get("q3", {}).get("status") == "NEGATIVE_RECOVERY_PASS_NOT_ACCEPTANCE" and
            preflight.get("external_raw_differential", {}).get("status") == "MISMATCH" and
            preflight.get("external_raw_differential", {}).get("raw_mismatch_still_fails") is True and
            preflight.get("stage56_accepted") is False and
            preflight.get("production_mutated") is False, "PRIOR_EVIDENCE_STATUS")

    q3 = preflight_out / "q3-artifact"
    input_source = q3 / "q2-input.json"
    expected_source = q3 / "q2-expected.json"
    structure_source = q3 / "q2-structure.json"
    require(sha_file(input_source) == INPUT_SHA256, "INPUT_SOURCE_SHA")
    require(sha_file(expected_source) == EXPECTED_SHA256, "EXPECTED_SOURCE_SHA")
    require(sha_file(structure_source) == STRUCTURE_SHA256, "STRUCTURE_SOURCE_SHA")

    candidate_dir = output / "candidate-input"
    candidate_dir.mkdir()
    copy_checked(input_source, candidate_dir / "q2-input.json", INPUT_SHA256, "INPUT")
    input_json = json.loads((candidate_dir / "q2-input.json").read_text(encoding="utf-8"))
    require(input_json.get("source_commit") == "cc2cf0b422757a5e7c33218ce30cffa8f99c6786" and
            input_json.get("status") == "Q2_INPUT_ONLY_NOT_ACCEPTANCE" and
            not any(key in input_json for key in ("expected", "records", "structures")),
            "INPUT_SCOPE")
    (candidate_dir / "metadata.json").write_text(json.dumps({
        "project_id": "PC-BRANCH-PHP-MALAY",
        "qa_head": args.expected_qa_head,
        "production_head": PRODUCTION_HEAD,
        "canonical_source": "cc2cf0b422757a5e7c33218ce30cffa8f99c6786",
        "input_sha256": INPUT_SHA256,
        "preparation_run": Q4_PREP_RUN,
        "preparation_artifact": Q4_PREP_ARTIFACT,
        "preparation_artifact_sha256": Q4_PREP_SHA256,
        "oracle_material_included": False,
    }, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    candidate_manifest_count = write_manifest(candidate_dir)

    oracle_dir = output / "oracle-freeze"
    oracle_dir.mkdir()
    copy_checked(expected_source, oracle_dir / "expected.json", EXPECTED_SHA256, "EXPECTED")
    copy_checked(structure_source, oracle_dir / "q2-structure.json", STRUCTURE_SHA256, "STRUCTURE")
    (oracle_dir / "q4-preflight.json").write_bytes(
        (preflight_out / "q4-preflight.json").read_bytes()
    )
    (oracle_dir / "metadata.json").write_text(json.dumps({
        "project_id": "PC-BRANCH-PHP-MALAY",
        "qa_head": args.expected_qa_head,
        "production_head": PRODUCTION_HEAD,
        "canonical_source": "cc2cf0b422757a5e7c33218ce30cffa8f99c6786",
        "expected_sha256": EXPECTED_SHA256,
        "structure_sha256": STRUCTURE_SHA256,
        "preparation_artifact_sha256": Q4_PREP_SHA256,
        "candidate_job_must_not_download_this_artifact": True,
    }, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    oracle_manifest_count = write_manifest(oracle_dir)

    summary_dir = output / "preflight-summary"
    summary_dir.mkdir()
    (summary_dir / "q4-preflight.json").write_bytes(
        (preflight_out / "q4-preflight.json").read_bytes()
    )
    (summary_dir / "metadata.json").write_text(json.dumps({
        "project_id": "PC-BRANCH-PHP-MALAY",
        "qa_head": args.expected_qa_head,
        "production_head": PRODUCTION_HEAD,
        "preparation_run": Q4_PREP_RUN,
        "preparation_head": Q4_PREP_HEAD,
        "preparation_artifact": Q4_PREP_ARTIFACT,
        "preparation_artifact_sha256": Q4_PREP_SHA256,
        "outer_manifest_files": outer_count,
        "q4_output_manifest_files": output_manifest_count,
        "candidate_input_manifest_files": candidate_manifest_count,
        "oracle_manifest_files": oracle_manifest_count,
        "q4_native_authorized_by_owner": True,
        "raw_coordinate_result": "HISTORICAL_COORDINATE_MISMATCH",
        "raw_parity": False,
    }, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    write_manifest(summary_dir)

    require(not git(qa, "status", "--porcelain", "--untracked-files=all") and
            not git(production, "status", "--porcelain", "--untracked-files=all"),
            "CHECKOUTS_DIRTY")
    print("Q4_PREFLIGHT_READY prior=Q1_Q2_Q3_AND_ORIGINAL_GATES_VERIFIED raw_parity=false candidate_input_isolated=true")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, AssertionError, RuntimeError,
            subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
