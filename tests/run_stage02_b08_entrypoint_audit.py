#!/usr/bin/env python3
"""Revalidate the current WAT production dependency and entrypoint inventory."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess


ROOT = pathlib.Path(__file__).resolve().parents[1]
PROJECT = "PC-BRANCH-WAT-SPANISH"
BRANCH = "WAT+Español"
AUDIT_DOC = "artifacts/stage02-b08-entrypoint-audit-20261204.md"
AUDIT_DOC_BLOB = "c4a3fc4fabd1f6b7e3623ef59267e15c4ee3109e"
SOURCE_PINS = {
    "src/monster_bootstrap.wat": "a803abe599de3b8df4f9ad0afd1136c2442cb2aa",
    "src/source_language_catalog.wat": "736d4359e56273c985728096e35d21ee289ab9c8",
    "src/wide_integer.wat": "511e005f4cb47829aeb0d225d590774c64789027",
    "oracle/normative_calendar_wide.wat": "70267bb5730678f81d6138a2224d6b8d9a193eb8",
    "tests/prepare_stage02_option_b_callsite.py": "807ed2ab0e529e5457fe7dad3e88da1e366fb129",
    "tests/run_stage02_b03_callsite_qa.py": "2a0df9cf48a6ab0e7203af141798c298f4fc5648",
    "candidates/option-b/b06_slots_only_layout_v1.json": "d8fe1717ab51cf15fb254668c70b264d5318f1e7",
    "candidates/option-b/b07_failure_matrix_v1.json": "b639322f74a94898d445ad95e207d5d299c6fe1a",
}
EXPECTED_SRC_PATHS = [
    "src/monster_bootstrap.wat",
    "src/source_language_catalog.wat",
    "src/wide_integer.wat",
]
EXPECTED_EXPORTS = {
    "src/monster_bootstrap.wat": [
        "memory", "monster_context_new", "monster_dispatch_bootstrap",
        "monster_context_phase", "monster_context_status", "monster_context_commit_token",
        "metric_invocations", "metric_validations",
        "test_contexts_are_invocation_owned", "test_bootstrap_dispatch",
    ],
    "src/source_language_catalog.wat": [
        "memory", "catalog_cutlet_ptr", "catalog_month_ptr", "catalog_strlen",
        "test_catalog_reconciled_toponyms", "test_catalog_complete",
    ],
    "src/wide_integer.wat": [
        "memory", "arena_mark", "arena_restore", "wide_new", "wide_from_i64",
        "wide_set_header", "wide_set_limb", "wide_sign", "wide_length", "wide_limb",
        "wide_copy", "wide_cmp", "wide_add", "wide_neg", "wide_sub", "wide_add_small",
        "wide_abs_diff", "wide_mag_mod_small", "test_wide_beyond_i64", "test_signed_cross_zero",
    ],
}
EXPORT_RE = re.compile(r'\(export\s+"([^"]+)"')
IMPORT_RE = re.compile(r'\(import\s+"([^"]+)"')


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def read_source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def inspect_module(relative: str) -> dict:
    content = read_source(relative)
    exports = EXPORT_RE.findall(content)
    imports = IMPORT_RE.findall(content)
    require(exports == EXPECTED_EXPORTS[relative], "export inventory drift for " + relative)
    require(imports == [], "unexpected imports in " + relative)
    require("calendar_date" not in exports and "wide_calendar_date" not in exports,
            "production calendar entrypoint unexpectedly appeared in " + relative)
    return {
        "path": relative,
        "git_blob": SOURCE_PINS[relative],
        "sha256": sha256(content.encode("utf-8")),
        "bytes": len(content.encode("utf-8")),
        "exports": exports,
        "export_count": len(exports),
        "imports": imports,
        "import_count": len(imports),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir")
    args = parser.parse_args()
    os.chdir(ROOT)

    out = pathlib.Path(args.evidence_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    head_sha = git("rev-parse", "HEAD")
    branch_name = git("branch", "--show-current")
    require(branch_name == BRANCH, "wrong checked-out branch: " + branch_name)
    if os.environ.get("GITHUB_REF_NAME"):
        require(os.environ["GITHUB_REF_NAME"] == BRANCH, "workflow branch mismatch")
    if os.environ.get("GITHUB_SHA"):
        require(os.environ["GITHUB_SHA"] == head_sha, "checkout HEAD differs from GITHUB_SHA")

    pins = {AUDIT_DOC: AUDIT_DOC_BLOB, **SOURCE_PINS}
    for path, expected_blob in pins.items():
        actual_blob = git("rev-parse", "HEAD:" + path)
        require(actual_blob == expected_blob, "pinned blob mismatch for {}: {}".format(path, actual_blob))

    src_paths = sorted(git("ls-tree", "-r", "--name-only", "HEAD", "src/").splitlines())
    require(src_paths == EXPECTED_SRC_PATHS, "tracked src WAT inventory changed: " + repr(src_paths))

    modules = [inspect_module(path) for path in EXPECTED_SRC_PATHS]
    oracle = read_source("oracle/normative_calendar_wide.wat")
    oracle_exports = EXPORT_RE.findall(oracle)
    oracle_imports = IMPORT_RE.findall(oracle)
    required_oracle_exports = [
        "wide_calendar_date",
        "wide_calendar_result_year",
        "wide_calendar_result_cutlet",
        "wide_calendar_result_day_in_cutlet",
        "wide_calendar_result_month",
        "wide_calendar_result_day_in_month",
    ]
    require(all(name in oracle_exports for name in required_oracle_exports),
            "normative oracle is missing a required calendar export")
    require("calendar_date" not in oracle_exports, "oracle calendar_date alias unexpectedly appeared")
    require(oracle_imports == [], "normative oracle unexpectedly imports a module")

    bootstrap = read_source("src/monster_bootstrap.wat")
    require("monster_dispatch_bootstrap" in bootstrap, "neutral bootstrap dispatcher missing")
    require("No calcula todavía una fecha de producción" in bootstrap,
            "neutral dispatcher contract comment missing")
    require("no existe estado semántico calculado todavía" in bootstrap,
            "neutral dispatch completion comment missing")
    require("wide_calendar_date" not in bootstrap and "calendar_date" not in bootstrap,
            "bootstrap unexpectedly calls a calendar date engine")

    adapter = read_source("tests/prepare_stage02_option_b_callsite.py")
    require("run_stage02_b03_callsite_qa" in adapter, "QA callsite adapter dependency changed")
    require("src/" not in adapter, "QA adapter unexpectedly points to production source path")

    require((ROOT / "candidates/option-b/b06_slots_only_layout_v1.json").is_file(),
            "B06 candidate missing from candidates/option-b")
    require((ROOT / "candidates/option-b/b07_failure_matrix_v1.json").is_file(),
            "B07 candidate missing from candidates/option-b")
    require(not (ROOT / "src/production").exists(), "unexpected src/production tree")

    inventory = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "src_paths": src_paths,
        "src_modules": modules,
        "oracle": {
            "path": "oracle/normative_calendar_wide.wat",
            "git_blob": SOURCE_PINS["oracle/normative_calendar_wide.wat"],
            "sha256": sha256(oracle.encode("utf-8")),
            "bytes": len(oracle.encode("utf-8")),
            "export_count": len(oracle_exports),
            "exports": oracle_exports,
            "import_count": len(oracle_imports),
            "imports": oracle_imports,
            "calendar_engine_is_oracle_only": True,
        },
        "qa_adapter": {
            "path": "tests/prepare_stage02_option_b_callsite.py",
            "git_blob": SOURCE_PINS["tests/prepare_stage02_option_b_callsite.py"],
            "production_entrypoint": False,
        },
        "conclusion": {
            "bootstrap_is_neutral": True,
            "production_calendar_date_entrypoint_present": False,
            "oracle_calendar_engine_present": True,
            "production_integration_attempted": False,
            "approved_architecture": "ALTERNATIVE_B_NEUTRAL_BOOTSTRAP_SEPARATE_PRODUCTION_INTEGRATION",
            "b08_inventory_gate": "PASS",
            "stage02_accepted": False,
            "stage03_opened": False,
        },
    }
    (out / "inventory.json").write_text(
        json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    receipt = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "audit_doc_git_blob": AUDIT_DOC_BLOB,
        "source_pins": pins,
        "inventory_sha256": sha256((out / "inventory.json").read_bytes()),
        "conclusion": inventory["conclusion"],
        "source_mutations": False,
        "native_executed": False,
        "stage02_accepted": False,
        "stage03_opened": False,
        "main_merge_release": False,
    }
    (out / "candidate-receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    summary = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "head_sha": head_sha,
        "gate": "B08_INVENTORY_PASS_PRODUCTION_ENTRYPOINT_ABSENT_BY_DESIGN",
        "src_modules": len(modules),
        "src_exports": sum(module["export_count"] for module in modules),
        "src_imports": sum(module["import_count"] for module in modules),
        "oracle_calendar_export": "wide_calendar_date",
        "production_calendar_entrypoint": False,
        "production_integration_attempted": False,
        "stage02_accepted": False,
    }
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    source_paths = [AUDIT_DOC, *SOURCE_PINS.keys()]
    sums = []
    for relative in source_paths:
        sums.append("{}  source/{}".format(sha256((ROOT / relative).read_bytes()), relative))
    for path in sorted(out.iterdir()):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sums.append("{}  evidence/{}".format(sha256(path.read_bytes()), path.name))
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
