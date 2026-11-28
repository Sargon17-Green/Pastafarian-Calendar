"""Transactional receipt quarantine. Only QA fixtures; never imports native credit.
Retains exact raw bytes and replay inputs in one atomic record. No launch interface.
Separate database from v276 synthetic coverage ledger and any future native ledger.
"""
import base64, json, os, sqlite3
from pathlib import Path
from evidence_gate import canonical,sha,strict_json,verify_fixture_pair,require,load_archive,ARCHIVE_SHA
SCHEMA="SOAK_V279_QUARANTINE/1"
def pack(x):
    if type(x) is bytes:return {"$bytes":base64.b64encode(x).decode("ascii")}
    if type(x) is list:return [pack(v) for v in x]
    if type(x) is dict:
        require("$bytes" not in x,"reserved encoding key")
        return {k:pack(v) for k,v in x.items()}
    return x
def unpack(x):
    if type(x) is dict:
        if "$bytes" in x:
            require(set(x)=={"$bytes"},"invalid bytes encoding")
            return base64.b64decode(x["$bytes"],validate=True)
        return {k:unpack(v) for k,v in x.items()}
    if type(x) is list:return [unpack(v) for v in x]
    return x

class Quarantine:
    def __init__(self,path,archive,source):
        _,self.cats,_=load_archive(archive)
        require(source["native_admission"] is False and source["kotlin_inputs"]==64 and source["catalog_sha256"]==sha(canonical(self.cats)),"source lock invalid")
        self.plan=canonical({"schema":SCHEMA,"archive_sha":ARCHIVE_SHA,"source_lock":source,"mode":"QA_FIXTURE_ONLY","native_dispatch":False})
        self.db=sqlite3.connect(path,isolation_level=None,timeout=2)
        try:
            self.db.execute("PRAGMA journal_mode=WAL");self.db.execute("PRAGMA synchronous=FULL")
            self.db.executescript("""CREATE TABLE IF NOT EXISTS plan(id INTEGER PRIMARY KEY CHECK(id=1),payload BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS pairs(t INTEGER PRIMARY KEY,payload BLOB NOT NULL,receipt BLOB NOT NULL,digest TEXT NOT NULL);""")
            self.db.execute("BEGIN IMMEDIATE")
            prior=self.db.execute("SELECT payload FROM plan WHERE id=1").fetchone()
            if prior is None:
                require(self.db.execute("SELECT COUNT(*) FROM pairs").fetchone()[0]==0,"orphan records")
                self.db.execute("INSERT INTO plan VALUES(1,?)",(self.plan,))
            else:require(prior==(self.plan,),"immutable quarantine plan changed")
            self.db.execute("COMMIT")
        except BaseException:self.db.close();raise
    def __enter__(self):return self
    def __exit__(self,*args):self.db.close()
    def _check(self):
        require(self.db.execute("SELECT payload FROM plan WHERE id=1").fetchone()==(self.plan,),"plan changed")
    def _receipt(self,inputs):
        require(type(inputs) is list and len(inputs)==12,"unexpected replay inputs")
        v=verify_fixture_pair(*inputs,self.cats)
        require(v["evidence_class"]=="QA_FIXTURE_NOT_NEW_NATIVE" and v["native_date_calls"]==v["admitted_engines"]==v["whole_year_credit"]==0 and v["STOP_NEW_NATIVE_SOAK_DISPATCH"] is True,"quarantine scope changed")
        return canonical(v)
    def _audit(self):
        self._check()
        n=0;incident=None
        for t,payload,receipt,digest in self.db.execute("SELECT t,payload,receipt,digest FROM pairs ORDER BY t"):
            require(incident is None,"record exists after first mismatch")
            require(sha(payload+receipt)==digest,"stored evidence changed")
            inputs=unpack(strict_json(payload))
            require(canonical(pack(inputs))==payload and inputs[0]==t,"noncanonical replay inputs")
            require(self._receipt(inputs)==receipt,"stored receipt cannot be reproduced")
            v=strict_json(receipt)["result"]["comparison"]
            if v["halt_new_dispatch"]:incident=v["first_mismatch"]
            n+=1
        return {"quarantined_pairs":n,"first_fixture_mismatch":incident,"native_date_calls":0,"whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    def audit(self):
        require(self.db.execute("PRAGMA integrity_check").fetchone()==("ok",),"SQLite integrity failure")
        self.db.execute("BEGIN")
        try:v=self._audit();self.db.execute("COMMIT");return v
        except BaseException:self.db.execute("ROLLBACK");raise
    def append_fixture(self,inputs,*,crash=None):
        # Input includes exact raw streams, synthetic process receipts and plan;
        # original catalogs are always loaded from immutable archive, not input.
        receipt=self._receipt(inputs);payload=canonical(pack(inputs));t=inputs[0]
        require(len(payload)<=4*1024**2,"oversized fixture")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            state=self._audit()
            prior=self.db.execute("SELECT payload,receipt,digest FROM pairs WHERE t=?",(t,)).fetchone()
            if prior is not None:
                require(prior==(payload,receipt,sha(payload+receipt)),"conflicting replay")
                self.db.execute("COMMIT");return "ALREADY_QUARANTINED"
            require(state["first_fixture_mismatch"] is None,"fixture halted")
            last=self.db.execute("SELECT MAX(t) FROM pairs").fetchone()[0]
            require(last is None or t==last+1,"fixture target not next ordered day")
            self.db.execute("INSERT INTO pairs VALUES(?,?,?,?)",(t,payload,receipt,sha(payload+receipt)))
            if crash=="before_commit":os._exit(73)
            self.db.execute("COMMIT")
        except BaseException:self.db.execute("ROLLBACK");raise
        if crash=="after_commit":os._exit(74)
        return "QUARANTINED"
