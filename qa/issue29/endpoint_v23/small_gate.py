from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
P=Path(__file__).resolve().parent
E=P/'evidence'
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def compositions(n):
    if n==0:
        yield ()
        return
    for k in range(2,n+1):
        for tail in compositions(n-k): yield (k,)+tail
def words(l):
    counts=list(l); m=len(l); w=[]; n=sum(l)
    def dfs():
        if len(w)==n:
            first=[w.index(i) for i in range(1,m+1)]
            last=[n-1-w[::-1].index(i) for i in range(1,m+1)]
            if first==sorted(first) and last==sorted(last): yield tuple(w)
            return
        for i in range(m):
            if counts[i]:
                counts[i]-=1; w.append(i+1)
                yield from dfs()
                w.pop(); counts[i]+=1
    yield from dfs()
def freeze():
    cases=[]
    for n in range(2,11):
        for l in compositions(n):
            w=list(words(l)); require(w==sorted(set(w)) and bool(w),'small order')
            cases.append(dict(id=f'small_{len(cases)+1:03d}',kind='small',lengths=l,count=str(len(w)),checks=[dict(rank=str(i),word=word) for i,word in enumerate(w,1)]))
    b=(json.dumps(cases,separators=(',',':'))+'\n').encode()
    require(len(cases)==88 and sum(len(c['checks']) for c in cases)==3442,'totals')
    require(hashlib.sha256(b).hexdigest()=='38a57cde9f4ba141f604fa22ac87377a6f02793280a1cf3ff02b8ffa896b2f68','V16 small freeze SHA')
    (E/'small_fixtures.json').write_bytes(b)
    return cases
def csv(a): return ','.join(map(str,a))
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def run(name,args,inp,exp,deadline):
    folder=E/name; folder.mkdir()
    (folder/'input.txt').write_bytes(inp); (folder/'expected.txt').write_bytes(exp)
    status='NOT_ACCEPTED'; code=None; start=time.monotonic()
    try:
        remain=deadline-time.monotonic()-5
        require(remain>0,'phase timeout')
        with (folder/'input.txt').open('rb') as fi,(folder/'stdout.txt').open('wb') as fo,(folder/'stderr.txt').open('wb') as fe:
            child=subprocess.Popen(['/usr/bin/time','-f','wall=%e rss_kib=%M exit=%x','-o',str(folder/'resource.txt'),str(E/'endpoint_driver'),*args],stdin=fi,stdout=fo,stderr=fe,start_new_session=True,preexec_fn=limits)
            try: code=child.wait(timeout=min(15,remain))
            except BaseException:
                try: os.killpg(child.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                try: child.wait(timeout=5)
                except subprocess.TimeoutExpired: pass
                try: os.killpg(child.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                code=child.wait()
                raise
        require(code==0 and (folder/'stderr.txt').read_bytes()==b'' and (folder/'stdout.txt').read_bytes()==exp,'raw bytes / exit / stderr mismatch '+name)
        status='PASS'
    finally:
        (folder/'receipt.json').write_text(json.dumps({'case':name,'status':status,'exit':code,'wall_s':time.monotonic()-start},sort_keys=True)+'\n')
    print(name,status,flush=True)
def main():
    cases=freeze()
    if sys.argv[1:]==['--freeze-only']: return
    require(not sys.argv[1:],'unexpected args')
    deadline=time.monotonic()+240
    def interrupted(signum,frame): raise InterruptedError(str(signum))
    signal.signal(signal.SIGTERM,interrupted)
    run('api_selftest',['--selftest'],b'',b'SELFTEST_PASS 22\n',deadline)
    for c in cases:
        inp=[csv(c['lengths'])]; exp=['C '+c['count']]
        for x in c['checks']:
            inp+=['R '+csv(x['word']),'U '+x['rank']]
            exp+=['R '+x['rank'],'U '+csv(x['word'])]
        run(c['id'],[],('\n'.join(inp)+'\n').encode(),('\n'.join(exp)+'\n').encode(),deadline)
    print('ADA_COMPONENT_SMALL_PASS families=88 rank=3442 unrank=3442 api=22 F=0',flush=True)
if __name__=='__main__': main()
