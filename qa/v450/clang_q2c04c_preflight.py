"""Clang candidate preflight receipt validation. This module grants no launch authority."""
from __future__ import annotations

class PreflightError(ValueError):
    pass

def validate_acl_adjudication(adjudication: dict) -> dict:
    if adjudication.get("status") != "Q2C04B_ACCEPTED_READ_ONLY_ACL_COVERAGE_PASS_NOT_EXECUTION_AUTHORITY":
        raise PreflightError("Q2C04b ACL adjudication is not accepted")
    audit = adjudication.get("audit")
    if not isinstance(audit, dict):
        raise PreflightError("Q2C04b audit record missing")
    expected = {
        "status": "ACL_AUDIT_PASS_WITH_EXACT_ROOT_AND_WORKSPACE_EXCEPTIONS",
        "expected_paths": 4470,
        "journal_rows": 4470,
        "paths_checked": 4470,
        "exact_journal_set_equality": True,
        "untrusted_writable_aces": 0,
        "untrusted_owners": 0,
        "expected_paths_sha256": "ae28c30941780e4c1420cb9287e9e59905ab034c348cfb3d101cd7235b08814f",
        "journal_sha256": "e03ec3370e3914d3a7ba33547761d6c3ee8f3554210ad36d69231fcbc5a1dcc6",
        "receipt_sha256": "19816411b22f1b71a358a2b4404f980ffb7eeed84f1e8d446899bbea8c0d129c",
        "coverage_sha256": "849ef2f83fd45fa346d7c1af0190ec9743e35ecc6c0d35da02b71fbe80f87ff8",
        "manifest_sha256": "214b0a6710c052e8e712b855c771e3c46d2f1dddcd0a1966f2caef3408bc926b",
    }
    for key, value in expected.items():
        if audit.get(key) != value:
            raise PreflightError("Q2C04b ACL evidence mismatch: " + key)
    return {"status": "CLANG_PREFLIGHT_PASS_NOT_LAUNCH_AUTHORITY",
            "paths_checked": audit["paths_checked"],
            "exact_journal_set_equality": True,
            "untrusted_writable_aces": 0,
            "untrusted_owners": 0,
            "compiler_authority": False,
            "worker_launch_authority": False,
            "link_allowed": False,
            "native_allowed": False}

def validate_candidate_manifest(raw: bytes, expected_sha256: str,
                                 expected_gate_sha256: str,
                                 fixed_path_closure: int = 4431) -> dict:
    import hashlib, json
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise PreflightError("candidate manifest SHA-256 mismatch")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise PreflightError("candidate manifest is not valid UTF-8 JSON") from exc
    if not isinstance(manifest, dict):
        raise PreflightError("candidate manifest root must be an object")
    if manifest.get("fixed_path_closure") != fixed_path_closure:
        raise PreflightError("candidate manifest fixed path closure mismatch")
    if manifest.get("candidate_gate_sha256") != expected_gate_sha256:
        raise PreflightError("candidate execution gate binding mismatch")
    if manifest.get("execution_gate_open") is not False:
        raise PreflightError("candidate manifest must remain closed")
    return {"status": "CLANG_MANIFEST_PREFLIGHT_PASS_NOT_LAUNCH_AUTHORITY",
            "manifest_sha256": expected_sha256,
            "fixed_path_closure": fixed_path_closure,
            "candidate_gate_sha256": expected_gate_sha256,
            "compiler_authority": False}
