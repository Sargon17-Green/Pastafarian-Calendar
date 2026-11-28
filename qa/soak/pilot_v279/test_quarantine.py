import os,sys,tempfile,unittest,subprocess
from pathlib import Path
from quarantine import *
from test_evidence_gate import Tests as FixtureSource
from evidence_gate import commands
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FixtureSource.setUpClass();cls.fixture=FixtureSource()
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"q.db"
    def tearDown(self):self.tmp.cleanup()
    def open(self):return Quarantine(self.path,self.fixture.archive,self.fixture.source)
    def inputs(self,second=False,crlf=False,mismatch=False):
        a=self.fixture.fixture(crlf)[:-1]
        if second:
            orig=self.fixture.orig;t=-15055671
            a[0]=t
            for i,key in ((1,"REF-41/native-raw.jsonl"),(2,"REF-41/native-normalized.jsonl"),(3,"PROD-KT-CY/os-stdout.tsv")):
                a[i]=orig[key].splitlines(keepends=True)[1]
            if crlf:a[3]=a[3][:-1]+b"\r\n"
            a[4].update(first_target_day=str(t),last_target_day=str(t),raw_stream_sha256=sha(a[1]),normalized_stream_sha256=sha(a[2]))
            root=Path.cwd();a[10]=commands(t,*[root/x for x in ("python.exe","java.exe","adapter.py","sources","orig.jar","py","kt")])
            for i,e in ((5,"REF-41"),(6,"PROD-KT-CY")):
                a[i].update(argv=a[10][e]["argv"],stdin_sha256=sha(a[10][e]["stdin"]))
        if mismatch:
            fields=a[3].rstrip(b"\r\n").split(b"\t");fields[-1]=str(int(fields[-1])+1).encode()
            a[3]=b"\t".join(fields)+(b"\r\n" if crlf else b"\n")
        a[6].update(stdout_sha256=sha(a[3]),stdout_bytes=len(a[3]))
        return a
    def test_two_replays_exact_crlf_and_zero_credit(self):
        a=self.inputs(crlf=True)
        with self.open() as d:
            self.assertEqual(d.append_fixture(a),"QUARANTINED")
            self.assertEqual(d.append_fixture(a),"ALREADY_QUARANTINED")
            self.assertEqual(d.append_fixture(self.inputs(second=True)),"QUARANTINED")
        with self.open() as d:
            s=d.audit();self.assertEqual(s["quarantined_pairs"],2);self.assertEqual(s["whole_year_credit"],0)
            stored=unpack(strict_json(d.db.execute("SELECT payload FROM pairs ORDER BY t LIMIT 1").fetchone()[0]))
            self.assertEqual(stored[3],a[3])
            with self.assertRaises(ValueError):d.append_fixture(self.inputs())
    def test_invalid_not_committed(self):
        a=self.inputs();a[6]["exit_code"]=1
        with self.open() as d:
            with self.assertRaises(ValueError):d.append_fixture(a)
            self.assertEqual(d.audit()["quarantined_pairs"],0)
    def test_first_mismatch_persists(self):
        with self.open() as d:d.append_fixture(self.inputs(mismatch=True))
        with self.open() as d:
            self.assertIsNotNone(d.audit()["first_fixture_mismatch"])
            with self.assertRaises(ValueError):d.append_fixture(self.inputs(second=True))
    def test_rehash_tamper_detected(self):
        with self.open() as d:
            d.append_fixture(self.inputs())
            p,r=d.db.execute("SELECT payload,receipt FROM pairs").fetchone()
            x=strict_json(r);x["whole_year_credit"]=1;r=canonical(x)
            d.db.execute("UPDATE pairs SET receipt=?,digest=?",(r,sha(p+r)))
            with self.assertRaises(ValueError):d.audit()
    def crash(self,stage,rc):
        a=subprocess.run([sys.executable,__file__,"crash",str(self.path),stage],timeout=20)
        self.assertEqual(a.returncode,rc)
        with self.open() as d:self.assertEqual(d.audit()["quarantined_pairs"],int(stage=="after_commit"))
    def test_crash_before(self):self.crash("before_commit",73)
    def test_crash_after(self):self.crash("after_commit",74)
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="crash":
        Tests.setUpClass();t=Tests();t.path=Path(sys.argv[2])
        with t.open() as d:d.append_fixture(t.inputs(),crash=sys.argv[3])
        raise SystemExit(99)
    unittest.main(verbosity=2)
