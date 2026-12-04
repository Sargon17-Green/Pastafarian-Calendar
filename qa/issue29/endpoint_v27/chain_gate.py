from pathlib import Path
import hashlib,itertools,json,signal,sys,time
P=Path(__file__).resolve().parent;E=P/'evidence'
sys.path.insert(0,str(P.parent/'endpoint_v18'))
from verify_v16 import run_one,selftest
sys.set_int_max_str_digits(0)
M=2**127-1
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def load(path,pin):
    raw=path.read_bytes();need(sha(raw)==pin,'fixture pin '+str(path));return json.loads(raw)
def csv(a): return ','.join(map(str,a))
def cases():
    h=load(P.parent/'endpoint_v18/fixtures.json','42c138d5f21949cb540deb2ed0663949c7429d8615db937ba2b08dd21158b211')
    hist={c['id']:c for c in h if c['kind']=='historical'}
    m={c['id']:c for c in load(P.parent/'endpoint_v19/fixtures.json','563e1ddc146a18798dca1b5726d153ad38ea8182dfb397356ebf437638bb43e0')}
    seeds=[["-15055671_5000","106458209471735273212934705135928382248",-1],["-15055672_5000","19224290024586118661453840252031267859",1],["-15055671_4999","34364908905715329794479742926389597534",-1],["-15055671_5001","15831238024173522926035336358572308398",1],["-15055670_5000","55151486352955353937150201435620153530",-1],["-15055629_5000","105593005685599543377642829423042619577",-1]]
    need(set(hist)=={x[0] for x in seeds},'historical scope')
    result=[]
    def add(c,first,step):
        x=c['checks'][0]; count=int(c['count']);r=int(x['rank']);first=int(first)
        need(1<=first<=M and step in (-1,1) and 1<=r<=count,'bounds')
        # Independently evaluate the closed expression of the unchanged cyclic picker.
        k=1;space=M
        while space<count: k+=1;space*=M
        wide=1+sum(((first-1+step*j)%M)*M**j for j in range(k))
        lim=space//count*count; rejected=wide>lim
        value=(1 if step==1 else lim) if rejected else wide
        need((value-1)%count+1==r,'frozen rank mismatch')
        w=x['word'];need(len(w)==sum(c['lengths']) and all(w.count(i)==n for i,n in enumerate(c['lengths'],1)),'word multiplicities')
        result.append((c['id'],(csv(c['lengths'])+'\n'+str(first)+'\n'+str(step)+'\n').encode(),('C '+str(count)+'\nR '+str(r)+'\nU '+csv(w)+'\n').encode(),len(w),rejected,k))
    for name,first,step in seeds: add(hist[name],first,step)
    add(m['max_last'],247,-1)
    add(m['max_first'],170141183460469231731687303715884105480,1)
    # Exhaustive tiny two-month oracle; direct enumeration, not D or H.
    w=sorted(set(itertools.permutations([1]*4+[2]*4)))
    w=[x for x in w if x.index(1)<x.index(2) and x[::-1].index(2)<x[::-1].index(1)]
    need(len(w)==20 and M%20!=0,'short controls')
    for name,first,step,r in [('short_accept',5,1,5),('short_reject_up',M,1,1),('short_reject_down',M,-1,20)]:
        add(dict(id=name,lengths=[4,4],count='20',checks=[dict(rank=str(r),word=w[r-1])]),first,step)
    need(len(result)==11 and sum(x[3] for x in result)==38771,'case scope')
    need([x[4] for x in result]==[False]*6+[True,True,False,True,True],'rejection scope')
    return result
def main():
    cs=cases()
    frozen=E/'frozen'
    meta=[dict(id=n,input_sha256=sha(i),expected_sha256=sha(o),symbols=l,initial_rejected=r,places=k) for n,i,o,l,r,k in cs]
    receipt=(json.dumps(meta,indent=2)+'\n').encode()
    if sys.argv[1:]==['--freeze']:
        frozen.mkdir()
        for n,i,o,*_ in cs:
            (frozen/(n+'.input')).write_bytes(i);(frozen/(n+'.expected')).write_bytes(o)
        (frozen/'cases.json').write_bytes(receipt)
        print('COUPLED_FIXTURES_FROZEN cases=11 symbols=38771');return
    need(sys.argv[1:]==['--run'],'args')
    need((frozen/'cases.json').read_bytes()==receipt,'freeze receipt')
    selftest()
    binary=(E/'chain_driver').resolve()
    def interrupted(sig,frame): raise InterruptedError(str(sig))
    signal.signal(signal.SIGTERM,interrupted)
    deadline=time.monotonic()+1985
    for n,i,o,*_ in cs:
        need((frozen/(n+'.input')).read_bytes()==i and (frozen/(n+'.expected')).read_bytes()==o,'freeze drift')
        left=deadline-time.monotonic()-5;need(left>0,'phase deadline')
        run_one(binary,[],i,o,E/n,min(175,left))
    print('V27_COUPLED_NATIVE_PASS cases=11 symbols=38771 F=0',flush=True)
if __name__=='__main__':main()
