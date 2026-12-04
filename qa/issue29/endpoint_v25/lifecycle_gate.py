from pathlib import Path
import hashlib,json,os,re,signal,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import contract,run_one,selftest
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    e=P/'evidence'
    f=P.parent/'endpoint_v19/fixtures.json'
    need(sha(f)=='563e1ddc146a18798dca1b5726d153ad38ea8182dfb397356ebf437638bb43e0','max fixtures')
    h=P.parent/'endpoint_v18/fixtures.json'
    need(sha(h)=='42c138d5f21949cb540deb2ed0663949c7429d8615db937ba2b08dd21158b211','historical fixtures')
    m={x['id']:x for x in json.loads(f.read_bytes())}
    a,b=m['max_seed_1'],m['max_seed_2']
    history=[x for x in json.loads(h.read_bytes()) if x['kind']=='historical']
    need(len(history)==6 and a['lengths']==b['lengths']==[123]*46+[120],'geometry')
    exact=e/'endpoint_driver'; life=e/'lifecycle_driver'
    pin='8223172480e397acf64088e1dfd617443321b4b55d32eadb59aa3ce35d10801a'
    need(sha(exact)==pin and sha(life)!=pin,'binary identity')
    selftest()
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    reuse=dict(id='candidate_reuse',lengths=a['lengths'],count=a['count'],checks=[x['checks'][0] for _ in range(3) for x in (a,b)])
    i,o=contract(reuse); run_one(exact,[],i,o,e/'candidate_reuse',175)
    # Four maximum and two historical scopes; three injected faults before recovery.
    cases=[(a,47),(history[1],0),(b,24),(history[0],0),(a,1),(b,0)]
    inputs=[]; outputs=[]
    csv=lambda a:','.join(map(str,a))
    for k,(c,fault) in enumerate(cases,1):
        x=c['checks'][0]
        inputs += [csv(c['lengths']),str(fault),csv(x['word']),x['rank']]
        if fault: outputs += ['FAULT '+str(fault)]
        outputs += ['C '+c['count'],'R '+x['rank'],'U '+csv(x['word']),'FINALIZED '+str(k)]
    outputs += ['LIFECYCLE_PASS 6']
    i=('\n'.join(inputs)+'\n').encode();o=('\n'.join(outputs)+'\n').encode()
    os.chdir(e)
    run_one(life,[],i,o,e/'lifecycle',175)
    samples={}
    for line in (e/'lifecycle_rss.txt').read_text().splitlines():
        m=re.fullmatch(r'(START|(?:AFTER_FAULT|BUILT|RELEASED) [1-6]) (VmRSS|VmHWM):\s+(\d+) kB',line)
        need(m is not None,'invalid RSS sample')
        tag,key,n=m.groups()
        d=samples.setdefault(tag,{})
        need(key not in d,'duplicate sample');d[key]=int(n)
    tags={'START'}|{f'{k} {i}' for k in ('BUILT','RELEASED') for i in range(1,7)}|{f'AFTER_FAULT {i}' for i in (1,3,5)}
    need(set(samples)==tags and all(set(x)=={'VmRSS','VmHWM'} and 0<x['VmRSS']<=x['VmHWM']<=1048576 for x in samples.values()),'RSS receipt scope')
    (e/'lifecycle_samples.json').write_text(json.dumps(samples,indent=2)+'\n')
    need(sha(exact)==pin,'accepted executable changed')
    print('TWO_BUFFER_REUSE_LIFECYCLE_PASS reuse_pairs=6 cycles=6 faults=3 F=0',flush=True)
if __name__=='__main__': main()
