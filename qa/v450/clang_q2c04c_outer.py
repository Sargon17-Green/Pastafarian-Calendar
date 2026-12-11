"""Guard-only Clang outer adapter. No backend is imported or created in this module."""
from __future__ import annotations
from clang_q2c04c_gate import authorize_gate

def create_worker_after_gate(gate_raw: bytes, expected_gate_sha256: str,
                             expected_compiler_path: str, expected_compiler_sha256: str,
                             expected_owner_approval_id: str, worker_factory, *args, **kwargs):
    authorization = authorize_gate(gate_raw, expected_gate_sha256,
                                   expected_compiler_path, expected_compiler_sha256,
                                   expected_owner_approval_id)
    # The outer gate is checked before the worker factory can create a process.
    return worker_factory(authorization, *args, **kwargs)
