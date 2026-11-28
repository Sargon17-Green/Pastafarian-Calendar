import copy,os,sys,tempfile,unittest
from pathlib import Path
from evidence_gate import *
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"]);cls.inv,cls.cats,cls.orig=load_archive(cls.archive)
        cls.source=source_lock(cls.archive,os.environ["V278_PYROOT"],os.environ["V278_KTROOT"],os.environ["V278_ADAPTER"],os.environ["V278_JAR"])
    def fixture(self,crlf=False):
        t=-15055672;raw=self.orig["REF-41/native-raw.jsonl"].splitlines(keepends=True)[0]
        norm=self.orig["REF-41/native-normalized.jsonl"].splitlines(keepends=True)[0]
        kt=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[0]
        if crlf:kt=kt[:-1]+b"\r\n"
        root=Path.cwd();plan=commands(t,*[root/x for x in ("python.exe","java.exe","adapter.py","sources","orig.jar","py","kt")])
        hashes={"REF-41":"a"*64,"PROD-KT-CY":"b"*64};pylog=b"fixture\n"
        def rep(engine,out):
            return {"schema":"SOAK_V277_WINDOWS_PROCESS/1","argv":plan[engine]["argv"],"stdin_sha256":sha(plan[engine]["stdin"]),
            "exe_sha256_before":hashes[engine],"exe_sha256_after":hashes[engine],"status":"EXITED","exit_code":0,
            "job_assigned_before_resume":True,"resumed":True,"cleanup_exit_confirmed":True,"pid":123,"creation_filetime":42,
            "job_readback":{"flags":0x2308,"active_limit":1,"cpu_rate":500,"job_commit_cap":1024**3,"process_commit_cap":1024**3},
            "cpu_rate":500,"memory_bytes":1024**3,"wall_limit_seconds":600,"elapsed_seconds":1,
            "output_poll_limit_bytes":1024**2,"stdout_bytes":len(out),"stdout_sha256":sha(out),"stderr_bytes":0,"stderr_sha256":sha(b"")}
        tr={"status":"NATIVE_TRANSPORT_OUTPUT_COMPLETE_NOT_COMPARED","engine":"REF-41","source_commit":PY_COMMIT,
            "source_sha256":PY_SHA,"calculation_day":C,"first_target_day":str(t),"last_target_day":str(t),"rows":1,
            "raw_stream_sha256":sha(raw),"normalized_stream_sha256":sha(norm),"boundary_evidence_sha256":BOUNDARY_SHA,"verified_comparisons_completed":0}
        return [t,raw,norm,kt,tr,rep("REF-41",pylog),rep("PROD-KT-CY",kt),pylog,b"",b"",plan,hashes,self.cats]
    def test_exact_source_lock(self):
        self.assertEqual(self.source["kotlin_inputs"],64);self.assertFalse(self.source["native_admission"])
    def test_lf_crlf_preserved(self):
        a=verify_fixture_pair(*self.fixture());b=verify_fixture_pair(*self.fixture(True))
        self.assertEqual(a["result"]["kotlin_comparator_lf_sha256"],b["result"]["kotlin_comparator_lf_sha256"])
        self.assertNotEqual(a["result"]["kotlin_os_stdout_sha256"],b["result"]["kotlin_os_stdout_sha256"])
        self.assertEqual(b["result"]["comparison"]["matched_original_day_pairs"],1)
        self.assertEqual(b["whole_year_credit"],0)
    def test_both_archived_rows(self):
        for raw,norm,kt in zip(*(self.orig[x].splitlines(keepends=True) for x in ("REF-41/native-raw.jsonl","REF-41/native-normalized.jsonl","PROD-KT-CY/os-stdout.tsv"))):
            t=int(strict_json(raw)["target_day"]);v=semantic_pair(t,raw,norm,kt,self.cats)
            self.assertEqual(v["comparison"]["matched_original_day_pairs"],1)
    def test_process_mutations(self):
        for field,val in (("exit_code",True),("status","WALL_WATCHDOG"),("exe_sha256_after","c"*64),("job_assigned_before_resume",False),("pid",0),("stdout_sha256","0"*64),("argv",[])):
            a=self.fixture();a[6][field]=val
            with self.subTest(field=field),self.assertRaises(ValueError):verify_fixture_pair(*a)
    def test_receipt_and_stream_mutations(self):
        for field,val in (("rows",2),("source_sha256","0"*64),("first_target_day","0"),("verified_comparisons_completed",1)):
            a=self.fixture();a[4][field]=val
            with self.subTest(field=field),self.assertRaises(ValueError):verify_fixture_pair(*a)
        for bad in (b"\r",b"\n\n",b"\0\n"):
            a=self.fixture();a[3]=a[3][:-1]+bad;a[6]["stdout_sha256"]=sha(a[3]);a[6]["stdout_bytes"]=len(a[3])
            with self.subTest(bad=bad),self.assertRaises(ValueError):verify_fixture_pair(*a)
    def test_semantic_mismatch_even_with_rehashed_stream(self):
        a=self.fixture();a[3]=a[3].replace(b"\t21\n",b"\t22\n");a[6]["stdout_sha256"]=sha(a[3]);a[6]["stdout_bytes"]=len(a[3])
        v=verify_fixture_pair(*a);self.assertTrue(v["result"]["comparison"]["halt_new_dispatch"])
        self.assertEqual(v["result"]["comparison"]["first_mismatch"]["first_different_field"],"day_in_month")
    def test_hold(self):
        with self.assertRaises(PermissionError):require_native_admission()
    def test_duplicate_json(self):
        with self.assertRaises(ValueError):strict_json(b'{"x":1,"x":2}')
if __name__=="__main__":unittest.main(verbosity=2)
