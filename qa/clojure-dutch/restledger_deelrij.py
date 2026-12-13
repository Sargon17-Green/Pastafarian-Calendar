#!/usr/bin/env python3
"""Afzonderlijk reconstructiemodel; geen productie, groepsboeking of Native.
Uitvoering: python3 -S restledger_deelrij.py MAP_MET_ORIGINELE_ZIPS
"""
import hashlib, json, math, resource, sys, time, zipfile
from collections import Counter
from itertools import accumulate, product
from pathlib import Path

LIMIET = 100000
PIN = {
    520: (15427597263, 'd20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d', '3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a', 'b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47', '65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b', 85722, 10, 18),
    2122: (16382161237, '73a88f62c500343516b8adfa01ff29440b3df3f1ec409b13c69d030d2ffc803b', 'f1c61c5f3b779e3a44ac3ed4d7f062f7635b25d6519fa8e4a67adce7b870ad05', '3a7cb18d08b40ee0e1616a84731a63adee1cd18187c83a8b5a4382223bde7823', '7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243', 22470, 33, 68),
    3332: (16498357742, '7dd83af3e045ef47dba0607cad4f56de53829cb8f320de7479a1380cbf9bc3a5', 'dd4c027a3bfb830e9da981519fc0d3ccac51b61d2ae46982e68d56a2570a9705', 'f9f3c9f073de6f72600ccf935f5d05e6b1cea857e67f490dfa1b0188fb59a913', '1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37', 88866, 17, 110),
}

BLOK = {
    520: ('13a060ddfea23991be7bcc823852637d4e6ee6acc43ebce23201bad566219fe3','7a871818c3d6ce6ca8ec85af03688d9a259bb8787e6789af2cb56cd880dc731a'),
    2122: ('0b8e52bd2c0d559647f2cfc33e7ca23a3d34f61397e91a22f8281f74dba6cc7b','ae857b907d1132c8bb873cfedee73ef6e5001c5922df3eeb88848ee6608d18f2'),
    3332: ('af7fe1db8fcb419293ce680271efc58e36de9dee94c7d6440554ca0f0b8c71b9','96e9f5903b1820dc6588d7db198054ea0dbbd9e1e42618c2db5a080b62984fd6'),
}

def sha(b): return hashlib.sha256(b).hexdigest()
def hashgetal(n): return sha(str(n).encode('ascii'))
def digest(w): return sha(','.join(map(str,w)).encode('ascii'))

class Weigering(Exception): pass

def exact(x,y):
    q,r=divmod(x,y)
    if r or q<=0: raise Weigering('geen positieve exacte deling')
    return q

