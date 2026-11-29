import os,sys,subprocess,tempfile,time,unittest,json
from pathlib import Path
from evidence_gate import load_archive,source_lock,canonical,sha,C,YEAR,YEAR_FIRST,YEAR_LAST,BOUNDARY_SHA
from named_annual_step import make_plan,decode
from named_owner_fixture import start,observe,SCHEMA
from native_execution_receipt_v038 import make_receipt,verify_receipt
from native_plan import require_native_admission

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"])
        _,cls.cats,cls.orig=load_archive(cls.archive)
        cls.lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
        rows=cls.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)
        numeric=rows[0];f=numeric[:-1].decode("ascii").split("\t")
        cls.target=int(f[1])
        cls.raw=numeric[:-1]+b"\t"+cls.cats["cutlets"][int(f[3])-1]["kotlin_catalog"].encode("utf-8")+b"\t"+cls.cats["months"][int(f[5])-1]["kotlin_catalog"].encode("utf-8")+b"\n"
        cls.stdin=f"{C}\t{cls.target}\n".encode("ascii")
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        fixture={"raw_hex":self.raw.hex(),"stdin_hex":self.stdin.hex(),
          "raw_sha256":sha(self.raw),"stdin_sha256":sha(self.stdin),"target_day":self.target}
        (self.root/"fixture.json").write_bytes(canonical(fixture))
    def tearDown(self):self.tmp.cleanup()
    def test_observer_crash_adoption_named_tsv9_and_v038(self):
        a=subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),"crash",str(self.root)],timeout=45)
        self.assertEqual(a.returncode,86)
        first=observe(self.root)
        self.assertEqual(first["status"],"LIVE_OWNER_ADOPTED",first)
        self.assertTrue(first["child_live"],first)
        self.assertEqual(first["new_processes"],0)
        with self.assertRaises(FileExistsError):start(self.root)
        until=time.monotonic()+35
        while not (self.root/"DONE.json").is_file():
            self.assertLess(time.monotonic(),until,"detached fixture owner deadline exceeded")
            s=observe(self.root)
            self.assertEqual(s["owner"],first["owner"])
            time.sleep(.1)
        final=observe(self.root)
        self.assertEqual(final["status"],"FINISHED_QA_REPLAY")
        self.assertEqual(final["owner"],first["owner"])
        self.assertEqual(final["native_date_calls"],0)
        self.assertEqual(final["process"]["job_readback"]["active_limit"],1)
        raw=(self.root/"child/stdout.bin").read_bytes()
        self.assertEqual(raw,self.raw)
        norm=decode("PROD-KT-CY",self.target,raw,None,None,self.cats)
        python_hash=sha(Path(sys.executable).read_bytes())
        plan=make_plan(self.lock,self.cats,python_hash);plan_sha=sha(canonical(plan))
        ordinal=self.target-YEAR_FIRST
        args=(plan,plan_sha,"PROD-KT-CY",YEAR,str(self.target),str(self.target),ordinal,norm,raw)
        receipt=make_receipt(*args)
        self.assertEqual(verify_receipt(*args,receipt),receipt)
        self.assertFalse(receipt["official_soak_authorized"])
        (self.root/"child/stdout.bin").write_bytes(b"forged\n")
        with self.assertRaises(ValueError):observe(self.root)
    def test_native_hold_and_no_request(self):
        with self.assertRaises(PermissionError):require_native_admission()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):observe(Path(d))
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="crash":
        root=Path(sys.argv[2]);start(root)
        until=time.monotonic()+20
        while True:
            state=observe(root)
            if state.get("child_live"):os._exit(86)
            if time.monotonic()>=until:raise RuntimeError("fixture child did not become live")
            time.sleep(.05)
    unittest.main(verbosity=2)
