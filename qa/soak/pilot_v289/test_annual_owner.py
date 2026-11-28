import unittest,tempfile
from pathlib import Path
import test_attempt_recovery as fixture
from annual_owner import *
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):fixture.Tests.setUpClass()
    def setUp(self):
        self.f=fixture.Tests();self.f.setUp()
    def tearDown(self):self.f.tearDown()
    def request(self,s,c,work,hist=[]):
        return build_request(s,c,work,self.f.lock,self.f.paths,self.f.hashes,
          {"REF-41":"c"*64,"PROD-KT-CY":"d"*64},hist,"e"*32,{k:"f"*64 for k in ("owner","backend","audit","step","runtime_probe")})
    def test_native_hold_both_ends_before_io(self):
        with self.assertRaises(PermissionError):controller_step(None,None,None,None)
        with self.assertRaises(PermissionError):native_worker(None)
        with self.assertRaises(PermissionError):commit_completed(None,None,None,None,None,None,None,None,None)
    def test_request_binds_order_history_and_runtime(self):
        with self.f.open() as s:
            c=s.pending_jobs()[0];work=self.f.root/"attempts"/c.engine_id/str(c.ordinal)
            a=self.request(s,c,work);b=self.request(s,c,work,[1.0])
            self.assertNotEqual(sha(canonical(a)),sha(canonical(b)))
            self.assertEqual(a["plan_sha"],s.plan_sha);self.assertEqual(a["chunk"],c.__dict__)
            with self.assertRaises(ValueError):self.request(s,c,work,[1.0]*41)
    def test_exact_done_link_and_tamper(self):
        with self.f.open() as s:
            c=s.pending_jobs()[0];work=self.f.attempt(s,c,commit=False)
            req=self.request(s,c,work)
            i={"pid":1,"creation_filetime":2,"nonce":req["nonce"],"request_sha256":sha(canonical(req))}
            for n in ("owner.json","GO.json"):(work/n).write_bytes(canonical(i))
            d={"schema":VERSION,"request_sha256":sha(canonical(req)),"owner":i,"status":"EXITED",
               "members":{n:file_sha(work/n) for n in members(c.engine_id,False)}}
            (work/"DONE.json").write_bytes(canonical(d))
            v=checked_completed(s,c,work,req,self.f.lock,self.f.cats,self.f.paths,self.f.hashes,[])
            self.assertEqual(v["status"],"COMPLETE_UNCOMMITTED_NO_RELAUNCH")
            (work/"stdout.bin").write_bytes(b"changed")
            with self.assertRaises(ValueError):verify_done(req,work)
            self.assertEqual(s.progress()["committed_chunks"],0)
    def test_go_and_nonce_binding(self):
        with self.f.open() as s:
            c=s.pending_jobs()[0];req=self.request(s,c,self.f.root)
            i={"pid":1,"creation_filetime":2,"nonce":req["nonce"],"request_sha256":sha(canonical(req))}
            bind_identity(req,i);i["nonce"]="0"*32
            with self.assertRaises(ValueError):bind_identity(req,i)
if __name__=="__main__":unittest.main(verbosity=2)
