import os,sys,subprocess,tempfile,unittest
from pathlib import Path
import test_attempt_recovery as fixtures
from orphan_recovery import recover_fixture,recover_native
from annual_step import sha
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):fixtures.Tests.setUpClass()
    def setUp(self):
        self.f=fixtures.Tests();self.f.setUp()
    def tearDown(self):self.f.tearDown()
    def rec(self,s,**kw):
        f=self.f
        return recover_fixture(s,f.root,f.lock,f.cats,f.paths,f.hashes,**kw)
    def test_orphan_no_new_process_idempotent(self):
        with self.f.open() as s:
            work=self.f.attempt(s,s.pending_jobs()[0],commit=False)
            (work/"validated.json").unlink()
            r=self.rec(s);self.assertEqual(r["status"],"RECOVERED_FIXTURE_ONLY");self.assertEqual(r["new_processes"],0)
            self.assertEqual(self.rec(s)["status"],"NOTHING_TO_RECOVER")
            self.assertEqual(self.f.audit(s)["verified_committed_attempts"],1)
    def test_incomplete_and_hold(self):
        with self.f.open() as s:
            self.f.attempt(s,s.pending_jobs()[0],commit=False,incomplete=True)
            self.assertEqual(self.rec(s)["status"],"INCOMPLETE_NO_RELAUNCH")
        with self.assertRaises(PermissionError):recover_native()
    def test_tampered_orphan_not_committed(self):
        with self.f.open() as s:
            work=self.f.attempt(s,s.pending_jobs()[0],commit=False)
            (work/"stdout.bin").write_bytes(b"tampered\n")
            with self.assertRaises(ValueError):self.rec(s)
            self.assertEqual(s.progress()["committed_chunks"],0)
    def test_candidate_orphan_after_full_baseline(self):
        with self.f.open() as s:
            for _ in range(2):self.f.attempt(s,s.pending_jobs()[0])
            self.f.attempt(s,s.pending_jobs()[0],commit=False)
            self.assertEqual(self.rec(s)["engine"],"PROD-KT-CY")
            self.assertEqual(s.progress()["verified_comparisons_completed"],0)
    def test_crash_recovery_all_publication_stages(self):
        for stage,rc in (("after_validation_fsync",81),("after_validation_publish",82),
                         ("after_payload_fsync",73),("after_payload_publish",74),("after_db_commit",75)):
            with self.subTest(stage=stage):
                f=fixtures.Tests();f.setUp()
                try:
                    with f.open() as s:
                        work=f.attempt(s,s.pending_jobs()[0],commit=False)
                        (work/"validated.json").unlink()
                    a=subprocess.run([sys.executable,__file__,"crash",str(f.root),stage],timeout=20)
                    self.assertEqual(a.returncode,rc)
                    with f.open() as s:
                        r=recover_fixture(s,f.root,f.lock,f.cats,f.paths,f.hashes)
                        self.assertEqual(r["status"],"NOTHING_TO_RECOVER" if rc==75 else "RECOVERED_FIXTURE_ONLY")
                        self.assertEqual(f.audit(s)["verified_committed_attempts"],1)
                finally:f.tearDown()
if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]=="crash":
        fixtures.Tests.setUpClass();f=fixtures.Tests();f.setUp()
        f.root=Path(sys.argv[2]);f.paths={x:f.root/x for x in ("python","java","adapter","pyroot","jar")}
        with f.open() as s:recover_fixture(s,f.root,f.lock,f.cats,f.paths,f.hashes,crash=sys.argv[3])
        raise SystemExit(99)
    unittest.main(verbosity=2)
