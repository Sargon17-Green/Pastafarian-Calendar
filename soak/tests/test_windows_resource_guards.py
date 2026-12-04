#!/usr/bin/env python3
"""Windows import-safety tests. No child converter or calendar F is started."""
import os
import sys
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "runner"
sys.path.insert(0, str(RUNNER))

@unittest.skipUnless(os.name == "nt", "Windows-specific import guard")
class WindowsResourceGuardTests(unittest.TestCase):
    def test_posix_only_modules_import_without_resource(self):
        import supervised_original_one_day_v043 as one
        import supervised_original_python_kotlin_day_v045 as both
        self.assertIsNone(one.resource)
        self.assertIsNone(both.resource)

    def test_resource_limiters_fail_closed_instead_of_bypassing_limits(self):
        import supervised_original_one_day_v043 as one
        import supervised_original_python_kotlin_day_v045 as both
        with self.assertRaisesRegex(RuntimeError, "must use Job Object owner"):
            one._low_priority_limits(1024 * 1024 * 1024)
        with self.assertRaisesRegex(RuntimeError, "must use Job Object owner"):
            both._child_limits()

if __name__ == "__main__":
    unittest.main()
