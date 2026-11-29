import os,tempfile,unittest,sys
from pathlib import Path
from evidence_gate import load_archive,source_lock,canonical,sha,C,YEAR,YEAR_FIRST,YEAR_LAST,BOUNDARY_SHA
from named_annual_step import SCHEMA,make_plan,decode,CrashStore
from named_attempt_recovery import audit_attempt,expected_command
from named_annual_owner import build_request,controller_step,native_worker,commit_completed,current_code_hashes
from native_execution_receipt_v038 import make_receipt,verify_receipt
from year_validator import YearCase,parse_line
from annual_step import robust_slow_threshold

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=Path(os.environ["V278_ARCHIVE"])
        _,cls.cats,cls.orig=load_archive(cls.archive)
        cls.lock=source_lock(*(os.environ[k] for k in ("V278_ARCHIVE","V278_PYROOT","V278_KTROOT","V278_ADAPTER","V278_JAR")))
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.paths={
          "archive":str(Path(os.environ["V278_ARCHIVE"]).resolve()),
          "pyroot":str(Path(os.environ["V278_PYROOT"]).resolve()),
          "ktroot":str(Path(os.environ["V278_KTROOT"]).resolve()),
          "adapter":str(Path(os.environ["V278_ADAPTER"]).resolve()),
          "jar":str(Path(os.environ["V278_JAR"]).resolve()),
          "python":str(Path(sys.executable).resolve()),
          "java":str(Path(os.environ["JAVA_EXE"]).resolve()),
          "python_home":str(Path(sys.prefix).resolve()),
          "java_home":str(Path(os.environ["JAVA_EXE"]).resolve().parent.parent),
          "transport_jar":str(Path(os.environ["V296_TRANSPORT_JAR"]).resolve()),
          "renderer_jar":str(Path(os.environ["V295_RENDERER_JAR"]).resolve()),
          "transport_source":str(Path(os.environ["V296_TRANSPORT_SOURCE"]).resolve()),
          "renderer_source":str(Path(os.environ["V295_RENDERER_SOURCE"]).resolve())}
        self.hashes={"REF-41":"a"*64,"PROD-KT-CY":"b"*64}
        self.closures={"REF-41":"c"*64,"PROD-KT-CY":"d"*64}
        self.plan=make_plan(self.lock,self.cats,self.hashes["REF-41"])
    def tearDown(self):self.tmp.cleanup()
    def target(self,i):
        row=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[i]
        return int(row[:-1].decode("ascii").split("\t")[1])
    def named_raw(self,i):
        numeric=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[i]
        f=numeric[:-1].decode("ascii").split("\t")
        return numeric[:-1]+b"\t"+self.cats["cutlets"][int(f[3])-1]["kotlin_catalog"].encode("utf-8")+b"\t"+self.cats["months"][int(f[5])-1]["kotlin_catalog"].encode("utf-8")+b"\n"
    def test_historical_named_rows_and_v038_receipts(self):
        baseline=self.orig["REF-41/native-normalized.jsonl"].splitlines(keepends=True)
        rows=self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)
        self.assertEqual(len(rows),2)
        case=YearCase(C,YEAR,str(YEAR_FIRST),str(YEAR_LAST),BOUNDARY_SHA)
        for i in range(2):
            t=self.target(i);raw=self.named_raw(i);norm=decode("PROD-KT-CY",t,raw,None,None,self.cats)
            a=parse_line(norm.decode("utf-8"),i+1,case,t)
            b=parse_line(baseline[i].decode("utf-8"),i+1,case,t)
            self.assertEqual(a.normalized,b.normalized)
            self.assertEqual(a.raw_names,(self.cats["cutlets"][int(rows[i][:-1].decode("ascii").split("\t")[3])-1]["kotlin_catalog"],
                self.cats["months"][int(rows[i][:-1].decode("ascii").split("\t")[5])-1]["kotlin_catalog"]))
            ordinal=t-YEAR_FIRST;psha=sha(canonical(self.plan))
            args=(self.plan,psha,"PROD-KT-CY",YEAR,str(t),str(t),ordinal,norm,raw)
            receipt=make_receipt(*args)
            self.assertEqual(verify_receipt(*args,receipt),receipt)
            legacy=rows[i]
            with self.assertRaises(ValueError):verify_receipt(*args[:-1],legacy,receipt)
    def test_ten_malformed_or_legacy_rows_rejected(self):
        raw=self.named_raw(0)
        bad=[self.orig["PROD-KT-CY/os-stdout.tsv"].splitlines(keepends=True)[0],
          raw.replace(b"sgorpion",b"efydd"),raw.replace(b"y drws caeedig",b"ffynnon"),
          raw.replace(b"sgorpion",b"\xff"),raw.replace(b"\n",b"\r\n"),raw[:-1],
          raw+raw,raw[:-1]+b"\textra\n",raw.replace(b"-15055672",b"-15055673"),
          raw.replace(b"\t10\t",b"\t010\t")]
        for item in bad:
            with self.subTest(item=item[:50]):
                with self.assertRaises((ValueError,UnicodeError)):decode("PROD-KT-CY",self.target(0),item,None,None,self.cats)
    def test_named_plan_command_and_request_are_pinned(self):
        with CrashStore(self.root/"annual",self.plan) as store:
            ordinal=self.target(0)-YEAR_FIRST
            chunk=next(x for x in store.expected_chunks("PROD-KT-CY",YEAR) if x.ordinal==ordinal)
            work=self.root/"attempts"/"PROD-KT-CY"/str(chunk.ordinal)
            cmd=expected_command(chunk,work,self.paths)
            self.assertEqual(cmd["argv"][-1],"pastafari.NamedDateTransport")
            cp=cmd["argv"][cmd["argv"].index("-cp")+1]
            self.assertEqual(cp,os.pathsep.join((self.paths["transport_jar"],self.paths["renderer_jar"],self.paths["jar"])))
            self.assertEqual(cmd["stdin"],f"{C}\t{chunk.first_day}\n".encode("ascii"))
            code={k:"f"*64 for k in ("owner","backend","audit","step","runtime_probe","transport_source","renderer_source")}
            req=build_request(store,chunk,work,self.lock,self.paths,self.hashes,self.closures,[],"e"*32,code)
            self.assertEqual(req["scope"],"NATIVE_DISABLED")
            self.assertEqual(req["argv"],cmd["argv"])
            self.assertEqual(req["plan_sha"],store.plan_sha)
            self.assertEqual(set(req["code_hashes"]),set(code))
        legacy=__import__("annual_step").make_plan(self.lock,self.cats,self.hashes["REF-41"])
        self.assertNotEqual(legacy["engines"][1]["name_map_sha256"],self.plan["engines"][1]["name_map_sha256"])
    def test_recovery_audit_accepts_named_tsv9_without_relaunch(self):
        with CrashStore(self.root/"annual",self.plan) as store:
            t=self.target(0);ordinal=t-YEAR_FIRST
            chunk=next(x for x in store.expected_chunks("PROD-KT-CY",YEAR) if x.ordinal==ordinal)
            work=self.root/"attempts"/"PROD-KT-CY"/str(chunk.ordinal);work.mkdir(parents=True)
            cmd=expected_command(chunk,work,self.paths);raw=self.named_raw(0);stdout=raw;stderr=b""
            manifest={"schema":SCHEMA,"plan_sha":store.plan_sha,"chunk":chunk.__dict__,"argv":cmd["argv"],
              "stdin_sha":sha(cmd["stdin"]),"source_lock":self.lock,"runtime_hashes":self.hashes}
            (work/"attempt.json").write_bytes(canonical(manifest));(work/"stdin.bin").write_bytes(cmd["stdin"])
            (work/"stdout.bin").write_bytes(stdout);(work/"stderr.bin").write_bytes(stderr)
            job={"flags":0x2308,"active_limit":1,"cpu_rate":500,"job_commit_cap":1024**3,"process_commit_cap":1024**3}
            r={"schema":"SOAK_V282_WINDOWS_PROCESS/1","argv":cmd["argv"],"stdin_sha256":sha(cmd["stdin"]),
              "exe_sha256_before":self.hashes["PROD-KT-CY"],"exe_sha256_after":self.hashes["PROD-KT-CY"],
              "status":"EXITED","exit_code":0,"job_assigned_before_resume":True,"resumed":True,
              "cleanup_exit_confirmed":True,"pid":123,"creation_filetime":456,"wall_limit_seconds":None,
              "killed_for_slowness":False,"comparable_history_count":0,"slow_threshold_seconds":robust_slow_threshold([]),
              "slow_in_flight":False,"elapsed_seconds":1.0,"job_readback":job,"cpu_rate":500,"memory_bytes":1024**3,
              "available_ram_at_launch_bytes":2*1024**3,"free_disk_at_launch_bytes":10*1024**3,
              "output_poll_limit_bytes":1024**2,"stdout_bytes":len(stdout),"stdout_sha256":sha(stdout),
              "stderr_bytes":0,"stderr_sha256":sha(stderr)}
            rb=canonical(r);(work/"process.json").write_bytes(rb)
            ident={"schema":"SOAK_V282_SUSPENDED_IDENTITY/1","pid":123,"creation_filetime":456,
              "exe_sha256":self.hashes["PROD-KT-CY"],"stdin_sha256":sha(cmd["stdin"]),"argv":cmd["argv"],
              "job_readback":job,"native_admission":False}
            (work/"identity.json").write_bytes(canonical(ident))
            result=audit_attempt(store,chunk,work,self.lock,self.cats,self.paths,self.hashes,[])
            self.assertEqual(result["status"],"COMPLETE_UNCOMMITTED_NO_RELAUNCH")
            self.assertEqual(result["validated"]["raw_sha"],sha(raw))
            self.assertEqual(result["validated"]["plan_sha"],store.plan_sha)
            self.assertEqual(store.progress()["committed_chunks"],0)
    def test_owner_and_worker_holds_precede_all_io(self):
        with self.assertRaises(PermissionError):controller_step(None,None,None,None)
        with self.assertRaises(PermissionError):native_worker(None)
        with self.assertRaises(PermissionError):commit_completed(None,None,None,None,None,None,None,None,None)
    def test_code_hash_inventory_includes_both_protocol_sources(self):
        h=current_code_hashes()
        self.assertEqual(set(h),{"owner","backend","audit","step","runtime_probe","transport_source","renderer_source"})
        self.assertTrue(all(len(x)==64 for x in h.values()))
if __name__=="__main__":unittest.main(verbosity=2)
