from pathlib import Path
import hashlib,json,signal,time,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import contract,run_one,selftest
def require(x,msg):
    if not x: raise RuntimeError(msg)
def main():
    raw=(P/'fixtures.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest()=='4fca5fd6beeae5934e435d91a7756ed7d73b3e24c2b85b312bd582fad608819c','fixture pin')
    f=json.loads(raw)
    require(f['lengths']==[123]*46+[120] and f['rank_base']==1,'geometry')
    cases=f['cases']
    require([x['id'] for x in cases]==['low_2','high_2','low_3','high_3','first_block_last','next_block_first'],'case ids')
    require(all(len(x['word'])==5778 for x in cases) and len({x['rank'] for x in cases})==6,'words and ranks')
    sys.set_int_max_str_digits(0)
    C=int(f['count']); r=[int(x['rank']) for x in cases]
    require(r[:4]==[2,C-1,3,C-2] and 3<r[4]<C-2 and r[5]==r[4]+1,'rank relations')
    selftest()
    e=P/'evidence'; binary=e/'endpoint_driver'
    require(hashlib.sha256(binary.read_bytes()).hexdigest()=='cd2fb1e6e3e21795bcb93182d58a259caec02b6c914be05a13c0d0d1830483b1','binary')
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    deadline=time.monotonic()+1120
    for x in cases:
        left=deadline-time.monotonic()-5
        require(left>0,'phase deadline')
        c=dict(id=x['id'],lengths=f['lengths'],count=f['count'],checks=[{'rank':x['rank'],'word':x['word']}])
        i,o=contract(c)
        run_one(binary,[],i,o,e/x['id'],min(175,left))
    print('MAXIMUM_SIX_REMAINING_PASS cases=6 symbols=34668 F=0',flush=True)
if __name__=='__main__': main()
