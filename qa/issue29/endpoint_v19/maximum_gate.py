from pathlib import Path
import hashlib,json,signal,time,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import contract,run_one,selftest
def require(x,msg):
    if not x: raise RuntimeError(msg)
def main():
    raw=(P/'fixtures.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest()=='563e1ddc146a18798dca1b5726d153ad38ea8182dfb397356ebf437638bb43e0','fixture pin')
    cases=json.loads(raw)
    require([x['id'] for x in cases]==['max_first','max_last','max_mid','max_seed_1','max_seed_2'],'case ids')
    require(all(x['lengths']==[123]*46+[120] and len(x['checks'])==1 and len(x['checks'][0]['word'])==5778 for x in cases),'geometry')
    require(len({x['checks'][0]['rank'] for x in cases})==5,'distinct ranks')
    selftest()
    e=P/'evidence'; binary=e/'endpoint_driver'
    require(hashlib.sha256(binary.read_bytes()).hexdigest()=='cd2fb1e6e3e21795bcb93182d58a259caec02b6c914be05a13c0d0d1830483b1','binary')
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    deadline=time.monotonic()+1120
    def run(c):
        left=deadline-time.monotonic()-5
        require(left>0,'phase deadline')
        i,o=contract(c)
        run_one(binary,[],i,o,e/c['id'],min(175,left))
    for c in cases: run(c)
    print('MAXIMUM_FIVE_RANKS_PASS cases=5 symbols=28890',flush=True)
    # Same Build / same process, six alternating interior rank/unrank pairs.
    repeat=dict(id='max_reuse_6pairs',kind='maximum',lengths=cases[0]['lengths'],count=cases[0]['count'],checks=[cases[i]['checks'][0] for _ in range(3) for i in (3,4)])
    run(repeat)
    print('MAXIMUM_REUSE_PASS pairs=6 cycles=3 F=0',flush=True)
if __name__=='__main__': main()
