from __future__ import annotations
import hashlib
import json
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from clang_q2c04c_gate import GateClosed, GateError, authorize_gate, verify_closed_gate
from clang_q2c04c_module_gate import ClangModuleGate, ModuleGateError
from clang_q2c04c_outer import create_worker_after_gate
from clang_q2c04c_policy import build_argv, build_environment
from clang_q2c04c_preflight import PreflightError, validate_acl_adjudication, validate_candidate_manifest
from clang_q2c04c_worker import create_compiler_after_gate

REPO = HERE.parent.parent
GATE_PATH = HERE / "clang_q2c04c_execution_gate.json"
Q1_PATH = HERE / "clang_q2c01_command_contract.json"
Q4B_PATH = HERE / "clang_q2c04b_48879284350_adjudication.json"

class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gate_raw = GATE_PATH.read_bytes()
        cls.gate = json.loads(cls.gate_raw.decode("utf-8"))
        cls.gate_sha = hashlib.sha256(cls.gate_raw).hexdigest()
        cls.compiler_path = cls.gate["candidate"]["compiler"]
        cls.compiler_sha = cls.gate["candidate"]["compiler_sha256"]

    def test_current_gate_is_exactly_closed(self):
        checked = verify_closed_gate(self.gate_raw, self.gate_sha,
                                      self.compiler_path, self.compiler_sha)
        self.assertIs(checked["execution_gate_open"], False)
        self.assertEqual(checked["runtime_module_pins"], [])

    def test_closed_gate_blocks_outer_before_worker_factory(self):
        calls = []
        def factory(*args, **kwargs):
            calls.append("called")
            return object()
        with self.assertRaises(GateClosed):
            create_worker_after_gate(self.gate_raw, self.gate_sha,
                                     self.compiler_path, self.compiler_sha,
                                     "OWNER-APPROVAL-FIXTURE", factory)
        self.assertEqual(calls, [])

    def test_closed_gate_blocks_worker_before_backend_factory(self):
        calls = []
        def factory(*args, **kwargs):
            calls.append("called")
            return object()
        with self.assertRaises(GateClosed):
            create_compiler_after_gate(self.gate_raw, self.gate_sha,
                                       self.compiler_path, self.compiler_sha,
                                       "OWNER-APPROVAL-FIXTURE", factory)
        self.assertEqual(calls, [])

    def test_gate_sha256_is_bound(self):
        with self.assertRaises(GateError):
            verify_closed_gate(self.gate_raw, "0" * 64,
                               self.compiler_path, self.compiler_sha)

    def test_future_authorized_gate_requires_explicit_approval_and_pins(self):
        gate = json.loads(self.gate_raw.decode("utf-8"))
        gate.update({
            "status": "CLANG_CANDIDATE_EXECUTION_AUTHORIZED_SINGLE_ATTEMPT",
            "execution_gate_open": True,
            "compiler_invocation_allowed": True,
            "runtime_module_admission": "APPROVED",
            "runtime_module_pins": [{
                "path": r"C:\Windows\System32\kernel32.dll",
                "size": 123456,
                "sha256": "a" * 64
            }],
            "owner_approval_id": "OWNER-APPROVAL-FIXTURE-01",
            "approval_consumed": False
        })
        raw = (json.dumps(gate, sort_keys=True, separators=(",", ":")) + "\n").encode()
        result = authorize_gate(raw, hashlib.sha256(raw).hexdigest(),
                                self.compiler_path, self.compiler_sha,
                                "OWNER-APPROVAL-FIXTURE-01")
        self.assertEqual(result["owner_approval_id"], "OWNER-APPROVAL-FIXTURE-01")
        self.assertEqual(len(result["runtime_module_pins"]), 1)

    def test_future_gate_without_owner_approval_is_rejected(self):
        gate = json.loads(self.gate_raw.decode("utf-8"))
        gate.update({"execution_gate_open": True, "compiler_invocation_allowed": True,
                     "runtime_module_admission": "APPROVED",
                     "runtime_module_pins": [{"path": r"C:\Windows\System32\kernel32.dll",
                                              "size": 1, "sha256": "a" * 64}]})
        raw = (json.dumps(gate, sort_keys=True) + "\n").encode()
        with self.assertRaises(GateError):
            authorize_gate(raw, hashlib.sha256(raw).hexdigest(),
                           self.compiler_path, self.compiler_sha, "")

    def test_future_gate_without_runtime_pins_is_rejected(self):
        gate = json.loads(self.gate_raw.decode("utf-8"))
        gate.update({"execution_gate_open": True, "compiler_invocation_allowed": True,
                     "runtime_module_admission": "APPROVED",
                     "owner_approval_id": "OWNER-APPROVAL-FIXTURE-01",
                     "runtime_module_pins": []})
        raw = (json.dumps(gate, sort_keys=True) + "\n").encode()
        with self.assertRaises(GateError):
            authorize_gate(raw, hashlib.sha256(raw).hexdigest(),
                           self.compiler_path, self.compiler_sha, "OWNER-APPROVAL-FIXTURE-01")

    def test_duplicate_runtime_pin_paths_are_rejected(self):
        gate = json.loads(self.gate_raw.decode("utf-8"))
        pin = {"path": r"C:\Windows\System32\kernel32.dll", "size": 1, "sha256": "a" * 64}
        gate.update({"execution_gate_open": True, "compiler_invocation_allowed": True,
                     "runtime_module_admission": "APPROVED",
                     "owner_approval_id": "OWNER-APPROVAL-FIXTURE-01",
                     "runtime_module_pins": [pin, dict(pin)]})
        raw = (json.dumps(gate, sort_keys=True) + "\n").encode()
        with self.assertRaises(GateError):
            authorize_gate(raw, hashlib.sha256(raw).hexdigest(),
                           self.compiler_path, self.compiler_sha, "OWNER-APPROVAL-FIXTURE-01")

