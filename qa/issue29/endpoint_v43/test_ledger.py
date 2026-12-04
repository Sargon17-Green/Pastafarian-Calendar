"""Tests use existing V42 archived bytes only. Child processes are Python fault injectors, never F."""
import sys,tempfile,subprocess,json,sqlite3,concurrent.futures
from pathlib import Path
from ledger import Ledger
HERE=Path(__file__).resolve().parent
A=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent/'V42-native.zip'
if len(sys.argv)>2 and sys.argv[2]=='child':
    l=Ledger(sys.argv[3],A);l.admit(int(sys.argv[4]),l.read_evidence(int(sys.argv[4])),fault=sys.argv[5]);raise SystemExit(99)
results=[]
def check(name,fn):fn();results.append({'test':name,'status':'PASS'})
with tempfile.TemporaryDirectory() as tmp:
    T=Path(tmp)
    def new(name):return Ledger(T/(name+'.sqlite'),A)
    def serial():
        l=new('serial')
        for i in range(1,5):assert l.admit(i,l.read_evidence(i))=='ACCEPTED'
        assert l.status()=={'accepted':4,'halt':None,'annual_credit':0};l.close()
        l=new('serial')
        for i in range(1,5):assert l.admit(i,l.read_evidence(i))=='ALREADY_ACCEPTED'
        assert l.status()['accepted']==4;l.close()
    check('four real archived receipts; restart and replay no double count',serial)
    def crash(which,code,count):
        db=T/(which+'.sqlite');l=Ledger(db,A);assert l.admit(1,l.read_evidence(1))=='ACCEPTED';l.close()
        p=subprocess.run([sys.executable,'-B',str(__file__),str(A),'child',str(db),'2',which],timeout=10);assert p.returncode==code
        l=Ledger(db,A);assert l.status()['accepted']==count;assert l.admit(2,l.read_evidence(2))==('ACCEPTED' if count==1 else 'ALREADY_ACCEPTED');assert l.status()['accepted']==2
        assert l.admit(3,l.read_evidence(3))=='ACCEPTED';assert l.admit(4,l.read_evidence(4))=='ACCEPTED';assert l.status()['accepted']==4;l.close()
    check('hard process exit before commit rolls back; resume only receipt ingestion',lambda:crash('before_commit',73,1))
    check('hard process exit after commit retains count; replay idempotent',lambda:crash('after_commit',74,2))
    def halt(name,seq,mut):
        l=new(name);assert l.admit(1,l.read_evidence(1))=='ACCEPTED';e=l.read_evidence(2 if seq==2 else 1);mut(e);assert l.admit(seq,e)=='REJECTED_HALT';l.close()
        l=new(name);assert l.status()['accepted']==1 and l.status()['halt'] is not None
        try:l.admit(2,l.read_evidence(2));raise AssertionError('halt bypass')
        except RuntimeError as e:assert str(e)=='HALTED'
        assert l.status()['accepted']==1;l.close()
    for k in ('request.json','receipt.json','process.json','time.txt','wire.raw','stdout','stderr'):
        check('tampered '+k+' durable halt',lambda k=k:halt('tamper-'+k,2,lambda e:e.__setitem__(k,e[k]+b'!')))
    check('conflicting duplicate durable halt',lambda:halt('duplicate',1,lambda e:e.__setitem__('wire.raw',e['wire.raw'][:-1])))
    def order():
        l=new('order');assert l.admit(3,l.read_evidence(3))=='REJECTED_HALT';l.close();l=new('order');assert l.status()['accepted']==0 and l.status()['halt'];l.close()
    check('out of order receipt fails closed',order)
    def wrong_archive():
        p=T/'bad.zip';p.write_bytes(A.read_bytes()+b'!')
        try:Ledger(T/'bad.sqlite',p);raise AssertionError('bad archive admitted')
        except ValueError as e:assert str(e)=='ARCHIVE_PIN'
    check('incorrect archive rejected before ledger open',wrong_archive)
    def archive_snapshot():
        p=T/'mutable.zip';p.write_bytes(A.read_bytes());l=Ledger(T/'snapshot.sqlite',p);e=l.read_evidence(1);p.write_bytes(b'changed after verification');assert l.admit(1,e)=='ACCEPTED';l.close()
        try:Ledger(T/'snapshot.sqlite',p);raise AssertionError('reopened invalid archive')
        except ValueError as e:assert str(e)=='ARCHIVE_PIN'
    check('verified immutable in-memory archive snapshot and pin on restart',archive_snapshot)
    def identity():
        l=new('identity');l.db.execute("UPDATE meta SET v='wrong' WHERE k='source'");l.close()
        try:new('identity');raise AssertionError('wrong identity admitted')
        except ValueError as e:assert str(e)=='LEDGER_IDENTITY_MISMATCH'
    check('mismatched durable ledger identity rejected',identity)
    def race():
        l=new('race');l.close()
        def call(_):
            l=new('race');r=l.admit(1,l.read_evidence(1));l.close();return r
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:r=list(ex.map(call,range(2)))
        assert sorted(r)==['ACCEPTED','ALREADY_ACCEPTED'];l=new('race');assert l.status()['accepted']==1;l.close()
    check('two simultaneous receipt submissions exactly one counted',race)
print(json.dumps({'status':'PASS_OFFLINE_LEDGER_NO_F','tests':len(results),'results':results,'F_calls':0,'annual_credit':0},indent=2))
