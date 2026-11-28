import os,sys,subprocess,tempfile,time,unittest,json
from pathlib import Path
from detached_owner import *
class Tests(unittest.TestCase):
    def test_actual_observer_crash_and_adoption(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            # Observer crashes after both owner and converter stand-in are live.
            a=subprocess.run([sys.executable,"-B",__file__,"crash",d],timeout=45)
            self.assertEqual(a.returncode,86)
            first=observe(root);self.assertEqual(first["status"],"LIVE_OWNER_ADOPTED",first)
            self.assertTrue(first["child_live"],first)
            self.assertEqual(first["new_processes"],0)
            with self.assertRaises(FileExistsError):start(root)
            # Duplicate start left a .part file; it cannot change the pinned request.
            until=time.monotonic()+30
            while not (root/"DONE.json").exists():
                self.assertLess(time.monotonic(),until,"fixture deadline exceeded")
                s=observe(root);self.assertEqual(s["owner"],first["owner"]);self.assertEqual(s["new_processes"],0)
                time.sleep(.1)
            final=observe(root)
            self.assertEqual(final["status"],"FINISHED_QA_OWNER_REPLAY")
            self.assertEqual(final["owner"],first["owner"]);self.assertEqual(final["child"],first["child"])
            self.assertEqual(final["whole_year_credit"],0)
            # Tampered output must fail despite intact DONE.
            (root/"child/stdout.bin").write_bytes(b"forged\n")
            with self.assertRaises(ValueError):observe(root)
    def test_hold(self):
        with self.assertRaises(PermissionError):require_native_admission()
    def test_no_request_no_adoption(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):observe(Path(d))
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="crash":
        root=Path(sys.argv[2]);start(root)
        until=time.monotonic()+15
        while True:
            s=observe(root)
            if s.get("child_live"):os._exit(86)
            if time.monotonic()>=until:raise RuntimeError("child not live")
            time.sleep(.05)
    unittest.main(verbosity=2)
