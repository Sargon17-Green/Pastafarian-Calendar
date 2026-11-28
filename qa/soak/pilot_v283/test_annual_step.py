import os,unittest,tempfile
from pathlib import Path
from annual_step import *
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"])
        _,cls.cats,cls.orig=load_archive(cls.archive)
        cls.lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
    def test_exact_full_plan_no_admission(self):
        p=make_plan(self.lock,self.cats,"a"*64)
        self.assertEqual(p["years"][0]["boundary_evidence_sha256"],MODEL_SHA)
        self.assertEqual(int(p["years"][0]["last_target_day"])-int(p["years"][0]["first_target_day"])+1,4244)
        with tempfile.TemporaryDirectory() as d:
            with CrashStore(Path(d),p) as store:
                a=store.pending_jobs()
                self.assertEqual(len(a),4244);self.assertTrue(all(x.engine_id=="REF-41" for x in a))
                self.assertEqual(a[0].first_day,str(YEAR_FIRST));self.assertEqual(a[-1].last_day,str(YEAR_LAST))
                self.assertEqual(store.progress()["original_native_full_year_soak_passes_certified"],0)
        with self.assertRaises(PermissionError):run_next(root=None,archive=None,pyroot=None,ktroot=None,adapter=None,jar=None,python=None,java=None,runtime_hashes=None)
    def test_existing_store_real_sequential_gate_and_first_mismatch(self):
        # QA-only two-day miniature plan uses real historical raw rows, never the full plan.
        p=make_plan(self.lock,self.cats,"a"*64);p["years"][0].update(first_target_day="-15055672",last_target_day="-15055671")
        raw=self.orig["REF-41/native-raw.jsonl"].splitlines(keepends=True)
        norm=self.orig["REF-41/native-normalized.jsonl"].splitlines(keepends=True)
        kt=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)
        with tempfile.TemporaryDirectory() as d:
            with CrashStore(Path(d),p) as s:
                candidate=s._chunk("PROD-KT-CY",YEAR,0)
                with self.assertRaises(ValueError):commit_checked(s,candidate,kt[0],decode("PROD-KT-CY",-15055672,kt[0],None,None,self.cats))
                for i in range(2):
                    c=s.pending_jobs()[0];self.assertEqual(c.engine_id,"REF-41");commit_checked(s,c,raw[i],norm[i])
                c=s.pending_jobs()[0];self.assertEqual(c.engine_id,"PROD-KT-CY")
                fields=kt[0][:-1].split(b"\t");fields[-1]=str(int(fields[-1])+1).encode()
                bad=b"\t".join(fields)+b"\n"
                commit_checked(s,c,bad,decode(c.engine_id,-15055672,bad,None,None,self.cats))
                self.assertIsNotNone(s.incident());self.assertEqual(s.progress()["verified_comparisons_completed"],0)
            with CrashStore(Path(d),p) as s:
                self.assertIsNotNone(s.verify_and_recover()["incident"])
                with self.assertRaises(RuntimeError):s.pending_jobs()
    def test_exact_kotlin_raw_lf_only(self):
        t=-15055672;raw=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[0]
        row=strict_json(decode("PROD-KT-CY",t,raw,None,None,self.cats))
        self.assertEqual(row["source_raw_sha256"],sha(raw));self.assertEqual(row["month_name_raw"],str(row["month_index"]))
        with self.assertRaises(ValueError):decode("PROD-KT-CY",t,raw[:-1]+b"\r\n",None,None,self.cats)
        cmd=command_for(t,"PROD-KT-CY",*[Path.cwd()/x for x in ("python","java","adapter","src","jar","py","kt")])
        self.assertEqual(cmd["argv"][1],"-Dline.separator=\n")
    def test_v282_gate_rejects_elapsed_kill(self):
        out=b"x\n";h="a"*64
        r={"schema":"SOAK_V282_WINDOWS_PROCESS/1","argv":["test"],"stdin_sha256":sha(b""),"exe_sha256_before":h,"exe_sha256_after":h,
          "status":"EXITED","exit_code":0,"job_assigned_before_resume":True,"resumed":True,"cleanup_exit_confirmed":True,
          "pid":123,"creation_filetime":42,"wall_limit_seconds":None,"killed_for_slowness":False,"comparable_history_count":5,
          "slow_threshold_seconds":30,"slow_in_flight":True,"elapsed_seconds":32,
          "job_readback":{"flags":0x2308,"active_limit":1,"cpu_rate":500,"job_commit_cap":1024**3,"process_commit_cap":1024**3},
          "cpu_rate":500,"memory_bytes":1024**3,"available_ram_at_launch_bytes":2*1024**3,"free_disk_at_launch_bytes":10*1024**3,
          "output_poll_limit_bytes":1024**2,"stdout_bytes":len(out),"stdout_sha256":sha(out),"stderr_bytes":0,"stderr_sha256":sha(b"")}
        process_gate_v282(r,["test"],b"",out,b"",h,[1]*5)
        r["wall_limit_seconds"]=600
        with self.assertRaises(ValueError):process_gate_v282(r,["test"],b"",out,b"",h,[1]*5)
if __name__=="__main__":unittest.main(verbosity=2)
