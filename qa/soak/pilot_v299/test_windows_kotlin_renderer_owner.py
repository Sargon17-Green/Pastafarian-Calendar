import os,sys,subprocess,tempfile,time,unittest,shutil
from pathlib import Path
from evidence_gate import load_archive,source_lock,canonical,sha,C,YEAR,YEAR_FIRST,YEAR_LAST,BOUNDARY_SHA
from named_annual_step import make_plan,decode
from named_renderer_owner import start,observe
from native_execution_receipt_v038 import make_receipt,verify_receipt
from year_validator import YearCase,parse_line
from native_plan import require_native_admission

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"])
        _,cls.cats,cls.orig=load_archive(cls.archive)
        cls.lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
        cls.numeric=cls.orig["PROD-KT-CY/os-stdout.tsv"]
        cls.numeric_rows=cls.numeric.splitlines(keepends=True)
        cls.baseline=cls.orig["REF-41/native-normalized.jsonl"].splitlines(keepends=True)
        if len(cls.numeric_rows)!=2 or len(cls.baseline)!=2:raise ValueError("expected two archived original rows")
        expected=[]
        for line in cls.numeric_rows:
            f=line[:-1].decode("ascii").split("\t")
            expected.append(line[:-1]+b"\t"+cls.cats["cutlets"][int(f[3])-1]["kotlin_catalog"].encode("utf-8")+
                b"\t"+cls.cats["months"][int(f[5])-1]["kotlin_catalog"].encode("utf-8")+b"\n")
        cls.expected=b"".join(expected)
        cls.java=Path(os.environ["JAVA_EXE"]).resolve(strict=True)
        cls.renderer=Path(os.environ["V295_RENDERER_JAR"]).resolve(strict=True)
        cls.original=Path(os.environ["V278_JAR"]).resolve(strict=True)
        cls.classes=Path(os.environ["V299_WRAPPER_CLASSES"]).resolve(strict=True)
        cls.renderer_source=Path(os.environ["V295_RENDERER_SOURCE"]).resolve(strict=True)
        cls.wrapper_source=Path(os.environ["V299_WRAPPER_SOURCE"]).resolve(strict=True)
        argv=[str(cls.java),"-Xmx128m","-XX:ActiveProcessorCount=2","-cp",
            os.pathsep.join((str(cls.classes),str(cls.renderer),str(cls.original))),"pastafari.DelayedNativeCatalogReplay"]
        cls.fixture={"stdin_hex":cls.numeric.hex(),"expected_hex":cls.expected.hex(),
            "stdin_sha256":sha(cls.numeric),"expected_sha256":sha(cls.expected),
            "java_exe":str(cls.java),"renderer_jar":str(cls.renderer),"original_jar":str(cls.original),
            "wrapper_classes":str(cls.classes),
            "wrapper_class_sha256":sha((cls.classes/"pastafari"/"DelayedNativeCatalogReplay.class").read_bytes()),
            "renderer_source":str(cls.renderer_source),"renderer_source_sha256":sha(cls.renderer_source.read_bytes()),
            "wrapper_source":str(cls.wrapper_source),"wrapper_source_sha256":sha(cls.wrapper_source.read_bytes()),
            "argv":argv}
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        (self.root/"fixture.json").write_bytes(canonical(self.fixture))
    def tearDown(self):self.tmp.cleanup()
    def test_windows_detached_owner_runs_kotlin_renderer_and_receipts(self):
        a=subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),"crash",str(self.root)],timeout=60)
        self.assertEqual(a.returncode,86)
        first=observe(self.root)
        self.assertEqual(first["status"],"LIVE_OWNER_ADOPTED",first)
        self.assertTrue(first["child_live"],first)
        self.assertEqual(first["new_processes"],0)
        with self.assertRaises(ValueError):start(self.root)
        self.assertFalse((self.root/"request.json.part").exists())
        until=time.monotonic()+45
        while not (self.root/"DONE.json").is_file():
            self.assertLess(time.monotonic(),until,"detached Kotlin renderer owner deadline exceeded")
            state=observe(self.root)
            self.assertEqual(state["owner"],first["owner"])
            time.sleep(.1)
        final=observe(self.root)
        self.assertEqual(final["status"],"FINISHED_WINDOWS_KOTLIN_RENDERER_REPLAY")
        self.assertEqual(final["owner"],first["owner"])
        self.assertEqual(final["native_date_calls"],0)
        self.assertEqual(final["whole_year_credit"],0)
        self.assertEqual(final["process"]["job_readback"]["active_limit"],1)
        raw=(self.root/"child/stdout.bin").read_bytes()
        self.assertEqual(raw,self.expected)
        case=YearCase(C,YEAR,str(YEAR_FIRST),str(YEAR_LAST),BOUNDARY_SHA)
        plan=make_plan(self.lock,self.cats,sha(Path(sys.executable).read_bytes()))
        psha=sha(canonical(plan))
        receipt_records=[];normalized_rows=[]
        for i,line in enumerate(raw.splitlines(keepends=True)):
            fields=self.numeric_rows[i][:-1].decode("ascii").split("\t")
            target=int(fields[1])
            norm=decode("PROD-KT-CY",target,line,None,None,self.cats)
            got=parse_line(norm.decode("utf-8"),i+1,case,target)
            expected=parse_line(self.baseline[i].decode("utf-8"),i+1,case,target)
            self.assertEqual(got.normalized,expected.normalized)
            self.assertEqual(got.raw_names,(self.cats["cutlets"][int(fields[3])-1]["kotlin_catalog"],
                self.cats["months"][int(fields[5])-1]["kotlin_catalog"]))
            ordinal=target-YEAR_FIRST
            args=(plan,psha,"PROD-KT-CY",YEAR,str(target),str(target),ordinal,norm,line)
            receipt=make_receipt(*args)
            self.assertEqual(verify_receipt(*args,receipt),receipt)
            self.assertFalse(receipt["official_soak_authorized"])
            receipt_records.append({"target_day":target,"raw_sha256":sha(line),"normalized_sha256":sha(norm),"receipt":receipt})
            normalized_rows.append(norm)
        evidence=Path(os.environ["V299_EVIDENCE_DIR"]).resolve()
        evidence.mkdir(parents=True,exist_ok=True)
        shutil.copytree(self.root,evidence/"runtime")
        (evidence/"original-numeric.tsv").write_bytes(self.numeric)
        (evidence/"named-raw.tsv").write_bytes(raw)
        (evidence/"normalized.jsonl").write_bytes(b"".join(normalized_rows))
        (evidence/"receipts.json").write_bytes(canonical({"plan_sha256":psha,"receipts":receipt_records}))
        (evidence/"plan.json").write_bytes(canonical(plan))
        (self.root/"child/stdout.bin").write_bytes(b"forged\n")
        with self.assertRaises(ValueError):observe(self.root)
    def test_native_hold_and_missing_request(self):
        with self.assertRaises(PermissionError):require_native_admission()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):observe(Path(d))
    def test_fixture_hash_tampering_stops_before_owner_launch(self):
        fx=dict(self.fixture);fx["stdin_hex"]="00"+fx["stdin_hex"][2:]
        (self.root/"fixture.json").write_bytes(canonical(fx))
        with self.assertRaises(ValueError):start(self.root)
        self.assertFalse((self.root/"request.json").exists())
        self.assertFalse((self.root/"owner.json").exists())
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="crash":
        root=Path(sys.argv[2]);start(root)
        until=time.monotonic()+30
        while True:
            state=observe(root)
            if state.get("child_live"):os._exit(86)
            if time.monotonic()>=until:raise RuntimeError("Java Kotlin-renderer fixture child did not become live")
            time.sleep(.05)
    unittest.main(verbosity=2)
