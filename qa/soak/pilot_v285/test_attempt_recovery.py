import os,tempfile,unittest
from pathlib import Path
from annual_step import *
from attempt_recovery import audit_year,expected_command
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"]);_,cls.cats,cls.orig=load_archive(cls.archive)
        cls.lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.paths={x:self.root/x for x in ("python","java","adapter","pyroot","jar")}
        self.hashes={"REF-41":"a"*64,"PROD-KT-CY":"b"*64}
        # Isolated miniature QA store, historical rows and fabricated lifecycle receipts.
        self.plan=make_plan(self.lock,self.cats,self.hashes["REF-41"])
        self.plan["years"][0].update(first_target_day="-15055672",last_target_day="-15055671")
    def tearDown(self):self.tmp.cleanup()
    def open(self):return CrashStore(self.root/"annual",self.plan)
    def audit(self,s):return audit_year(s,self.root,self.lock,self.cats,self.paths,self.hashes)
    def attempt(self,s,chunk,*,commit=True,incomplete=False):
        e=chunk.engine_id;t=int(chunk.first_day);idx=t+15055672
        work=self.root/"attempts"/e/str(chunk.ordinal);work.mkdir(parents=True)
        cmd=expected_command(chunk,work,self.paths)
        def put(n,v):(work/n).write_bytes(canonical(v))
        put("attempt.json",{"schema":SCHEMA,"plan_sha":s.plan_sha,"chunk":chunk.__dict__,"argv":cmd["argv"],
            "stdin_sha":sha(cmd["stdin"]),"source_lock":self.lock,"runtime_hashes":self.hashes})
        (work/"stdin.bin").write_bytes(cmd["stdin"])
        if incomplete:return work
        h=self.hashes[e]
        raw=self.orig["REF-41/native-raw.jsonl"].splitlines(keepends=True)[idx] if e=="REF-41" else self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[idx]
        norm=self.orig["REF-41/native-normalized.jsonl"].splitlines(keepends=True)[idx] if e=="REF-41" else None
        stdout=b"synthetic transport log\n" if e=="REF-41" else raw
        (work/"stdout.bin").write_bytes(stdout);(work/"stderr.bin").write_bytes(b"")
        tr=None
        if e=="REF-41":
            tr={"status":"NATIVE_TRANSPORT_OUTPUT_COMPLETE_NOT_COMPARED","engine":e,"source_commit":PY_COMMIT,
              "source_sha256":PY_SHA,"calculation_day":C,"first_target_day":str(t),"last_target_day":str(t),"rows":1,
              "raw_stream_sha256":sha(raw),"normalized_stream_sha256":sha(norm),"boundary_evidence_sha256":BOUNDARY_SHA,"verified_comparisons_completed":0}
            (work/"native-raw.jsonl").write_bytes(raw);(work/"native-normalized.jsonl").write_bytes(norm);put("transport-receipt.json",tr)
        j={"flags":0x2308,"active_limit":1,"cpu_rate":500,"job_commit_cap":1024**3,"process_commit_cap":1024**3}
        r={"schema":"SOAK_V282_WINDOWS_PROCESS/1","argv":cmd["argv"],"stdin_sha256":sha(cmd["stdin"]),
          "exe_sha256_before":h,"exe_sha256_after":h,"status":"EXITED","exit_code":0,"job_assigned_before_resume":True,"resumed":True,
          "cleanup_exit_confirmed":True,"pid":123+idx,"creation_filetime":42+idx,"wall_limit_seconds":None,"killed_for_slowness":False,
          "comparable_history_count":0,"slow_threshold_seconds":300,"slow_in_flight":False,"elapsed_seconds":float(idx+1),
          "job_readback":j,"cpu_rate":500,"memory_bytes":1024**3,"available_ram_at_launch_bytes":2*1024**3,
          "free_disk_at_launch_bytes":10*1024**3,"output_poll_limit_bytes":1024**2,"stdout_bytes":len(stdout),
          "stdout_sha256":sha(stdout),"stderr_bytes":0,"stderr_sha256":sha(b"")}
        put("process.json",r);put("identity.json",{"schema":"SOAK_V282_SUSPENDED_IDENTITY/1","pid":r["pid"],"creation_filetime":r["creation_filetime"],
          "exe_sha256":h,"stdin_sha256":sha(cmd["stdin"]),"argv":cmd["argv"],"job_readback":j,"native_admission":False})
        norm=decode(e,t,raw,norm,tr,self.cats)
        put("validated.json",{"schema":SCHEMA,"raw_sha":sha(raw),"normalized_sha":sha(norm),"process_receipt_sha":sha((work/"process.json").read_bytes()),"plan_sha":s.plan_sha})
        if commit:commit_checked(s,chunk,raw,norm)
        return work
    def test_complete_replay_and_history(self):
        with self.open() as s:
            for _ in range(4):self.attempt(s,s.pending_jobs()[0])
        with self.open() as s:
            r=self.audit(s);self.assertEqual(r["verified_committed_attempts"],4);self.assertEqual(r["completed_durations"],{"REF-41":[1.0,2.0],"PROD-KT-CY":[1.0,2.0]})
            self.assertEqual(r["whole_year_credit"],0)
    def test_unfinished_never_relaunch(self):
        with self.open() as s:
            self.attempt(s,s.pending_jobs()[0],commit=False,incomplete=True)
            self.assertEqual(self.audit(s)["unresolved"]["status"],"UNRESOLVED_ATTEMPT_NO_RELAUNCH")
    def test_complete_uncommitted_not_counted(self):
        with self.open() as s:
            self.attempt(s,s.pending_jobs()[0],commit=False)
            r=self.audit(s);self.assertEqual(r["verified_committed_attempts"],0)
            self.assertEqual(r["unresolved"]["status"],"COMPLETE_UNCOMMITTED_NO_RELAUNCH")
    def test_tamper_rejected(self):
        with self.open() as s:
            work=self.attempt(s,s.pending_jobs()[0]);(work/"stdout.bin").write_bytes(b"changed\n")
            with self.assertRaises(ValueError):self.audit(s)
    def test_missing_attempt_rejected(self):
        with self.open() as s:
            work=self.attempt(s,s.pending_jobs()[0]);work.rename(work.with_name("lost"))
            with self.assertRaises(ValueError):self.audit(s)
    def test_order_gap_rejected(self):
        with self.open() as s:
            self.attempt(s,s.pending_jobs()[1],commit=False)
            with self.assertRaises(ValueError):self.audit(s)
if __name__=="__main__":unittest.main(verbosity=2)
