from pathlib import Path
import hashlib,json,signal,sys,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import contract,run_one,selftest
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    e=P/'evidence'
    fixture=P.parent/'endpoint_v19/fixtures.json'
    require(sha(fixture)=='563e1ddc146a18798dca1b5726d153ad38ea8182dfb397356ebf437638bb43e0','fixture pin')
    cases={x['id']:x for x in json.loads(fixture.read_bytes())}
    new=e/'endpoint_driver'; old=e/'baseline_driver'
    require(sha(old)=='cd2fb1e6e3e21795bcb93182d58a259caec02b6c914be05a13c0d0d1830483b1','baseline pin')
    require(sha(new)!=sha(old),'candidate must differ')
    selftest()
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    deadline=time.monotonic()+740
    # Candidate must succeed before comparator rerun. One worker at a time.
    for case in ('max_first','max_seed_1'):
        i,o=contract(cases[case])
        for variant,binary in [('candidate',new),('baseline',old)]:
            left=deadline-time.monotonic()-5
            require(left>0,'phase deadline')
            run_one(binary,[],i,o,e/(case+'_'+variant),min(175,left))
    require(sha(old)=='cd2fb1e6e3e21795bcb93182d58a259caec02b6c914be05a13c0d0d1830483b1','baseline changed')
    print('PAIRED_BENCH_PASS 2 cases 4 processes F=0',flush=True)
if __name__=='__main__': main()
