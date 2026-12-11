"""Guard-only Clang worker adapter. No backend is imported or created in this module."""
from __future__ import annotations
from clang_q2c04c_gate import authorize_gate

def create_compiler_after_gate(gate_raw: bytes, expected_gate_sha256: str,
                               expected_compiler_path: str, expected_compiler_sha256: str,
                               expected_owner_approval_id: str, backend_factory, *args, **kwargs):
    authorization = authorize_gate(gate_raw, expected_gate_sha256,
                                   expected_compiler_path, expected_compiler_sha256,
                                   expected_owner_approval_id)
    # This factory is intentionally unreachable while the checked-in gate is closed.
    backend = backend_factory(authorization, *args, **kwargs)
    return backend.create_suspended()
