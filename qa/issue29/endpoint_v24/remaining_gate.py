from pathlib import Path
import hashlib,json,signal,sys,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import contract,run_one,selftest
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name,pin):
    p=P.parent/name
    require(sha(p)==pin,'fixture pin '+name)
    return json.loads(p.read_bytes())
def main():
    hist=load('endpoint_v18/fixtures.json','42c138d5f21949cb540deb2ed0663949c7429d8615db937ba2b08dd21158b211')
    hist=[c for c in hist if c['kind']=='historical']
    m=load('endpoint_v19/fixtures.json','563e1ddc146a18798dca1b5726d153ad38ea8182dfb397356ebf437638bb43e0')
    m=[c for c in m if c['id'] not in ('max_first','max_seed_1')]
    f=load('endpoint_v21/fixtures.json','4fca5fd6beeae5934e435d91a7756ed7d73b3e24c2b85b312bd582fad608819c')
    m.extend(dict(id=x['id'],lengths=f['lengths'],count=f['count'],checks=[{'rank':x['rank'],'word':x['word']}]) for x in f['cases'])
    require(len(hist)==6 and sum(sum(c['lengths']) for c in hist)==27191,'historical scope')
    require([c['id'] for c in m]==['max_last','max_mid','max_seed_2','low_2','high_2','low_3','high_3','first_block_last','next_block_first'],'maximum scope')
    require(len({c['checks'][0]['rank'] for c in m})==9 and all(c['lengths']==[123]*46+[120] and len(c['checks'])==1 and len(c['checks'][0]['word'])==5778 for c in m),'maximum geometry')
    selftest()
    e=P/'evidence'; binary=e/'endpoint_driver'
    require(sha(binary)=='8223172480e397acf64088e1dfd617443321b4b55d32eadb59aa3ce35d10801a','candidate binary pin')
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    deadline=time.monotonic()+2705
    for c in hist+m:
        left=deadline-time.monotonic()-5
        require(left>0,'phase deadline')
        i,o=contract(c)
        run_one(binary,[],i,o,e/c['id'],min(175,left))
    require(sha(binary)=='8223172480e397acf64088e1dfd617443321b4b55d32eadb59aa3ce35d10801a','binary changed')
    print('TWO_BUFFER_REMAINING_REGRESSION_PASS historical=6 maximum=9 symbols=79193 F=0',flush=True)
if __name__=='__main__': main()
