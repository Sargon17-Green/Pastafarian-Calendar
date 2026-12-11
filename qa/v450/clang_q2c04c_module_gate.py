"""Explicit-pin-only Clang runtime module gate; never derives pins from a PE census."""
from __future__ import annotations
import re
from pathlib import PureWindowsPath

class ModuleGateError(ValueError):
    pass

def canonical_path(value: str) -> str:
    if not isinstance(value, str) or "/" in value:
        raise ModuleGateError("noncanonical Windows module path")
    p = PureWindowsPath(value)
    if not p.is_absolute() or not p.drive or ".." in p.parts or str(p).casefold() != value.casefold():
        raise ModuleGateError("module path must be absolute, canonical and traversal-free")
    return str(p).casefold()

class ClangModuleGate:
    def __init__(self, compiler_path: str, compiler_pin: dict,
                 runtime_module_pins: list[dict], admission: str):
        if admission != "APPROVED":
            raise ModuleGateError("runtime module admission is not approved")
        self.root = canonical_path(compiler_path)
        self.root_pin = self._pin(compiler_pin, self.root)
        if not isinstance(runtime_module_pins, list) or not runtime_module_pins:
            raise ModuleGateError("explicit runtime module pins are required")
        self.pins = {}
        for item in runtime_module_pins:
            if not isinstance(item, dict):
                raise ModuleGateError("runtime module pin must be an object")
            path = canonical_path(item.get("path"))
            if path == self.root or path in self.pins:
                raise ModuleGateError("duplicate or root runtime module pin")
            if PureWindowsPath(path).suffix.casefold() != ".dll":
                raise ModuleGateError("runtime module pin must identify a DLL")
            self.pins[path] = self._pin(item, path)
        self.pid = None
        self.loaded = {}
        self.observed_modules = set()
        self.seen = []
        self.exit_code = None
        self.failed = False

    @staticmethod
    def _pin(item: dict, path: str) -> dict:
        size, digest = item.get("size"), item.get("sha256")
        if type(size) is not int or size <= 0:
            raise ModuleGateError("module pin size must be a positive integer")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ModuleGateError("module pin SHA-256 is invalid")
        return {"path": path, "size": size, "sha256": digest}

    def _evidence(self, event: dict, pin: dict) -> None:
        if event.get("file_handle_evidence") is not True or event.get("file_identity_stable") is not True:
            raise ModuleGateError("module event lacks stable file-handle identity evidence")
        if type(event.get("size")) is not int or event["size"] != pin["size"]:
            raise ModuleGateError("module size differs from approved pin")
        if event.get("sha256") != pin["sha256"]:
            raise ModuleGateError("module SHA-256 differs from approved pin")

    def event(self, event: dict) -> None:
        try:
            if self.failed or self.exit_code is not None:
                raise ModuleGateError("module event stream is terminal")
            if not isinstance(event, dict) or type(event.get("pid")) is not int or event["pid"] <= 0:
                raise ModuleGateError("invalid module event PID")
            if len(self.seen) >= 1024:
                raise ModuleGateError("module event budget exceeded")
            kind = event.get("event")
            if kind in ("create", "load"):
                path = canonical_path(event.get("path"))
                pin = self.root_pin if kind == "create" else self.pins.get(path)
                if pin is None:
                    raise ModuleGateError("module path is not explicitly admitted")
                self._evidence(event, pin)
                base = event.get("base")
                if type(base) is not int or base <= 0 or base in self.loaded:
                    raise ModuleGateError("invalid or duplicate image base")
                if kind == "create":
                    if self.pid is not None or path != self.root:
                        raise ModuleGateError("unexpected executable or child process")
                    self.pid = event["pid"]
                else:
                    if self.pid != event["pid"]:
                        raise ModuleGateError("module load belongs to an unknown process")
                self.loaded[base] = path
                self.observed_modules.add(path)
            elif kind == "unload":
                base = event.get("base")
                if self.pid != event["pid"] or type(base) is not int or base not in self.loaded:
                    raise ModuleGateError("unknown module unload")
                del self.loaded[base]
            elif kind == "exit":
                if self.pid != event["pid"] or type(event.get("exit")) is not int:
                    raise ModuleGateError("unexpected process exit")
                self.exit_code = event["exit"]
            else:
                raise ModuleGateError("unknown module event")
            self.seen.append(dict(event))
        except Exception:
            self.failed = True
            raise

    def finalize(self) -> dict:
        if self.failed or self.pid is None or self.exit_code != 0 or self.loaded:
            raise ModuleGateError("runtime module event stream did not close cleanly")
        return {"status": "CLANG_RUNTIME_MODULE_TRACE_PASS", "pid": self.pid,
                "events": len(self.seen), "modules_observed": len(self.observed_modules),
                "admission_source": "explicit runtime_module_pins only"}