class Deelrij:
    def __init__(self,p,woordbits,cap=LIMIET,smal=False):
        self.p=tuple(p); self.m=len(p); self.n=sum(p)
        if not (2<=self.m<=47 and all(type(k) is int and 2<=k<=123 for k in p) and self.n<=5778): raise Weigering('profiel')
        if type(cap) is not int or not 1<=cap<=LIMIET: raise Weigering('modelcap')
        self.cap=cap; self.bits=woordbits; self.piekbits=0
        self.d=[0]+list(accumulate(k-1 for k in p[:-1]))
        self.grens=3*(self.n+1); werkbreedte=self.d[-1]+1
        self.vast=[{} for _ in range(self.m)]
        # Lage a-rand is niet uit de voorgaande rij terug te rekenen.
        # Bewaar daarnaast de volledige wortel en geometrische hoge a-randen.
        basis=self.d[1]+1+sum(self.d[j]-self.d[j-1] for j in range(2,self.m))
        vrij=self.grens-werkbreedte-basis
        if vrij<0: raise Weigering('opslag')
        kop=[0]*self.m; kop[1]=self.d[1]+1
        gewicht=sum(range(2,self.m))
        for j in range(2,self.m): kop[j]=min(self.d[j-1]+1,1 if smal else vrij*j//gewicht)
        self.vaste_plaatsen=basis+sum(kop[2:]); self.bouwplaatsen=werkbreedte+self.vaste_plaatsen
        assert self.bouwplaatsen<=self.grens
        self.bouw=0; werk=[None]*werkbreedte
        for j in range(self.m-1,0,-1):
            som=0; k=p[j]; coef=1
            for a in range(self.d[j]+1):
                h=self.d[j]-a
                if self.bouw>=cap: raise Weigering('bouwcap',self.bouw,j,h)
                if a: coef=exact(coef*(a+k-2),a)
                kind=1 if j==self.m-1 else self.vast[j+1].get(h,werk[h])
                som=self.controle(som+coef*kind)
                if h<kop[j] or (j>1 and h>self.d[j-1]): self.vast[j][h]=som
                else: werk[h]=som
                self.bouw+=1
        assert self.bouw==sum(a+1 for a in self.d[1:])
        assert sum(map(len,self.vast))==self.vaste_plaatsen
        self.totaal=self.vast[1][0]; self.beginbits=self.piekbits
        self.herstel=0; self.piekplaatsen=self.bouwplaatsen

    def controle(self,x):
        if x<=0 or x.bit_length()>self.bits: raise Weigering('woordbreedte')
        self.piekbits=max(self.piekbits,x.bit_length()); return x

    def cel(self,j,h):
        if j==self.m: return 1
        if h==self.d[j]+1: return 0
        assert 0<=h<=self.d[j]
        if h in self.vast[j]: return self.vast[j][h]
        sleutel=(j,h)
        if sleutel in self.cache: return self.cache[sleutel]
        assert j>1 and h<=self.d[j-1] and h>=self.huidig
        boven=self.cel(j-1,h); onder=self.cel(j-1,h+1)
        a=self.d[j-1]-h
        # Vooraf controleren; ook afhankelijkheden zijn afzonderlijk geboekt.
        if self.bouw+self.herstel>=self.cap:
            raise Weigering('herstelcap',self.bouw+self.herstel,j,h,self.positie)
        if self.vaste_plaatsen+len(self.cache)+1>self.grens: raise Weigering('opslag',j,h,self.positie)
        waarde=self.controle(exact(boven-onder,math.comb(a+self.p[j-1]-2,self.p[j-1]-2)))
        self.cache[sleutel]=waarde; self.herstel+=1
        self.perrij[j]+=1
        self.piekplaatsen=max(self.piekplaatsen,self.vaste_plaatsen+len(self.cache))
        return waarde

    def kies(self,rang,doel,toets=None):
        if type(rang) is not int or not 1<=rang<=self.totaal or type(doel) is not int or not 1<=doel<=self.n: raise Weigering('invoer')
        self.cache={}; self.perrij=Counter(); self.herstel=0; self.piekbits=self.beginbits; self.piekplaatsen=self.bouwplaatsen
        woord=[1]; c=[self.p[0]-1]; z=0; basis=1; totaal=self.totaal; h=0; self.huidig=0; self.positie=1
        try:
            while True:
                j=len(c); a=sum(c); self.huidig=h; self.positie=len(woord)
                assert 1<=rang<=totaal==basis*self.cel(j,h)
                if toets: toets(woord,totaal,rang)
                if len(woord)==doel: break
                self.positie=len(woord)+1
                f=self.cel(j,h+1) if a else 1
                actief=self.controle(basis*f) if a else 0
                if rang>actief:
                    assert j<self.m
                    rang-=actief; totaal-=actief; k=self.p[j]
                    basis=self.controle(basis*math.comb(a+k-2,k-2)); c.append(k-1); woord.append(j+1)
                else:
                    s=list(accumulate(c[z:])); boven=actief
                    for i in range(j-1,z-1,-1):
                        onder=exact(boven*s[i-z-1],s[i-z]-1) if i>z else 0
                        if rang>onder:
                            assert c[i]>1 or i==z
                            totaal=boven-onder; rang-=onder; basis=exact(totaal,f)
                            c[i]-=1; z+=int(c[i]==0); woord.append(i+1); h+=1
                            # h daalt nooit. Afgeleide waarden onder h zijn overbodig.
                            for sleutel in tuple(self.cache):
                                if sleutel[1]<h: del self.cache[sleutel]
                            break
                        boven=onder
                    else: raise AssertionError('geen actief blok')
        finally:
            self.cache.clear()
        return woord,totaal,rang

    def meter(self): return dict(bouw=self.bouw,herstel=self.herstel,totaal=self.bouw+self.herstel,plaatsen=self.piekplaatsen,plaatsgrens=self.grens,woordbits=self.piekbits,perrij=dict(self.perrij))

def opsomming(p):
    c=list(p); m=len(p); n=sum(p)
    def zoek(w):
        if len(w)==n:
            if all(w.index(i)<w.index(i+1) and w[::-1].index(i)>w[::-1].index(i+1) for i in range(1,m)): yield w
            return
        for i in range(m):
            if c[i]:
                c[i]-=1; yield from zoek(w+(i+1,)); c[i]+=1
    return list(zoek(()))

def uiterste(p,doel,groot):
    c=list(p); j=z=0; woord=[]
    for _ in range(doel):
        opties=[i for i in range(z,min(j+1,len(c))) if c[i]>1 or (i==z and c[i]==1)]
        i=(max if groot else min)(opties); j=max(j,i+1); c[i]-=1; z+=int(c[i]==0); woord.append(i+1)
    return woord

def klein():
    stats=Counter(); grensproef=None
    for m in (2,3,4):
        for p in product(range(2,6),repeat=m):
            if sum(p)>10: continue
            legaal=opsomming(p); rij=Deelrij(p,128,smal=True); assert rij.totaal==len(legaal)
            aantallen=Counter(); eerste={}
            for r,w in enumerate(legaal,1):
                for i in range(1,len(w)+1): aantallen[w[:i]]+=1; eerste.setdefault(w[:i],r)
            stats['profielen']+=1
            for r,w in enumerate(legaal,1):
                def toets(v,t,q):
                    v=tuple(v); assert v==w[:len(v)] and t==aantallen[v] and q==r-eerste[v]+1
                    stats['prefix_blok_rang']+=1
                v,t,q=rij.kies(r,len(w),toets); assert (tuple(v),t,q)==(w,1,1)
                stats['woorden']+=1; stats['herstelcellen']+=rij.herstel
                if rij.herstel and grensproef is None: grensproef=(p,r,rij.bouw+rij.herstel,w)
    assert grensproef is not None
    p,r,cap,w=grensproef; rij=Deelrij(p,128,cap,True); assert tuple(rij.kies(r,len(w))[0])==w and rij.bouw+rij.herstel==cap
    rij=Deelrij(p,128,cap-1,True)
    try: rij.kies(r,len(w))
    except Weigering as e: assert e.args[0]=='herstelcap' and e.args[1]==cap-1 and not rij.cache
    else: raise AssertionError('min een')
    for x,y in ((7,2),(0,2),(-2,2)):
        try: exact(x,y)
        except Weigering: stats['foutinjecties']+=1
        else: raise AssertionError('deling')
    return dict(stats,grenspaar=dict(profiel=p,rang=r,exact=cap,min_een=cap-1))

def canoniek(mapnaam,pos):
    nr,zh,ih,oh,dh,bits,maand,dag=PIN[pos]; pad=mapnaam/f'{nr}.zip'
    assert pad.stat().st_size<65536 and sha(pad.read_bytes())==zh
    with zipfile.ZipFile(pad) as z:
        assert z.testzip() is None
        invoer,=[z.read(n) for n in z.namelist() if n.endswith('input.json')]; orakel,=[z.read(n) for n in z.namelist() if n.endswith('oracle.edn')]
        assert sha(invoer)==ih and sha(orakel)==oh and dh.encode() in orakel
    d=json.loads(invoer); p=d['profile']; r=int(d['weaving_rank'])
    assert d['project_id']=='PC-BRANCH-CLOJURE-DUTCH' and d['search_budget']==128 and len(p)==d['month_count'] and int(d['target_day'])-int(d.get('open_gate_day',d.get('year_open_gate_day')))==pos
    assert hashgetal(r).encode() in orakel
    rij=Deelrij(p,bits); assert rij.totaal==int(d['weaving_total'])
    v,t,q=rij.kies(r,pos); assert digest(v)==dh and (v[-1],v.count(v[-1]))==(maand,dag)
    assert (hashgetal(t),hashgetal(q))==BLOK[pos]
    uit=dict(positie=pos,artefact=nr,zip_sha256=zh,profiel=p,canoniek=dict(prefix_sha256=digest(v),blok_sha256=hashgetal(t),restrang_sha256=hashgetal(q),**rij.meter()))
    laag,hoog=r-q+1,r+t-q; assert 1<laag<r<hoog<rij.totaal
    proeven=[('rang_een',1),('laatste',rij.totaal),('interval_begin',laag),('interval_eind',hoog),('rang_min_een',r-1),('rang_plus_een',r+1),('links',laag-1),('rechts',hoog+1)]
    for naam,rank in proeven:
        try:
            w,blok,lokaal=rij.kies(rank,pos)
        except Weigering as e:
            assert e.args[0]=='herstelcap' and e.args[1]==LIMIET and not rij.cache
            uit[naam]=dict(weigering=list(e.args),**rij.meter()); continue
        if naam in ('rang_een','laatste'): assert w==uiterste(p,pos,naam=='laatste') and lokaal==(blok if naam=='laatste' else 1)
        elif naam=='interval_begin': assert (w,blok,lokaal)==(v,t,1)
        elif naam=='interval_eind': assert (w,blok,lokaal)==(v,t,t)
        elif naam=='rang_min_een': assert (w,blok,lokaal)==(v,t,q-1)
        elif naam=='rang_plus_een': assert (w,blok,lokaal)==(v,t,q+1)
        elif naam=='links': assert w<v and lokaal==blok
        elif naam=='rechts': assert w>v and lokaal==1
        uit[naam]=dict(prefix_sha256=digest(w),**rij.meter())
    cap=uit['canoniek']['totaal']
    if uit['canoniek']['herstel']:
        exactrij=Deelrij(p,bits,cap)
        assert exactrij.kies(r,pos)==(v,t,q) and exactrij.bouw+exactrij.herstel==cap
        del exactrij
        minrij=Deelrij(p,bits,cap-1)
        try: minrij.kies(r,pos)
        except Weigering as e:
            assert e.args[0]=='herstelcap' and e.args[1]==cap-1 and not minrij.cache
            uit['grenspaar']=dict(exact=cap,min_een=cap-1,weigering=list(e.args),meter=minrij.meter())
        else: raise AssertionError('canonieke min een')
    return uit

if __name__=='__main__':
    if not __debug__: raise RuntimeError('validatie verplicht')
    sys.set_int_max_str_digits(25000)
    resource.setrlimit(resource.RLIMIT_CPU,(75,80)); resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    begin=time.monotonic(); uit=dict(project='PC-BRANCH-CLOJURE-DUTCH',model=True,productie=False,native=False,fase2_aanvaard=False,klein=klein(),gevallen=[canoniek(Path(sys.argv[1]),pos) for pos in PIN]); uit.update(wandtijd_s=round(time.monotonic()-begin,6),piek_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss); print(json.dumps(uit,indent=2,sort_keys=True))
