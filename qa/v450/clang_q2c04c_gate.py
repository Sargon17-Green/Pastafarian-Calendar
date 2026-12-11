"""Candidate-specific, fail-closed execution gate for the V450 Clang adapter."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import PureWindowsPath

class GateError(ValueError):
    pass

class GateClosed(GateError):
    pass

def _canonical_path(value: str) -> str:
    if not isinstance(value, str) or not value or "/" in value:
        raise GateError("noncanonical Windows path")
    path = PureWindowsPath(value)
    if not path.is_absolute() or not path.drive or ".." in path.parts:
        raise GateError("path must be absolute and traversal-free")
    if str(path).casefold() != value.casefold():
        raise GateError("path is not in canonical form")
    return str(path).casefold()

def _load_and_pin(raw: bytes, expected_gate_sha256: str) -> dict:
    if not isinstance(raw, bytes):
        raise GateError("gate must be supplied as raw bytes")
    if not re.fullmatch(r"[0-9a-f]{64}", str(expected_gate_sha256)):
        raise GateError("invalid expected gate SHA-256")
    if hashlib.sha256(raw).hexdigest() != expected_gate_sha256:
        raise GateError("candidate execution gate SHA-256 mismatch")
    try:
        gate = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise GateError("candidate execution gate is not valid UTF-8 JSON") from exc
    if not isinstance(gate, dict) or gate.get("schema_version") != 1:
        raise GateError("unsupported candidate gate schema")
    return gate

def _check_candidate(gate: dict, expected_compiler_path: str, expected_compiler_sha256: str) -> None:
    candidate = gate.get("candidate")
    if not isinstance(candidate, dict):
        raise GateError("candidate identity missing")
    if _canonical_path(candidate.get("compiler")) != _canonical_path(expected_compiler_path):
        raise GateError("candidate compiler path mismatch")
    if candidate.get("compiler_sha256") != expected_compiler_sha256:
        raise GateError("candidate compiler SHA-256 mismatch")
    if candidate.get("release") != "LLVM 20.1.8":
        raise GateError("candidate compiler release mismatch")
    if candidate.get("target") != "x86_64-pc-windows-msvc":
        raise GateError("candidate target mismatch")

def verify_closed_gate(raw: bytes, expected_gate_sha256: str,
                       expected_compiler_path: str, expected_compiler_sha256: str) -> dict:
    """Accept only the exact, deliberately closed candidate gate."""
    gate = _load_and_pin(raw, expected_gate_sha256)
    _check_candidate(gate, expected_compiler_path, expected_compiler_sha256)
    if gate.get("execution_gate_open") is not False:
        raise GateError("candidate gate is not explicitly closed")
    if gate.get("compiler_invocation_allowed") is not False:
        raise GateError("compiler invocation must remain disabled")
    if gate.get("link_allowed") is not False or gate.get("native_allowed") is not False:
        raise GateError("Link/Native must remain disabled")
    if gate.get("runtime_module_admission") != "NOT_AUTHORIZED":
        raise GateError("runtime module admission must remain unauthorized")
    if gate.get("runtime_module_pins") != []:
        raise GateError("closed gate must not carry runtime module pins")
    if gate.get("owner_approval_id") is not None or gate.get("approval_consumed") is not False:
        raise GateError("closed gate owner-approval state is inconsistent")
    return gate

def _validate_runtime_pins(pins: object) -> dict[str, dict]:
    if not isinstance(pins, list) or not pins:
        raise GateError("approved gate requires a non-empty explicit runtime_module_pins list")
    result = {}
    for pin in pins:
        if not isinstance(pin, dict):
            raise GateError("runtime module pin must be an object")
        path = _canonical_path(pin.get("path"))
        size = pin.get("size")
        digest = pin.get("sha256")
        if type(size) is not int or size <= 0:
            raise GateError("runtime module pin size must be a positive integer")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise GateError("runtime module pin SHA-256 is invalid")
        if path in result:
            raise GateError("duplicate runtime module path")
        result[path] = {"path": path, "size": size, "sha256": digest}
    return result

def authorize_gate(raw: bytes, expected_gate_sha256: str,
                   expected_compiler_path: str, expected_compiler_sha256: str,
                   expected_owner_approval_id: str) -> dict:
    """Validate a future, separately approved gate. Validation itself launches nothing."""
    gate = _load_and_pin(raw, expected_gate_sha256)
    _check_candidate(gate, expected_compiler_path, expected_compiler_sha256)
    if gate.get("execution_gate_open") is not True:
        raise GateClosed("candidate execution gate is closed")
    if gate.get("compiler_invocation_allowed") is not True:
        raise GateError("compiler invocation is not authorized")
    if gate.get("link_allowed") is not False or gate.get("native_allowed") is not False:
        raise GateError("candidate scope exceeds compile-only authority")
    if gate.get("runtime_module_admission") != "APPROVED":
        raise GateError("runtime module admission is not approved")
    if gate.get("owner_compile_approval_required") is not True:
        raise GateError("explicit owner approval requirement is missing")
    actual_approval = gate.get("owner_approval_id")
    if not isinstance(actual_approval, str) or not actual_approval.strip():
        raise GateError("owner approval ID is missing")
    if actual_approval != expected_owner_approval_id:
        raise GateError("owner approval ID mismatch")
    if gate.get("approval_consumed") is not False:
        raise GateError("single-use owner approval has already been consumed")
    pins = _validate_runtime_pins(gate.get("runtime_module_pins"))
    return {"gate": gate, "runtime_module_pins": pins,
            "owner_approval_id": actual_approval,
            "gate_sha256": expected_gate_sha256}
