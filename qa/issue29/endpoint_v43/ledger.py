"""V43 offline evidence ingestion only. No calendar execution or live child adoption.
Trust root: exact previously independently audited V42 archive, V41 approved scope.
SQLite FULL synchronous transactions on local filesystem; no claim about power-loss hardware.
"""
import hashlib,json,sqlite3,zipfile,re,os,io
from pathlib import Path
from wire_host import Request,validate,sha
ARCHIVE='a4b0dc1888c5c54d818bbb4e9c01429066f3ca48b6f85d701d14d45ff4c6c1d2'
SCOPE='fa7aa56ce3cd88c332c2c50da7bf44cc1d8174c0b00c850f1ef1752718f19d48'
SCHEMA='V43_OFFLINE_RECEIPT_LEDGER/1'
def require(x,m):
    if not x: raise ValueError(m)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def catalog(raw):
    groups=re.findall(r'\b(?:Cutlets|Months)\s*:\s*constant\s+\w+\s*:=\s*\((.*?)\);',raw.decode('utf-8'),re.S)
    a=[{int(i):v for i,v in re.findall(r'(\d+)\s*=>\s*To_Unbounded_Wide_Wide_String\s*\("([^"]+)"\)',g)} for g in groups]
    require(len(a)==2 and set(a[0])==set(range(1,18)) and set(a[1])==set(range(1,48)),'CATALOG');return a
class Ledger:
    def __init__(self,db,archive):
        self.archive=Path(archive);self.archive_bytes=self.archive.read_bytes();require(sha(self.archive_bytes)==ARCHIVE,'ARCHIVE_PIN')
        with zipfile.ZipFile(io.BytesIO(self.archive_bytes)) as z:
            require(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'ZIP')
            self.scope=json.loads(z.read('scope.json'));require(sha(z.read('scope.json'))==SCOPE,'SCOPE_PIN')
            self.cut,self.month=catalog(z.read('catalog-fixture.ads'));require([self.cut,self.month]==catalog(z.read('catalog.adb')),'CATALOG_MATCH')
            self.verdict=json.loads(z.read('verdict.json'));require(self.verdict['attempted']==self.verdict['matched']==4,'V42_VERDICT')
            self.ids=[v['request_id'] for v in self.verdict['cases']]
        self.db=sqlite3.connect(db,isolation_level=None,timeout=5)
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA synchronous=FULL');self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS accepted(seq INTEGER PRIMARY KEY CHECK(seq BETWEEN 1 AND 4), request_id TEXT NOT NULL UNIQUE, logical_key TEXT NOT NULL UNIQUE, evidence_sha TEXT NOT NULL, fields TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS failure(id INTEGER PRIMARY KEY CHECK(id=1), detail TEXT NOT NULL);''')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            identity={'schema':SCHEMA,'archive':ARCHIVE,'scope':SCOPE,'source':self.scope['source_commit'],'binary':self.scope['linux_binary_sha256']}
            existing=dict(self.db.execute('SELECT k,v FROM meta'))
            if not existing:self.db.executemany('INSERT INTO meta VALUES (?,?)',identity.items())
            else:require(existing==identity,'LEDGER_IDENTITY_MISMATCH')
            self.db.commit()
        except BaseException:self.db.rollback();self.db.close();raise
    def close(self):self.db.close()
    def status(self):
        return {'accepted':self.db.execute('SELECT count(*) FROM accepted').fetchone()[0],'halt':self.db.execute('SELECT detail FROM failure').fetchone(),'annual_credit':0}
    def read_evidence(self,seq):
        require(type(seq) is int and 1<=seq<=4,'SEQ_SCOPE');rid=self.ids[seq-1]
        with zipfile.ZipFile(io.BytesIO(self.archive_bytes)) as z:
            return {k:z.read(rid+'/'+k) for k in ('request.json','receipt.json','process.json','time.txt','wire.raw','stdout','stderr')}
    def _validated(self,seq,e):
        exact=self.read_evidence(seq);require(e==exact,'ARCHIVED_BYTES_MISMATCH')
        row=self.scope['cases'][seq-1];r=json.loads(e['request.json']);rec=json.loads(e['receipt.json']);rid=self.ids[seq-1];bh=self.scope['linux_binary_sha256'];src=self.scope['source_commit']
        req=Request(rid,row['c'],row['t'],src,bh,tuple(row['expected']))
        require(r=={'request_id':rid,'c':req.c,'t':req.t,'expected':list(req.expected),'source_commit':src,'binary_sha256':bh,'reference_raw_sha256':row['reference_raw_sha256']},'REQUEST_BINDING')
        fields=validate(req,rec,e['wire.raw'],e['stdout'],e['stderr'],self.cut,self.month,set())
        evidence_hash=sha(canonical({k:sha(v) for k,v in e.items()}));logical=sha(canonical([src,bh,req.c,req.t]));return rid,logical,evidence_hash,json.dumps(fields,separators=(',',':'))
    def admit(self,seq,e,*,fault=None):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if self.db.execute('SELECT 1 FROM failure').fetchone():raise RuntimeError('HALTED')
            try:
                vals=self._validated(seq,e)
                old=self.db.execute('SELECT request_id,logical_key,evidence_sha,fields FROM accepted WHERE seq=?',(seq,)).fetchone()
                if old is not None:
                    require(old==vals,'DUPLICATE_CONFLICT');self.db.commit();return 'ALREADY_ACCEPTED'
                require(seq==1+self.db.execute('SELECT count(*) FROM accepted').fetchone()[0],'OUT_OF_ORDER')
            except (ValueError,KeyError,TypeError) as exc:
                self.db.execute('INSERT INTO failure VALUES(1,?)',(str(exc),));self.db.commit();return 'REJECTED_HALT'
            self.db.execute('INSERT INTO accepted VALUES(?,?,?,?,?)',(seq,*vals))
            if fault=='before_commit':os._exit(73)
            self.db.commit()
            if fault=='after_commit':os._exit(74)
            return 'ACCEPTED'
        except BaseException:
            if self.db.in_transaction:self.db.rollback()
            raise
