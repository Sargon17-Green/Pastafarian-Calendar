#!/usr/bin/env python3
"""Bounded, baseline-only Stage56 5001 memory diagnostic.

This is a diagnostic, NOT a provider/Stage56 acceptance gate.
It runs only year 5001 once, using the exact production source and canonical
witnesses from the failed paired run. It creates a detached production worktree
and applies a byte-pinned, reversible patch ONLY to the QA harness so that:
  * provider stage/choice tracing is disabled (buildVerified(..., null));
  * DP and unrank profile environment variables are absent; and
  * round-trip timing wrappers do not write profile records.

The PHP provider, MonthWeavingRanker56, MonthWeavingInterleaving56, BigInt,
all assertions, output checks, 512 MiB address-space limit, 900 s CPU/wall
limits, 2 GiB per-file limit, and PHP memory_limit=512M remain unchanged.
The diagnostic is designed to distinguish profiling overhead from the
underlying 5001 DP/rank/unrank memory demand. It must not be run for 4999/5000.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PROJECT = "PC-BRANCH-PHP-MALAY"
PROD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
CANON = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
EXTERNAL_SHA256 = "27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500"
EXPECTED_STRUCTURE_SHA256 = "7eec10f59d0e9cfd9e432f9da6710b6dc5c8fcc28986d15f827e695fc4a3e0a9"
INSTRUMENTED_BASELINE_FILE_SHA256 = "8527b147dd02592ab0867d9b586c8c39c0bbb549658849547491a2c060ea40db"
YEAR = 5001
WALL_SECONDS = 900
ADDRESS_SPACE_BYTES = 536870912
CPU_SECONDS = 900
PER_FILE_BYTES = 2147483648
HARNESS = "tests/stage56_source_bound_php_year.php"

# Git blob SHA-1 pins independently observed at the exact production HEAD.
SOURCE_BLOBS = {
    HARNESS: "020ee3cf81b4e7291bcb4b7ad4805eb385e08528",
    "src/Patches/YearStructureProvider56.php": "8d4afe6838a31f76a8a94f5196c8f6c9e30fe73d",
    "src/Patches/MonthWeavingRanker56.php": "154010f82a37afdfd5e6735899cafcff531c2bf1",
    "src/Patches/MonthWeavingInterleaving56.php": "05a348188f1752c8f10699ea7b76ecd24ad44238",
    "src/Patches/MonthWeavingAdjoint56.php": "3ef5161edc28e298b111c352548bac865f339694",
    "src/Patches/MonthWeavingFrontier56.php": "8fe14e413581014d33fdd12a82041c095e7185c5",
    "src/Patches/UnboundedUniformChoice56.php": "394211b92351056d2449919970da81bb150b1f27",
    "src/Patches/YearStructureSlices56.php": "9435e8f17ceed7dbb3d49b4aa7f82e7e46735f79",
    "src/Patches/ContextualYear5000Anchor56.php": "6c0169b5705f1a4b06f96001e1b48210e057d9b1",
    "src/Patches/CanonicalJdnBoundary56.php": "10104e21335e04f59255e779e0963e22e6c38a4d",
    "src/BootstrapKernel.php": "c3941d94374369d0fa188346a894aa553b10ee2c",
    "tests/bootstrap.php": "19d5cacaf7ef01f8e3f4265c03462eb66b952d19",
    "tests/stage56_cutlet_semantic_oracle.php": "c71f49374539a7fccd35a85a25832d547cb65e52",
    "src/BigInt.php": "3ec9a816ed2c704998018abab36efa5a8e98d20c",
}
WITNESSES = {
    "reference.json": "46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880",
    "external-gates.json": "f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1",
    "scroll-gates-report.json": "ea04f4e97a6e3dac3ed3f7070f977fe10e1d30768c3b0a7b2727fec8ba87e7ad",
}


def need(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def file_sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        timeout=90,
    )
    return result.stdout


def clean(repo: Path, expected_head: str) -> None:
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    need(head == expected_head, f"HEAD_MISMATCH:{repo}:{head}")
    status = git(repo, "status", "--porcelain", "--untracked-files=all")
    need(status == b"", f"DIRTY_CHECKOUT:{repo}")


def no_profile_harness(original: bytes) -> bytes:
    # The source blob is pinned before this transformation. Use exact anchors;
    # no fuzzy matching and no provider/algorithm source edits are permitted.
    text = original.decode("utf-8")
    start = text.find("    $profilePath = $args[6] . '.profile.jsonl';\n")
    end = text.find("    $structure = $provider->buildVerified", start)
    need(start >= 0 and end > start, "PROFILE_BLOCK_ANCHOR")
    profile_block = text[start:end]
    for marker in (
        "STAGE56_DP_PROFILE_PATH",
        "STAGE56_UNRANK_PROFILE_PATH",
        "STAGE56_PROFILE_WRITE",
    ):
        need(marker in profile_block, "PROFILE_BLOCK_MARKER:" + marker)
    text = text[:start] + "    // Diagnostic-only: all QA profiling is disabled.\n" + text[end:]

    old_build = (
        "    $structure = $provider->buildVerified(S56_JDN, $candidate,\n"
        "        $trustedAnchor, $years[$idx], $trustedYear, $gateDay, $profile);"
    )
    new_build = (
        "    $structure = $provider->buildVerified(S56_JDN, $candidate,\n"
        "        $trustedAnchor, $years[$idx], $trustedYear, $gateDay, null);"
    )
    need(text.count(old_build) == 1, "BUILD_PROFILE_ANCHOR")
    text = text.replace(old_build, new_build, 1)

    measure_start = text.find("    $measureRoundtrip=static function(")
    measure_end = text.find("    $tCount=hrtime(true);", measure_start)
    need(measure_start >= 0 and measure_end > measure_start, "ROUNDTRIP_PROFILE_ANCHOR")
    measure_block = text[measure_start:measure_end]
    for marker in ("$profile('start'", "$profile('end'", "memory_get_peak_usage(true)"):
        need(marker in measure_block, "ROUNDTRIP_PROFILE_MARKER:" + marker)
    replacement = (
        "    $measureRoundtrip=static function(string $stage,callable $operation):mixed {\n"
        "        return $operation();\n"
        "    };\n"
    )
    text = text[:measure_start] + replacement + text[measure_end:]
    need("$profile" not in text, "PROFILE_CALLBACK_REMAINS")
    need("STAGE56_DP_PROFILE_PATH" not in text and "STAGE56_UNRANK_PROFILE_PATH" not in text, "PROFILE_ENV_REMAINS")
    patched = text.encode("utf-8")
    need(patched != original, "PATCH_NO_CHANGE")
    return patched


def parse_resource_peak_kib(path: Path) -> int | None:
    if not path.exists():
        return None
    for line in path.read_text(errors="replace").splitlines():
        if "Maximum resident set size (kbytes):" in line:
            try:
                return int(line.rsplit(":", 1)[1].strip())
            except ValueError:
                return None
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php-root", type=Path, required=True)
    parser.add_argument("--canonical-root", type=Path, required=True)
    parser.add_argument("--external-zip", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    prod = args.php_root.resolve(strict=True)
    canon = args.canonical_root.resolve(strict=True)
    qa = Path(__file__).resolve().parents[2]
    archive = args.external_zip.resolve(strict=True)
    out = args.output.resolve()
    need(len({prod, canon, qa}) == 3, "CHECKOUTS_NOT_SEPARATE")
    need(not out.exists(), "OUTPUT_ALREADY_EXISTS")
    for root in (prod, canon, qa):
        need(out != root and root not in out.parents, "OUTPUT_INSIDE_CHECKOUT")
    clean(prod, PROD)
    clean(canon, CANON)
    allowed_origins = {
        "https://github.com/sargon17-green/pastafarian-calendar",
        "git@github.com:sargon17-green/pastafarian-calendar",
    }
    prod_origin = git(prod, "remote", "get-url", "origin").decode().strip().rstrip("/").removesuffix(".git").lower()
    qa_origin = git(qa, "remote", "get-url", "origin").decode().strip().rstrip("/").removesuffix(".git").lower()
    need(prod_origin in allowed_origins, "PRODUCTION_ORIGIN")
    need(qa_origin in allowed_origins, "QA_ORIGIN")
    qa_head = os.environ.get("GITHUB_SHA") or git(qa, "rev-parse", "HEAD").decode().strip()
    clean(qa, qa_head)

    for relative, expected_blob in SOURCE_BLOBS.items():
        data = (prod / relative).read_bytes()
        need(git_blob_sha(data) == expected_blob, "SOURCE_BLOB:" + relative)
        need(git(prod, "show", f"{PROD}:{relative}") == data, "SOURCE_GIT_BYTES:" + relative)

    need(archive.stat().st_size <= PER_FILE_BYTES, "EXTERNAL_ARCHIVE_SIZE")
    need(file_sha(archive) == EXTERNAL_SHA256, "EXTERNAL_ARCHIVE_SHA256")
    with zipfile.ZipFile(archive) as witness_zip:
        need(witness_zip.testzip() is None, "EXTERNAL_ARCHIVE_CRC")
        need(sum(item.file_size for item in witness_zip.infolist()) <= PER_FILE_BYTES, "EXTERNAL_ARCHIVE_UNPACKED_SIZE")
        names = set(witness_zip.namelist())
        for name, expected in WITNESSES.items():
            entry = "stage56-external-evidence/" + name
            need(entry in names, "EXTERNAL_WITNESS_MISSING:" + name)
            data = witness_zip.read(entry)
            need(sha256_bytes(data) == expected, "EXTERNAL_WITNESS_SHA:" + name)

    php = shutil.which("php")
    need(php is not None, "PHP_MISSING")
    for tool in ("/usr/bin/time", "timeout", "prlimit"):
        need(shutil.which(tool) is not None, "REQUIRED_TOOL_MISSING:" + tool)
    php_version = subprocess.run([php, "-v"], capture_output=True, check=True, timeout=30)
    php_version_id = int(subprocess.run([php, "-r", "echo PHP_VERSION_ID;"], capture_output=True, text=True, check=True, timeout=30).stdout.strip())
    need(80300 <= php_version_id < 80400, "PHP_83_REQUIRED")

    out.mkdir(parents=True)
    for name, expected in WITNESSES.items():
        entry = "stage56-external-evidence/" + name
        with zipfile.ZipFile(archive) as witness_zip:
            (out / name).write_bytes(witness_zip.read(entry))
    temp_root = Path(tempfile.mkdtemp(prefix="stage56-5001-no-profile-"))
    worktree = temp_root / "prod-no-profile"
    worktree_created = False
    php_exit: int | None = None
    diagnostic_result = "NOT_RUN"
    try:
        git(prod, "worktree", "add", "--detach", str(worktree), PROD)
        worktree_created = True
        clean(worktree, PROD)
        harness_path = worktree / HARNESS
        original = harness_path.read_bytes()
        need(git_blob_sha(original) == SOURCE_BLOBS[HARNESS], "WORKTREE_HARNESS_BLOB")
        patched = no_profile_harness(original)
        harness_path.write_bytes(patched)
        changed = git(worktree, "diff", "--name-only").decode().splitlines()
        need(changed == [HARNESS], "PATCH_SCOPE:" + repr(changed))
        diff = git(worktree, "diff", "--binary", "--", HARNESS)
        (out / "harness-no-profile.diff").write_bytes(diff)
        need(git_blob_sha(original) == SOURCE_BLOBS[HARNESS], "ORIGINAL_HARNESS_CHANGED")
        lint_lines = []
        for relative in SOURCE_BLOBS:
            target = worktree / relative
            lint = subprocess.run([php, "-l", str(target)], capture_output=True, text=True, check=True, timeout=30)
            lint_lines.append(lint.stdout.strip())
            if lint.stderr:
                lint_lines.append(lint.stderr.strip())
        (out / "lint.txt").write_text("\n".join(lint_lines) + "\n")
        need(git_blob_sha(patched) != git_blob_sha(original), "PATCH_BLOB_UNCHANGED")

        tmp = out / "tmp"
        tmp.mkdir()
        env = dict(os.environ)
        env.pop("STAGE56_DP_PROFILE_PATH", None)
        env.pop("STAGE56_UNRANK_PROFILE_PATH", None)
        env.update({
            "GITHUB_SHA": PROD,
            "TMPDIR": str(tmp),
            "PYTHONDONTWRITEBYTECODE": "1",
            "COMPOSER_PROCESS_TIMEOUT": "0",
            "COMPOSER_NO_INTERACTION": "1",
            "COMPOSER_NO_AUDIT": "1",
        })
        command = [
            "/usr/bin/time", "-v", "-o", str(out / "resource.txt"),
            "timeout", "-k", "2s", f"{WALL_SECONDS}s", "prlimit",
            f"--as={ADDRESS_SPACE_BYTES}", f"--cpu={CPU_SECONDS}",
            f"--fsize={PER_FILE_BYTES}", "--", php, "-d", "memory_limit=512M",
            str(harness_path), str(canon), str(out / "reference.json"),
            str(out / "external-gates.json"), str(out / "scroll-gates-report.json"),
            str(YEAR), str(out / "structure.json"),
        ]
        (out / "command.json").write_text(json.dumps(command, indent=2) + "\n")
        with (out / "stdout.txt").open("wb") as stdout, (out / "stderr.txt").open("wb") as stderr:
            try:
                result = subprocess.run(
                    command, cwd=worktree, env=env, stdout=stdout, stderr=stderr,
                    timeout=WALL_SECONDS + 15, check=False,
                )
                php_exit = result.returncode
            except subprocess.TimeoutExpired:
                php_exit = 124
        stderr_bytes = (out / "stderr.txt").read_bytes()
        profile_files_created = any((out / name).exists() for name in ("structure.json.profile.jsonl", "structure.json.dp.jsonl", "structure.json.unrank.jsonl"))
        need(not profile_files_created, "PROFILE_FILES_STILL_CREATED")
        need(git(worktree, "diff", "--name-only").decode().splitlines() == [HARNESS], "WORKTREE_DIFF_SCOPE_AFTER_RUN")
        for relative, expected_blob in SOURCE_BLOBS.items():
            if relative != HARNESS:
                need(git_blob_sha((worktree / relative).read_bytes()) == expected_blob, "SOURCE_MUTATED:" + relative)
        need((worktree / HARNESS).read_bytes() == patched, "HARNESS_PATCH_MUTATED")
        mmap_warning = b"mmap() failed: [12] Cannot allocate memory" in stderr_bytes
        structure_hash = file_sha(out / "structure.json") if (out / "structure.json").is_file() else None
        structure = json.loads((out / "structure.json").read_text()) if structure_hash else {}
        structure_ok = (
            structure.get("status") == "PHP_REAL_YEAR_QA_PASS_NOT_STAGE56_ACCEPTANCE"
            and structure.get("project_id") == PROJECT
            and structure.get("year") == YEAR
            and structure.get("branch_sha") == PROD
            and structure.get("source_commit") == CANON
            and structure.get("month_differential") == "PASS"
            and structure.get("rank_roundtrip") == "PASS"
            and structure.get("cutlet_external_semantics") == "PASS_SOURCE_FREE_ORACLE"
        )
        stable_structure = structure.get("structure") if structure else None
        stable_bytes = json.dumps(stable_structure, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") if stable_structure is not None else None
        stable_structure_hash = sha256_bytes(stable_bytes) if stable_bytes is not None else None
        same_structure = stable_structure_hash == EXPECTED_STRUCTURE_SHA256
        if php_exit == 0 and not stderr_bytes and structure_ok and same_structure:
            diagnostic_result = "NO_PROFILE_CLEARED_STDERR_AND_PRESERVED_STRUCTURE"
        elif mmap_warning:
            diagnostic_result = "MMAP_ENOMEM_PERSISTS_WITHOUT_QA_PROFILING"
        elif stderr_bytes:
            diagnostic_result = "OTHER_STDERR_WITHOUT_QA_PROFILING"
        elif not same_structure:
            diagnostic_result = "STRUCTURE_DIGEST_DRIFT_INCONCLUSIVE"
        else:
            diagnostic_result = "PHP_OR_HARNESS_FAILURE_WITHOUT_QA_PROFILING"

        record = {
            "project_id": PROJECT,
            "diagnostic_only": True,
            "stage56_accepted": False,
            "provider_accepted": False,
            "diagnostic_result": diagnostic_result,
            "year": YEAR,
            "production_base": PROD,
            "canonical_head": CANON,
            "qa_head": qa_head,
            "baseline_workflow_run_id": 46506000962,
            "baseline_job_id": 142156287862,
            "baseline_artifact_id": 15421530754,
            "baseline_artifact_sha256": "66969551970d34246bbfeb4629ebde024e77b51b3ade459ae73d8d4506d86868",
            "instrumented_baseline_php_peak_bytes": 380108800,
            "instrumented_baseline_max_rss_kib": 394780,
            "instrumented_baseline_mmap_warning_count": 2,
            "source_blob_pins": SOURCE_BLOBS,
            "harness_original_blob": git_blob_sha(original),
            "harness_patched_blob": git_blob_sha(patched),
            "harness_original_sha256": sha256_bytes(original),
            "harness_patched_sha256": sha256_bytes(patched),
            "harness_patch_scope": [HARNESS],
            "qa_profiling_disabled": True,
            "provider_and_algorithm_sources_unchanged": True,
            "php_version": php_version.stdout.decode(errors="replace").splitlines()[0],
            "php_version_id": php_version_id,
            "php_memory_limit": "512M",
            "address_space_bytes": ADDRESS_SPACE_BYTES,
            "cpu_seconds": CPU_SECONDS,
            "wall_seconds": WALL_SECONDS,
            "per_file_bytes": PER_FILE_BYTES,
            "external_zip_sha256": EXTERNAL_SHA256,
            "witness_sha256": WITNESSES,
            "expected_stable_structure_sha256": EXPECTED_STRUCTURE_SHA256,
            "actual_stable_structure_sha256": stable_structure_hash,
            "stable_structure_matches": same_structure,
            "instrumented_baseline_raw_structure_file_sha256": INSTRUMENTED_BASELINE_FILE_SHA256,
            "actual_raw_structure_file_sha256": structure_hash,
            "structure_checks_pass": structure_ok,
            "php_exit": php_exit,
            "stderr_bytes": len(stderr_bytes),
            "mmap_enomem_warning": mmap_warning,
            "resource_max_rss_kib": parse_resource_peak_kib(out / "resource.txt"),
            "peak_php_allocated_bytes": structure.get("peak_bytes"),
            "provider_seconds": structure.get("provider_seconds"),
            "count_seconds": structure.get("count_seconds"),
            "rank_seconds": structure.get("rank_seconds"),
            "unrank_seconds": structure.get("unrank_seconds"),
            "total_seconds": structure.get("total_seconds"),
            "rank_digits": structure.get("rank_digits"),
            "count_digits": structure.get("count_digits"),
            "profile_files_created": profile_files_created,
        }
        (out / "provenance.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        (out / "exit.txt").write_text(f"{php_exit}\n")
        (out / "diagnostic-result.txt").write_text(diagnostic_result + "\n")
    finally:
        if worktree_created:
            git(prod, "worktree", "remove", "--force", str(worktree))
        clean(prod, PROD)
        clean(canon, CANON)
        clean(qa, qa_head)
        shutil.rmtree(temp_root, ignore_errors=True)

    # A completed diagnostic is not a PASS gate. Preserve the captured result
    # and return zero so a workflow can upload the evidence even when ENOMEM persists.
    with (out / "SHA256SUMS").open("w", encoding="utf-8") as manifest:
        for path in sorted(out.rglob("*")):
            if path.is_file() and path.name != "SHA256SUMS":
                manifest.write(f"{file_sha(path)}  {path.relative_to(out).as_posix()}\n")
    print(json.dumps({
        "project_id": PROJECT,
        "diagnostic_result": diagnostic_result,
        "year": YEAR,
        "php_exit": php_exit,
        "mmap_enomem_warning": b"mmap() failed: [12] Cannot allocate memory" in (out / "stderr.txt").read_bytes(),
        "stable_structure_sha256": (lambda p: sha256_bytes(json.dumps(json.loads(p.read_text()).get("structure"), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")))(out / "structure.json") if (out / "structure.json").is_file() else None,
        "stage56_accepted": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        print("STAGE56_5001_MEMORY_DIAGNOSTIC_PREFLIGHT_ERROR:", error, file=sys.stderr)
        raise SystemExit(99)
