import json, os, subprocess, sys, tempfile, unittest, zipfile, io
from pathlib import Path
from pair_ledger import Ledger,Halted,canonical,sha,C,YEAR,YEAR_FIRST,YEAR_LAST
CUT={f"C{i}":i for i in range(1,18)}
MON={f"M{i}":i for i in range(1,48)}
def payload(t,delta=0):
    # Deliberately synthetic rows, not calendar dates or a normative transcript.
    raw=canonical({"calculation_day":C,"target_day":str(t),"native_date_ids":{"year_number":YEAR,"cutlet_name_index":1,"day_in_cutlet":1,"month_name_index":1,"day_in_month":1},"native_names":{"cutlet":"C1","month":"M1"}})+b"\n"
    norm=canonical({"calculation_day":C,"target_day":str(t),"year":YEAR,"cutlet_index":1,"day_in_cutlet":1,"month_index":1,"day_in_month":1,"cutlet_name_raw":"C1","month_name_raw":"M1","source_raw_sha256":sha(raw)})+b"\n"
    return raw,norm,f"{C}\t{t}\t{YEAR}\t1\t1\t1\t{1+delta}\n".encode()
class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/"test.db"
    def tearDown(self): self.tmp.cleanup()
    def open(self): return Ledger(self.path,CUT,MON)
    def test_full_coverage_and_resume(self):
        with self.open() as d:
            for t in range(YEAR_FIRST,YEAR_FIRST+10):
                d.reserve(t); d.complete_synthetic(t,*payload(t))
        with self.open() as d:
            self.assertEqual(d.audit()["next_target"],YEAR_FIRST+10)
            for t in range(YEAR_FIRST+10,YEAR_LAST+1):
                d.reserve(t); d.complete_synthetic(t,*payload(t))
            r=d.audit();self.assertTrue(r["synthetic_year_coverage_complete"])
            self.assertEqual(r["matched_synthetic_pairs"],4244)
            self.assertEqual(r["whole_year_credit"],0)
            with self.assertRaises(ValueError):d.reserve(YEAR_LAST+1)
    def test_first_difference_atomic_halt(self):
        with self.open() as d:
            d.reserve(YEAR_FIRST);d.complete_synthetic(YEAR_FIRST,*payload(YEAR_FIRST))
            t=YEAR_FIRST+1;d.reserve(t);d.complete_synthetic(t,*payload(t,1))
        with self.open() as d:
            r=d.audit();self.assertEqual(r["matched_synthetic_pairs"],1)
            self.assertEqual(r["first_mismatch"]["target_day"],str(t))
            self.assertEqual(r["first_mismatch"]["first_different_field"],"day_in_month")
            with self.assertRaises(Halted):d.reserve(t+1)
            with self.assertRaises(Halted):d.complete_synthetic(t,*payload(t))
    def test_bad_data_and_double_claim(self):
        with self.open() as d:
            with self.assertRaises(ValueError):d.reserve(YEAR_FIRST+1)
            d.reserve(YEAR_FIRST)
            with self.open() as other:
                with self.assertRaises(Halted):other.reserve(YEAR_FIRST)
            raw,norm,kt=payload(YEAR_FIRST)
            with self.assertRaises(ValueError):d.complete_synthetic(YEAR_FIRST,raw,norm,kt[:-1])
            self.assertEqual(d.audit()["pending"],YEAR_FIRST)
            with self.assertRaises(Halted):d.reserve(YEAR_FIRST+1)
    def test_tamper(self):
        with self.open() as d:
            d.reserve(YEAR_FIRST);d.complete_synthetic(YEAR_FIRST,*payload(YEAR_FIRST))
            d.db.execute("UPDATE evidence SET receipt=?",(b"{}",))
            with self.assertRaises(ValueError):d.audit()
    def test_plan_mismatch(self):
        with self.open():pass
        with self.assertRaises(ValueError):Ledger(self.path,{**CUT,"C1":2},MON)
    def crash_test(self,stage,code):
        r=subprocess.run([sys.executable,__file__,"crash",str(self.path),stage],timeout=15)
        self.assertEqual(r.returncode,code)
        with self.open() as d:
            a=d.audit()
            if stage=="before_commit":
                self.assertEqual(a["pending"],YEAR_FIRST)
                self.assertEqual(a["matched_synthetic_pairs"],0)
                with self.assertRaises(Halted):d.reserve(YEAR_FIRST+1)
            else:
                self.assertEqual(a["matched_synthetic_pairs"],1)
                self.assertEqual(a["next_target"],YEAR_FIRST+1)
    def test_real_process_crash_before_commit(self):self.crash_test("before_commit",73)
    def test_real_process_crash_after_commit(self):self.crash_test("after_commit",74)
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="crash":
        with Ledger(sys.argv[2],CUT,MON) as d:
            d.reserve(YEAR_FIRST);d.complete_synthetic(YEAR_FIRST,*payload(YEAR_FIRST),crash=sys.argv[3])
        raise SystemExit(99)
    unittest.main(verbosity=2)
