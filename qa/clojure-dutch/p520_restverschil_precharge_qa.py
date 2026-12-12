"""Geisoleerd QA-model; geen productie-ingang of Native-bewijs."""
import hashlib,json,re,sys,zipfile
from functools import lru_cache
from time import monotonic
import p520_restverschil_qa as model

class Weigering(Exception):
    def __init__(self,positie,groep,geboekt,extra,tellingen):
        self.rapport=dict(positie=positie,groep=groep,geboekt=geboekt,extra=extra,vereist=geboekt+extra,tellingen=tellingen)

def eis(ok):
    if not ok: raise ValueError('Ongeldig bewijs of invoer')

def proef(p,r,doel,cap,T,tel):
    eis(0<len(p)<=47 and all(type(x) is int and x>0 for x in p))
    eis(type(cap) is int and 0<=cap<=5000000)
    eis(type(doel) is int and 1<=doel<=sum(p))
    eis(type(T) is int and type(r) is int and 1<=r<=T)
    state=dict(model.moves((tuple(p),0,0)))[1]; prefix=[1]
    billed=A=N=calls=0
    def vooraf(groep,extra):
        nonlocal billed
        eis(extra>0)
        if billed+extra>cap: raise Weigering(len(prefix)+1,groep,billed,extra,calls)
        billed+=extra
    while len(prefix)<doel:
        c,o,z=state; legal=list(model.moves(state))
        active=[(i,s) for i,s in legal if i<=o]; new=[(i,s) for i,s in legal if i==o+1]
        eis(len(new)<=1 and len(active)+len(new)==len(legal))
        if active: vooraf('ACTIVE',1+(len(c)-o)*sum(c)); A+=1
        for i,s in active:
            calls+=1; b=tel(s); eis(type(b) is int and 0<b<=T)
            if r<=b: state,T=s,b; break
            r-=b; T-=b
        else:
            eis(len(new)==1); vooraf('NEW_REST_V1',1); eis(1<=r<=T)
            N+=1; i,state=new[0]
        eis(1<=r<=T); prefix.append(i)
    return dict(prefix=prefix,kosten=billed,actief=A,nieuw=N,tellingen=calls)

def geweigerd(f,soort):
    try: f()
    except soort as exc: return exc
    raise AssertionError('Onterecht resultaat')

def sha(b): return hashlib.sha256(b).hexdigest()
def digest(seq): return sha(','.join(map(str,seq)).encode())

def klein():
    woorden=gevallen=grenzen=0
    for p in [(2,2),(2,3),(3,2),(2,2,2),(2,3,2),(3,2,2),(2,2,2,2),(4,4),(4,4,4)]:
        w=model.brute(p); woorden+=len(w)
        @lru_cache(None)
        def tel(s): return sum(tel(ch) for _,ch in model.moves(s)) if sum(s[0]) else 1
        eis(tel((p,0,0))==len(w))
        for r,woord in enumerate(w,1):
            for d in range(1,len(woord)+1):
                x=proef(p,r,d,5000000,len(w),tel)
                eis(tuple(x['prefix'])==woord[:d]); gevallen+=1
                eis(proef(p,r,d,x['kosten'],len(w),tel)==x)
                if x['kosten']:
                    f=geweigerd(lambda:proef(p,r,d,x['kosten']-1,len(w),tel),Weigering)
                    eis(f.rapport['vereist']==x['kosten']); grenzen+=1
    def verboden(_): raise AssertionError('Telling na weigering')
    f=geweigerd(lambda:proef((2,2),1,2,0,2,verboden),Weigering)
    eis(f.rapport['tellingen']==0 and f.rapport['groep']=='ACTIVE')
    # NEW moet ook voor de keuze vooraf geboekt worden: ACTIVE kost 4.
    f=geweigerd(lambda:proef((2,2),2,2,4,2,lambda _:1),Weigering)
    eis(f.rapport==dict(positie=2,groep='NEW_REST_V1',geboekt=4,extra=1,vereist=5,tellingen=1))
    for f in [lambda:proef((2,2),0,2,10,2,verboden),lambda:proef((2,2),3,2,10,2,verboden),lambda:proef((2,2),1,2,10,0,verboden),lambda:proef((2,2),1,2,10,2,lambda _:0),lambda:proef((2,2),1,2,10,2,lambda _:3),lambda:proef((2,2),2,2,10,2,lambda _:1.5),lambda:proef((2,2),1,2,5000001,2,verboden)]:
        geweigerd(f,ValueError)
    print(json.dumps(dict(woorden=woorden,gevallen=gevallen,grensparen=grenzen,foutinjecties=9),sort_keys=True),flush=True)

