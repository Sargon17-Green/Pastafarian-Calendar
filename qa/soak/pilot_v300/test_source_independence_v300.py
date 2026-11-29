import unittest
from audit_source_independence_v300 import run_audit

class SourceIndependenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run_audit()
    def test_exact_pinned_source_trees(self):
        self.assertEqual(self.r["python_reference"]["commit"],"0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4")
        self.assertEqual(self.r["kotlin_production"]["commit"],"0c703446d8a3b7435698bd16402ac5fa30e461c9")
        self.assertEqual(self.r["kotlin_production"]["source_file_count"],64)
    def test_distinct_source_closures(self):
        self.assertEqual(self.r["source_separation"]["shared_blob_count"],0)
        self.assertEqual(self.r["source_separation"]["verdict"],"DISTINCT_SOURCE_CLOSURES")
    def test_python_and_kotlin_import_boundaries(self):
        self.assertEqual(self.r["python_reference"]["imports"],["__future__","dataclasses","functools","math","pathlib","typing"])
        self.assertFalse(self.r["source_separation"]["python_imports_production_package"])
        self.assertFalse(self.r["source_separation"]["kotlin_imports_python_reference"])
    def test_common_mathematical_fingerprints(self):
        f=self.r["mathematical_fingerprints"]
        self.assertTrue(all(v is True for k,v in f.items() if k not in ("verdict",)))
        self.assertEqual(f["verdict"],"COMMON_CANONICAL_MATHEMATICAL_MODEL")
    def test_bridge_axis_and_name_boundary_are_not_overstated(self):
        self.assertEqual(self.r["coordinate_note"]["verdict"],"COMMENT_LABEL_MISMATCH_REQUIRES_DOCUMENTATION_CORRECTION")
        self.assertTrue(self.r["name_boundary"]["kotlin_production_bridge_emits_numeric_indices"])
        self.assertFalse(self.r["name_boundary"]["kotlin_production_bridge_calls_language_catalog"])
    def test_no_native_credit_or_hold_release(self):
        d=self.r["decision"]
        self.assertEqual(d["algorithmic_independence"],"UNPROVEN")
        self.assertEqual(d["independent_engine_credit"],0)
        self.assertEqual(d["native_date_calls"],0)
        self.assertTrue(d["STOP_NEW_NATIVE_SOAK_DISPATCH"])
if __name__=="__main__":
    unittest.main(verbosity=2)
