import hashlib,json,os,sys,tempfile,unittest
from pathlib import Path
from win_job import run_bounded
from native_plan import commands,require_native_admission,FIRST,LAST
class Tests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def run_child(self,script,**kw):
        return run_bounded([sys.executable,"-I","-B","-c",script],self.root,b"xyz\n",**kw)
    def test_real_job_success(self):
        r=self.run_child("import sys;sys.stdout.buffer.write(sys.stdin.buffer.read());sys.stderr.buffer.write(b'err')",wall_seconds=30)
        self.assertEqual(r["status"],"EXITED",r);self.assertEqual(r["exit_code"],0)
        self.assertTrue(r["job_assigned_before_resume"]);self.assertTrue(r["cleanup_exit_confirmed"])
        self.assertEqual(r["job_readback"]["cpu_rate"],500);self.assertEqual(r["job_readback"]["active_limit"],1)
        self.assertEqual((self.root/"stdout.bin").read_bytes(),b"xyz\n")
        self.assertEqual((self.root/"stderr.bin").read_bytes(),b"err")
        self.assertEqual(r["stdout_sha256"],hashlib.sha256(b"xyz\n").hexdigest())
        self.assertEqual(r,json.loads((self.root/"process.json").read_text()))
        with self.assertRaises(FileExistsError):self.run_child("pass")
    def test_nonzero(self):
        r=self.run_child("raise SystemExit(7)",wall_seconds=30)
        self.assertEqual((r["status"],r["exit_code"]),("NONZERO_EXIT",7),r)
    def test_watchdog(self):
        r=self.run_child("import time;time.sleep(30)",wall_seconds=2)
        self.assertEqual(r["status"],"WALL_WATCHDOG",r);self.assertTrue(r["cleanup_exit_confirmed"])
    def test_output_limit(self):
        r=self.run_child("import sys,time;sys.stdout.buffer.write(b'x'*8192);sys.stdout.flush();time.sleep(2)",output_bytes=1024,wall_seconds=30)
        self.assertEqual(r["status"],"OUTPUT_LIMIT",r);self.assertTrue(r["cleanup_exit_confirmed"])
        self.assertGreater(r["stdout_bytes"],1024);self.assertIsNone(r["stdout_sha256"])
    def test_child_process_denied(self):
        r=self.run_child("import subprocess,sys\ntry: subprocess.run([sys.executable,'-c','pass'],check=True)\nexcept (OSError,subprocess.CalledProcessError): sys.exit(0)\nsys.exit(99)",wall_seconds=30)
        self.assertEqual((r["status"],r["exit_code"]),("EXITED",0),r)
    def test_exact_plan_hold(self):
        with self.assertRaises(PermissionError):require_native_admission()
        a=[self.root/x for x in ("python.exe","java.exe","adapter.py","sources","original.jar","py","kt")]
        for t in (FIRST,LAST):
            c=commands(t,*a)
            self.assertIn(str(t),c["REF-41"]["argv"]);self.assertTrue(c["PROD-KT-CY"]["stdin"].endswith(f"\t{t}\n".encode()))
        with self.assertRaises(ValueError):commands(LAST+1,*a)
        with self.assertRaises(ValueError):commands(FIRST,*a[:-1],a[-2])
if __name__=="__main__":unittest.main(verbosity=2)