def canoniek(historisch,recent):
    with open(historisch,'rb') as f: raw=f.read()
    eis(sha(raw)=='d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d')
    with zipfile.ZipFile(historisch) as z:
        eis(z.testzip() is None and len(z.namelist())==3)
        data=z.read('discovery24_canonical_dp_input.json'); oracle=z.read('discovery24_p520_v2_oracle.edn')
    eis(sha(data)=='3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a')
    eis(sha(oracle)=='b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47')
    d=json.loads(data); p,r,t=tuple(d['profile']),int(d['weaving_rank']),int(d['weaving_total'])
    eis(d['project_id']=='PC-BRANCH-CLOJURE-DUTCH' and len(p)==33 and sum(p)==3569)
    eis(digest(p)=='98310189ef3a442f6bfb35a632a736efbf5e5d4ba3ff78572740428238b5f9ff')
    eis(sha(str(r).encode())=='a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4')
    with open(recent,'rb') as f: eis(sha(f.read())=='674917681be13dbbf8c21835806134ce25898f55f8c65388773bbac29c288db5')
    with zipfile.ZipFile(recent) as z:
        eis(z.testzip() is None and len(z.namelist())==11)
        manifest=z.read('SHA256SUMS').decode().splitlines(); eis(len(manifest)==10)
        for regel in manifest:
            h,naam=regel.split('  ./'); eis(sha(z.read(naam))==h)
        eis(z.read('historisch.zip')==raw and z.read('oracle.edn')==oracle)
        invoer=z.read('oracle-input.edn').decode(); resultaat=z.read('resultaat.edn').decode()
    eis(tuple(map(int,re.search(r':profile \[([^]]+)\]',invoer)[1].split()))==p)
    eis(int(re.search(r':total "(\d+)"',invoer)[1])==t)
    eis(int(re.search(r':rank "(\d+)"',invoer)[1])==r)
    velden=lambda sleutel:list(map(int,re.findall(r'\d+',re.search(r':'+sleutel+r' \[([^]]+)\]',resultaat)[1])))
    eis(velden('expected')==velden('actual')==[5000,7,17,27,18])
    for cap in (3455694,3455693):
        model.count.cache_clear(); model.tail.cache_clear(); model.writes=0; begin=monotonic()
        eis(model.count((p,0,0))==t)
        if cap==3455694:
            x=proef(p,r,520,cap,t,model.count); prefix=x.pop('prefix')
            eis(digest(prefix)=='65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b')
            eis(prefix[-1]==10 and prefix.count(10)==18)
            eis((x['kosten'],x['actief'],x['nieuw'])==(3455694,519,32))
            x.update(prefix_sha256=digest(prefix),maand_id=10,dag_in_maand=18,historische_vijfvelden=velden('expected'))
        else:
            x=geweigerd(lambda:proef(p,r,520,cap,t,model.count),Weigering).rapport
            eis(x['vereist']==3455694 and x['positie']==520 and x['groep']=='ACTIVE')
        x.update(plafond=cap,dp_schrijfacties=model.writes,tijd_s=round(monotonic()-begin,3)); print(json.dumps(x,sort_keys=True),flush=True)

if __name__=='__main__':
    klein(); canoniek(sys.argv[1],sys.argv[2])
