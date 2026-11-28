"""Pilot-only paired checkpoint prototype. No converter launch. Zero official credit.

The historical v050 comparator is reused, not rewritten. The plan is pinned to
year 5000; a single ordered pair is the transaction/dispatch unit. The backend
here accepts ONLY explicitly synthetic QA data; no native admission API exists.
"""
import hashlib
import json
import os
import sqlite3
from pathlib import Path
from original_bounded_chunk_gate_v050 import (
    verify_bounded_original_chunk, C, YEAR, YEAR_FIRST, YEAR_LAST, BOUNDARY_SHA,
)
SCHEMA="SOAK_V276_PAIRED_LEDGER/1"
BOUNDARY_MODEL="b96870f4c48c4a58f42e1c4a18e4fce2b21b7509c461bc60720f1f09accd2199"
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(d): return json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf8")
class Halted(RuntimeError): pass

class Ledger:
    def __init__(self, path, cutlets, months):
        self.path=Path(path)
        self.cutlets=dict(cutlets); self.months=dict(months)
        self.plan=canonical({"schema":SCHEMA,"mode":"SYNTHETIC_QA_ONLY","c":C,"year":YEAR,
            "first":YEAR_FIRST,"last":YEAR_LAST,"boundary_sha":BOUNDARY_SHA,
            "boundary_model_sha":BOUNDARY_MODEL,"cutlets":self.cutlets,"months":self.months,
            "dispatch_unit":1,"native_allowed":False})
        self.db=sqlite3.connect(self.path, isolation_level=None, timeout=2)
        try:
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("PRAGMA foreign_keys=ON")
            self.db.executescript("""
              CREATE TABLE IF NOT EXISTS plan (singleton INTEGER PRIMARY KEY CHECK(singleton=1), bytes BLOB NOT NULL, sha TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS attempts (t INTEGER PRIMARY KEY, state TEXT NOT NULL CHECK(state IN ('PENDING','MATCH','HALT')));
              CREATE TABLE IF NOT EXISTS evidence (t INTEGER PRIMARY KEY REFERENCES attempts(t), pyraw BLOB NOT NULL, pynorm BLOB NOT NULL, kt BLOB NOT NULL, receipt BLOB NOT NULL, digest TEXT NOT NULL);
            """)
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT bytes,sha FROM plan WHERE singleton=1").fetchone()
            if row is None:
                if self.db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]:
                    raise ValueError("missing immutable plan")
                self.db.execute("INSERT INTO plan VALUES(1,?,?)",(self.plan,sha(self.plan)))
            elif row!=(self.plan,sha(self.plan)):
                raise ValueError("immutable plan changed")
            self.db.execute("COMMIT")
        except BaseException:
            self.db.close(); raise
    def close(self): self.db.close()
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
    def _validate_plan(self):
        if self.db.execute("SELECT bytes,sha FROM plan WHERE singleton=1").fetchone()!=(self.plan,sha(self.plan)):
            raise ValueError("immutable plan damaged")
    def _compare(self,t,raw,norm,kt):
        v=verify_bounded_original_chunk(python_original_raw=raw,
            python_original_normalized=norm,kotlin_original_stdout=kt,
            calculation_day=C,year=YEAR,first_target_day=str(t),last_target_day=str(t),
            boundary_evidence_sha256=BOUNDARY_SHA,frozen_python_cutlets=self.cutlets,
            frozen_python_months=self.months)
        v.pop("kotlin_index_only_normalized_jsonl")
        return v
    def _receipt(self,t,raw,norm,kt,v):
        return canonical({"schema":SCHEMA,"evidence_class":"SYNTHETIC_QA_ONLY",
          "plan_sha":sha(self.plan),"t":t,"raw_sha":sha(raw),"normalized_sha":sha(norm),
          "kotlin_stdout_sha":sha(kt),"comparison":v,"native_calls":0,"whole_year_credit":0})
    def audit(self):
        self._validate_plan()
        if self.db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
            raise ValueError("SQLite integrity check failed")
        if self.db.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise ValueError("orphan evidence")
        n=0; pending=None; halt=None
        rows=self.db.execute("SELECT a.t,a.state,e.pyraw,e.pynorm,e.kt,e.receipt,e.digest FROM attempts a LEFT JOIN evidence e ON a.t=e.t ORDER BY a.t")
        for t,state,raw,norm,kt,receipt,digest in rows:
            if t!=YEAR_FIRST+n or pending is not None or halt is not None or t>YEAR_LAST:
                raise ValueError("noncontiguous records or work after stop")
            if state=="PENDING":
                if any(x is not None for x in (raw,norm,kt,receipt,digest)):
                    raise ValueError("pending has committed payload")
                pending=t; continue
            if any(x is None for x in (raw,norm,kt,receipt,digest)):
                raise ValueError("missing paired evidence")
            v=self._compare(t,raw,norm,kt)
            if receipt!=self._receipt(t,raw,norm,kt,v) or digest!=sha(receipt):
                raise ValueError("paired receipt or payload changed")
            if state!=("HALT" if v["halt_new_dispatch"] else "MATCH"):
                raise ValueError("state contradicts evidence")
            if state=="HALT": halt=v["first_mismatch"]; continue
            n+=1
        return {"matched_synthetic_pairs":n,"pending":pending,"first_mismatch":halt,
                "next_target":None if pending is not None or halt is not None or n==YEAR_LAST-YEAR_FIRST+1 else YEAR_FIRST+n,
                "synthetic_year_coverage_complete":n==YEAR_LAST-YEAR_FIRST+1 and halt is None and pending is None,
                "native_calls":0,"whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    def reserve(self,t):
        # Atomic single-owner claim. No converter starts in this prototype.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._validate_plan()
            count,last=self.db.execute("SELECT COUNT(*),MAX(t) FROM attempts").fetchone()
            if self.db.execute("SELECT 1 FROM attempts WHERE state!='MATCH' LIMIT 1").fetchone():
                raise Halted("unresolved attempt or first difference; no next dispatch")
            if type(t) is not int or t!=YEAR_FIRST+count or t>YEAR_LAST or (count and last!=t-1):
                raise ValueError("invalid next target")
            self.db.execute("INSERT INTO attempts VALUES(?,'PENDING')",(t,))
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK"); raise
    def complete_synthetic(self,t,raw,norm,kt,*,crash=None):
        # Only tests supply these bytes; no native assertions are accepted.
        v=self._compare(t,raw,norm,kt); receipt=self._receipt(t,raw,norm,kt,v)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._validate_plan()
            if self.db.execute("SELECT state FROM attempts WHERE t=?",(t,)).fetchone()!=("PENDING",):
                raise Halted("attempt not pending; refusing overwrite")
            self.db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?)",(t,raw,norm,kt,receipt,sha(receipt)))
            state="HALT" if v["halt_new_dispatch"] else "MATCH"
            self.db.execute("UPDATE attempts SET state=? WHERE t=?",(state,t))
            if crash=="before_commit": os._exit(73)
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK"); raise
        if crash=="after_commit": os._exit(74)
        return v
