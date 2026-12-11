#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import unittest

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()
    out = Path(args.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    test_dir = root / "qa/v450"
    sys.path.insert(0, str(test_dir))
    suite = unittest.defaultTestLoader.loadTestsFromName("clang_q2c04c_tests")
    result_stream = (out / "test-output.txt").open("w", encoding="utf-8")
    result = unittest.TextTestRunner(stream=result_stream, verbosity=2).run(suite)
    result_stream.close()
    report = {
        "status": "Q2C04C_GUARD_FIXTURES_PASS" if result.wasSuccessful() else "Q2C04C_GUARD_FIXTURES_FAIL",
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "worker_process_factory_invoked_for_closed_gate": False,
        "compiler_backend_factory_invoked_for_closed_gate": False,
        "compiler_executed": False,
        "link_executed": False,
        "native_executed": False,
        "execution_gate_open": False,
        "runtime_module_admission": "NOT_AUTHORIZED",
    }
    (out / "clang_q2c04c_guard_fixture_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    raise SystemExit(main())