class ModuleGateTests(unittest.TestCase):
    def setUp(self):
        self.compiler = r"C:\Program Files\LLVM\bin\clang-cl.exe"
        self.compiler_pin = {"size": 100, "sha256": "b" * 64}
        self.dll = r"C:\Windows\System32\kernel32.dll"
        self.dll_pin = {"path": self.dll, "size": 200, "sha256": "a" * 64}
        self.gate = ClangModuleGate(self.compiler, self.compiler_pin,
                                    [self.dll_pin], "APPROVED")

    @staticmethod
    def evidence(path, pid, base, size, digest, event):
        return {"event": event, "pid": pid, "base": base, "path": path,
                "size": size, "sha256": digest,
                "file_handle_evidence": True, "file_identity_stable": True}

    def test_explicit_pinned_module_stream_passes(self):
        self.gate.event(self.evidence(self.compiler, 77, 0x1000, 100, "b" * 64, "create"))
        self.gate.event(self.evidence(self.dll, 77, 0x2000, 200, "a" * 64, "load"))
        self.gate.event({"event": "unload", "pid": 77, "base": 0x2000})
        self.gate.event({"event": "unload", "pid": 77, "base": 0x1000})
        self.gate.event({"event": "exit", "pid": 77, "exit": 0})
        self.assertEqual(self.gate.finalize()["status"], "CLANG_RUNTIME_MODULE_TRACE_PASS")

    def test_static_census_or_unknown_module_is_not_admitted(self):
        self.gate.event(self.evidence(self.compiler, 77, 0x1000, 100, "b" * 64, "create"))
        unknown = self.evidence(r"C:\Windows\System32\unlisted.dll", 77, 0x2000, 200, "a" * 64, "load")
        with self.assertRaises(ModuleGateError):
            self.gate.event(unknown)

    def test_duplicate_image_base_is_rejected(self):
        self.gate.event(self.evidence(self.compiler, 77, 0x1000, 100, "b" * 64, "create"))
        with self.assertRaises(ModuleGateError):
            self.gate.event(self.evidence(self.dll, 77, 0x1000, 200, "a" * 64, "load"))

    def test_missing_stable_file_identity_is_rejected(self):
        event = self.evidence(self.compiler, 77, 0x1000, 100, "b" * 64, "create")
        event["file_identity_stable"] = False
        with self.assertRaises(ModuleGateError):
            self.gate.event(event)

    def test_unapproved_runtime_admission_is_rejected(self):
        with self.assertRaises(ModuleGateError):
            ClangModuleGate(self.compiler, self.compiler_pin, [self.dll_pin], "NOT_AUTHORIZED")

class PolicyAndPreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(Q1_PATH.read_text(encoding="utf-8"))
        cls.q4b = json.loads(Q4B_PATH.read_text(encoding="utf-8"))

    def test_frozen_command_is_single_source_compile_only(self):
        argv = build_argv(self.contract, r"D:\Private\Input", r"D:\Private\Output")
        self.assertIn("/c", argv)
        self.assertNotIn("/link", argv)
        self.assertEqual(sum(x.casefold().endswith(".c") for x in argv), 1)
        self.assertTrue(argv[-1].casefold().endswith("diagnostic_sdk_abi_v417.c"))
        self.assertIn("-fms-compatibility-version=19.44.35230", argv)

    def test_environment_is_exact_and_not_inherited(self):
        env = build_environment(self.contract, r"D:\Private\Temp")
        self.assertEqual(set(env), {"SystemRoot", "WINDIR", "TEMP", "TMP", "PATH", "VSLANG"})
        self.assertEqual(env["TEMP"], r"D:\Private\Temp")
        self.assertEqual(env["TMP"], r"D:\Private\Temp")

    def test_q2c04b_acl_adjudication_is_exactly_bound(self):
        result = validate_acl_adjudication(self.q4b)
        self.assertEqual(result["paths_checked"], 4470)
        self.assertIs(result["exact_journal_set_equality"], True)
        self.assertEqual(result["untrusted_writable_aces"], 0)

    def test_acl_adjudication_tampering_is_rejected(self):
        tampered = json.loads(json.dumps(self.q4b))
        tampered["audit"]["untrusted_writable_aces"] = 1
        with self.assertRaises(PreflightError):
            validate_acl_adjudication(tampered)

    def test_candidate_manifest_gate_binding_is_checked(self):
        import hashlib
        raw = json.dumps({"fixed_path_closure": 4431, "candidate_gate_sha256": "c" * 64,
                          "execution_gate_open": False}, sort_keys=True).encode()
        result = validate_candidate_manifest(raw, hashlib.sha256(raw).hexdigest(), "c" * 64)
        self.assertEqual(result["fixed_path_closure"], 4431)
        self.assertIs(result["compiler_authority"], False)

    def test_candidate_manifest_tamper_is_rejected(self):
        import hashlib
        raw = json.dumps({"fixed_path_closure": 4431, "candidate_gate_sha256": "c" * 64,
                          "execution_gate_open": False}, sort_keys=True).encode()
        with self.assertRaises(PreflightError):
            validate_candidate_manifest(raw, "0" * 64, "c" * 64)

class AdapterStructureTests(unittest.TestCase):
    def test_outer_gate_check_precedes_worker_factory(self):
        import ast
        source = (HERE / "clang_q2c04c_outer.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "create_worker_after_gate")
        calls = []
        for node in ast.walk(fn):
            if isinstance(node, ast.Call):
                name = node.func.attr if isinstance(node.func, ast.Attribute) else (node.func.id if isinstance(node.func, ast.Name) else "")
                if name in ("authorize_gate", "worker_factory"):
                    calls.append((node.lineno, name))
        self.assertLess(next(n for n, name in calls if name == "authorize_gate"),
                        next(n for n, name in calls if name == "worker_factory"))
        self.assertNotIn("compile_outer_v448", source)
        self.assertNotIn("win32_backend_v433", source)

    def test_clang_query_type_has_no_missing_trace_handles_dependency(self):
        import ast
        source = (HERE / "clang_q2c04c_query_type.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        self.assertNotIn("trace_handles_v436", imports)
        self.assertIn("clang_q2c04c_handle_identity", imports)
        self.assertTrue(any(isinstance(n, ast.ClassDef) and n.name == "TypeQuery" for n in ast.walk(tree)))

    def test_clang_handle_identity_has_no_diagnostic_trace_import(self):
        import ast
        source = (HERE / "clang_q2c04c_handle_identity.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module]
        self.assertNotIn("trace_handles_v436", imports)
        self.assertTrue(any(isinstance(n, ast.ClassDef) and n.name == "Observer" for n in ast.walk(tree)))
        self.assertTrue(any(isinstance(n, ast.FunctionDef) and n.name == "diff" for n in ast.walk(tree)))

    def test_worker_gate_check_precedes_backend_factory(self):
        import ast
        source = (HERE / "clang_q2c04c_worker.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "create_compiler_after_gate")
        calls = []
        for node in ast.walk(fn):
            if isinstance(node, ast.Call):
                name = node.func.attr if isinstance(node.func, ast.Attribute) else (node.func.id if isinstance(node.func, ast.Name) else "")
                if name in ("authorize_gate", "backend_factory", "create_suspended"):
                    calls.append((node.lineno, name))
        self.assertLess(next(n for n, name in calls if name == "authorize_gate"),
                        next(n for n, name in calls if name == "backend_factory"))
        self.assertLess(next(n for n, name in calls if name == "backend_factory"),
                        next(n for n, name in calls if name == "create_suspended"))
        self.assertNotIn("compile_worker_v448", source)
        self.assertNotIn("win32_backend_v433", source)

if __name__ == "__main__":
    unittest.main(verbosity=2)
