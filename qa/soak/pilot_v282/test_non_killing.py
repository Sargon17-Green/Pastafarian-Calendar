import os,sys,tempfile,unittest,json
from pathlib import Path
from win_non_killing import run_observed
from two_lane_scheduler import TwoLaneCoordinator
from year_validator import robust_slow_threshold
from native_plan import require_native_admission
class Tests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def child(self,script,**kw):return run_observed([sys.executable,"-I","-B","-c",script],self.root,b"",**kw)
    def test_real_slow_child_finishes_same_pid(self):
        # No time compression or fake clock: 30s threshold, 32s actual child.
        r=self.child("import time,os;print(os.getpid(),flush=True);time.sleep(32);print('DONE',flush=True)",completed_durations=[1]*5)
        self.assertEqual(r["status"],"EXITED",r);self.assertEqual(r["exit_code"],0)
        self.assertTrue(r["slow_in_flight"]);self.assertFalse(r["killed_for_slowness"])
        self.assertIsNone(r["wall_limit_seconds"]);self.assertEqual(r["slow_threshold_seconds"],30)
        i=json.loads((self.root/"identity.json").read_text());s=json.loads((self.root/"slow.json").read_text())
        self.assertEqual((r["pid"],r["creation_filetime"]),(i["pid"],i["creation_filetime"]))
        self.assertEqual((r["pid"],r["creation_filetime"]),(s["pid"],s["creation_filetime"]))
        self.assertEqual((self.root/"stdout.bin").read_text().splitlines(),[str(r["pid"]),"DONE"])
        self.assertTrue(r["cleanup_exit_confirmed"])
    def test_real_resource_stop_not_slowness(self):
        r=self.child("import sys,time;sys.stdout.buffer.write(b'x'*8192);sys.stdout.flush();time.sleep(3)",output_bytes=1024)
        self.assertEqual(r["status"],"OUTPUT_LIMIT",r);self.assertFalse(r["killed_for_slowness"]);self.assertTrue(r["cleanup_exit_confirmed"])
    def test_real_exit_failure(self):
        r=self.child("raise SystemExit(7)")
        self.assertEqual((r["status"],r["exit_code"]),("NONZERO_EXIT",7),r)
        self.assertFalse(r["killed_for_slowness"])
    def test_policy_and_hold(self):
        self.assertEqual(robust_slow_threshold([]),300)
        self.assertEqual(robust_slow_threshold([1]*5),30)
        self.assertEqual(robust_slow_threshold([40]*5),120)
        with self.assertRaises(PermissionError):require_native_admission()
        s=TwoLaneCoordinator([5000],["REF-41","PROD-KT-CY"],{5000:4244})
        a=s.dispatch(0)[0];s.inspect_overdue(301)
        self.assertIs(s.active["slow"],a);self.assertEqual(s.dispatch(302),[])
        s.finish("slow",303,verified=True)
        b=s.dispatch(304)[0];self.assertEqual(b.job.engine,"PROD-KT-CY")
        s.finish(b.lane,305,verified=False,incident={"type":"INVALID_EVIDENCE"})
        self.assertEqual(s.dispatch(306),[]);self.assertEqual(s.verified_comparisons_completed,0)
if __name__=="__main__":unittest.main(verbosity=2)
