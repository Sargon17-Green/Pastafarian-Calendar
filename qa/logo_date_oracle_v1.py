"""PC-BRANCH-LOGO-IDO. Kontrolo di flui, nomi, koteleti e dii en QA."""
import hashlib, itertools, json, math, re, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("La kontroli devas restar aktiva")
M = 2**127 - 1
CALC = -15055671
def sha(b):
    return hashlib.sha256(b).hexdigest()

def parse(s):
    fields, stack = [], []
    for token in re.findall(r'\[|\]|[^\[\]\s]+',s):
        if token == '[':
            stack.append(fields)
            fields = []
        elif token == ']':
            outer = stack.pop()
            outer.append(fields)
            fields = outer
        else:
            fields.append(int(token) if re.fullmatch(r'-?\d+',token) else token)
    assert not stack
    return fields

def bi(x):
    a,d = x
    assert type(a) is int and a in [-1,0,1] and d and all(type(k) is int and 0 <= k < 10000 for k in d)
    if a == 0:
        assert d == [0]
    else:
        assert d[-1] != 0
    return a*sum(k*10000**i for i,k in enumerate(d))

def save(x):
    return 1+(x-1)%M

def query(bowls, order, i, seal):
    j = order[(order.index(i)+1)%6]
    x = save((bowls[i-1]+seal+181)**2 + 179*bowls[j-1] + seal)
    y = save((x+seal+194)**2 + 193*x + 197*bowls[5])
    return x, (1 if y%2 else -1)

def choose(flow, total):
    x, step = flow
    space, raw, i = 1, 0, 0
    while space < total or i == 0:
        raw += ((x-1+i*step)%M)*space
        space *= M
        i += 1
    limit = (space//total)*total
    if raw >= limit:
        reject = (space-raw if step==1 else raw-limit+1)
        raw = (raw+step*reject)%space
    assert raw < limit
    return raw%total+1

def names(n,k,r):
    # La inversa ordino di radiki donas la ciferi sen bloki di falanta faktoriali.
    r -= 1
    digits = []
    for base in range(n-k+1,n+1):
        r,d = divmod(r,base)
        digits.append(d)
    assert r==0
    pool = list(range(1,n+1))
    return [pool.pop(d) for d in reversed(digits)]

def single(log,tag):
    entries = [s.split(' ',1)[1] for s in log if s.startswith(tag+' ')]
    assert len(entries)==1,tag
    return parse(entries[0])

def check_catalog(log,integrated=False):
    raw = Path('yr/driver.logo').read_bytes()
    assert sha(raw)=='ad83239a8b681340c852e556096992a89fb4b6dce0cb1e38837b963d34ec583c'
    s = re.findall(r'foreach (\[\[.*?\]\]) \[',raw.decode())
    assert len(s)==1
    table = dict(parse(s[0])[0])
    table[0] = 0
    assert sorted(table)==list(range(-12,12)) and table[-12]<=-5778 and table[11]>=5778
    gates = {i:CALC+table[i] for i in range(-12,12)}
    actual = [(i,bi(x)) for i,x in single(log,'DK_PORDEGI')]
    assert actual==list(gates.items())
    pairs = sorted((gates[j]-gates[i],i,j) for i in gates for j in gates
                   if i<0<=j and j-i>=6 and 252<=gates[j]-gates[i]<=5778)
    y = Path('yr/native.log').read_bytes()
    assert sha(y)=='02f12aa56fcaf5d027223e18a76c33f3ba0395f3f7f3cbccb5e8688acc85a081'
    lines = y.decode().splitlines()
    assert lines[3]==lines[5] and lines[6:8]==['Y_NATIVE_CHECKS 8','Y_NATIVE_PASIS']
    count,rank,year = parse(lines[3])[0]
    assert len(pairs)==count==43 and bi(rank)==15
    span,left,right = pairs[bi(rank)-1]
    assert [bi(v) for v in year] == [5000,left,right,gates[left],gates[right]]
    assert span==4244
    rawbowls,order = single(log,'DK_SAUCO')
    bowls = [bi(x) for x in rawbowls]
    assert len(bowls)==6 and all(1<=b<=M for b in bowls) and sorted(order)==list(range(1,7))
    ask = lambda i,s: query(bowls,order,i,s)
    k,required,report = single(log,'DK_KOTELETI')
    assert k==5+choose(ask(2,20),min(17,right-left)-5) and required==-left
    # Enumerez omna kompozuri per bitmaski de la interna limiti.
    g=right-left
    comps=[]
    for flags in itertools.product((0,1),repeat=g-1):
        if sum(flags)==k-1 and flags[required-1]:
            cuts=[0]+[i for i,b in enumerate(flags,1) if b]+[g]
            comps.append([b-a for a,b in zip(cuts,cuts[1:])])
    comps.sort()
    p=choose(ask(2,21),len(comps))
    total,flow,r,parts=report
    assert (bi(flow[0]),flow[1])==ask(2,21)
    assert (bi(total),bi(r),parts)==(len(comps),p,comps[p-1])
    lo = (span+122)//123
    m = lo-1+choose(ask(3,30),min(47,span//4)-lo+1)
    assert m==45
    reports = [parse(s[8:]) for s in log if s.startswith('DK_NOMI ')]
    pairs_expected=[[17,k,22],[47,24,33],[47,25,33],[47,m,33]]
    assert [x[:3] for x in reports]==(pairs_expected[::3] if integrated else pairs_expected)
    assert math.perm(47,24)<=M<math.perm(47,25)
    for n,h,seal,t,flow,r,ids in reports:
        N=math.perm(n,h)
        assert bi(t)==N and (bi(flow[0]),flow[1])==ask(5,seal)
        assert bi(r)==choose(ask(5,seal),N)
        assert ids==names(n,h,bi(r))
    cn,mn=reports[0][-1],reports[-1][-1]
    edges=list(itertools.accumulate(parts,initial=left))
    rows=[[i,a,b,gates[a]+1,gates[b]] for i,a,b in zip(cn,edges,edges[1:])]
    assert edges[-1]==right and sum(b-a+1 for _,_,_,a,b in rows)==span
    assert [[i,*map(bi,v)] for i,*v in single(log,'DK_REGISTRI')]==rows
    assert single(log,'DK_KONTROLI')==([52] if integrated else [77]) and log.count('DK_NOMI_PASIS')==1
    print(json.dumps(dict(pordegi=len(actual),yari=count,rango=bi(rank),dii=span,k=k,
                          partiso=parts,koteleti=cn,monati=m,nomi=mn,limiti=rows)))
    return rows, mn, ask

def lengths_from_stream(span,m,flow):
    # Fenestro di sumo sur la nombri di restanta kompozuri.
    dp=[[1]+[0]*span]
    for _ in range(m):
        row=[0]*(span+1)
        for x in range(4,span+1):
            row[x]=row[x-1]+dp[-1][x-4]-(dp[-1][x-124] if x>=124 else 0)
        dp.append(row)
    q=choose(flow,dp[m][span])
    ans=[]
    for left in reversed(range(m)):
        for z in range(4,min(span,123)+1):
            block=dp[left][span-z]
            if q<=block:
                ans.append(z)
                span-=z
                break
            q-=block
        else:
            raise AssertionError('Partiso mankas')
    assert q==1 and span==0
    return ans

def catalogs():
    data=Path('src/source_language_catalog.logo').read_bytes()
    assert sha(data)=='0d0b343b1d453f2e1bf47540ab262696ad16e74ba65b69c11551858203b6685d'
    names=re.findall(r'^    \[(\d+) \[([^\[\]]+)\]\]$',data.decode(),re.M)
    assert [int(i) for i,_ in names]==list(range(1,18))+list(range(1,48))
    return [{int(i):name.split() for i,name in sub} for sub in (names[:17],names[17:])]

def dates(rows,mn,ask,word,lens):
    c,m=catalogs()
    n=rows[-1][-1]-rows[0][-2]+1
    assert len(word)==n==4244
    assert lens==lengths_from_stream(n,len(mn),ask(3,31))
    assert all(type(x) is int and 1<=x<=len(mn) for x in word)
    assert sha(','.join(str(v-1) for v in word).encode())=='b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f'
    points=set()
    cuts={}
    months={}
    for ident,_,_,start,end in rows:
        a=start-rows[0][3]+1
        b=end-rows[0][3]+1
        points.update([a,(a+b)//2,b])
        for i in range(a,b+1):
            assert i not in cuts
            cuts[i]=(c[ident],i-a+1)
    first=last=0
    for j,ident in enumerate(mn,1):
        positions=[i for i,v in enumerate(word,1) if v==j]
        assert len(positions)==lens[j-1]
        assert positions[0]>first and positions[-1]>last
        first,last=positions[0],positions[-1]
        points.update([first,positions[(len(positions)-1)//2],last])
        for d,i in enumerate(positions,1):
            assert i not in months
            months[i]=(m[ident],d)
    assert len(cuts)==len(months)==n and len(points)==151
    return [(i,5000,*cuts[i],*months[i]) for i in range(1,n+1)],sorted(points)

def unpack(s):
    i,y,c,d,m,a=parse(s.split(' ',1)[1])
    return (i,bi(y),c,bi(d),m,bi(a))

def check_dates(log,source,extra):
    rows,mn,ask=source
    idx=log.index('DD_KOMENCO')
    w=single(log,'DD_TEKSADO')
    lens=single(log,'DD_LONGESI')
    answer,points=dates(rows,mn,ask,w,lens)
    assert log[idx+1].startswith('DD_LONGESI ') and log[idx+2].startswith('DD_TEKSADO ')
    assert log[idx+3]=='DD_DIARO'
    j=idx+4
    for expected in answer:
        assert log[j].startswith('DD_DIO ') and unpack(log[j])==expected,expected
        j+=1
        if expected[0] in points:
            assert log[j].startswith('DD_LIMO ') and unpack(log[j])==expected,expected
            j+=1
    assert log[j:j+2]==['DD_SUMO 4244 151 '+str(164+extra),'DD_DATO_PASIS']
    assert len(log)==j+2
    for x,y in zip(answer,answer[1:]):
        assert y[0]==x[0]+1 and y[1]==x[1]
        assert y[3]==(x[3]+1 if x[2]==y[2] else 1)
    print(json.dumps(dict(dii=len(answer),transiri=len(answer)-1,limiti=len(points),
        unesma=answer[0],lasta=answer[-1],sha256=sha(json.dumps(answer,separators=(',',':')).encode()))))
    return points

def check_local(root):
    logs=[]
    for d,cap in [('dk',1200),('dd',600)]:
        p=Path(root)/d
        stats=json.loads((p/'time.json').read_text())
        for name in ['driver.logo','native.log']:
            assert stats['sha256'][name]==sha((p/name).read_bytes())
        assert stats['exit']==0 and stats['cap']==cap and 0<stats['wall']<cap
        assert stats['cpu']>0 and stats['va']==2**31 and 0<stats['rss']<2097152
        logs.append((p/'native.log').read_text().splitlines())
    dk,dd=logs
    assert [s.split()[0] for s in dk]==['DK_KOMENCO','DK_PORDEGI','DK_SAUCO','DK_KOTELETI']+['DK_NOMI']*4+['DK_REGISTRI','DK_KONTROLI','DK_NOMI_PASIS','DK_FINO']
    assert dd[0]=='DD_KOMENCO'
    source=check_catalog(dk)
    points=check_dates(dd,source,0)
    print('DK_DD_LOKALA_PASIS')
    return points

def clean(log):
    log=log.copy()
    if log[-2:]==['Thank you for using Logo.','Have a nice day.']:
        log=log[:-2]
        if log[-1]=='': log.pop()
    return log

def check_integrated(path,prior):
    log=clean(Path(path).read_text().splitlines())
    order=['DK_PORDEGI','DF_ANKRO','DF_SAUCO','DF_KOTELETI','DF_MONATI','DF_TEKSADO',
           'WX_ASK_PHASE_STREAM','WX_ASK_PHASE_COUNT','WX_ASK_PHASE_RANK','WX_ASK_PHASE_UNRANK',
           'DF_NOMI','DF_ANKRO_REZULTO','DK_SAUCO','DK_KOTELETI','DK_NOMI','DK_NOMI',
           'DK_REGISTRI','DF_TEKSADO_REZULTO','DF_H','DK_KONTROLI','DK_NOMI_PASIS']
    assert [s.split()[0] for s in log[:len(order)]]==order and log[len(order)]=='DD_KOMENCO'
    assert single(log,'DF_ANKRO_REZULTO')==parse(Path('yr/native.log').read_text().splitlines()[3])[0]
    hits,*counts=single(log,'DF_H')
    assert hits>0 and counts==[4244,0,4244]
    source=check_catalog(log,True)
    p=Path(prior).read_text().splitlines()
    assert p.count('WX_ASK_CHECKS 24')==p.count('WX_ASK_NATIVE_PASIS')==1
    assert single(p,'WX_ASK_WEAVE')==single(log,'DD_TEKSADO')
    assert single(p,'WX_ASK_LENGTHS')==single(log,'DD_LONGESI')
    flow,N,rank,back=single(log,'DF_TEKSADO_REZULTO')
    assert (bi(flow[0]),flow[1])==source[2](4,32)
    assert flow==[single(p,'WX_ASK_STREAM_FIRST'),single(p,'WX_ASK_STREAM_STEP')[0]]
    assert N==single(p,'WX_ASK_TOTAL')
    assert rank==back==single(p,'WX_ASK_RANK')==single(p,'WX_ASK_ORACLE_RANK')==single(p,'WX_ASK_INVERSE')
    assert bi(rank)==choose((bi(flow[0]),flow[1]),bi(N))
    check_dates(log,source,52)
    print('DF_INTEGRA_PASIS')

def mutations(root):
    # Refuzez un sol difekto samtempe en kopio di la lokala logu.
    a=(Path(root)/'dk/native.log').read_text().splitlines()
    b=(Path(root)/'dd/native.log').read_text().splitlines()
    source=check_catalog(a)
    n=0
    for before,after in [('DK_KOTELETI 6 4','DK_KOTELETI 6 3'),('DK_KONTROLI 77','DK_KONTROLI 76'),
                         ('[15 17 10 14 8 13]','[15 17 10 14 8 8]'),('DK_NOMI 47 45','DK_NOMI 47 44'),
                         ('DK_REGISTRI [15','DK_REGISTRI [16'),('[-12 [-1 [1829','[-12 [-1 [1830')]:
        z='\n'.join(a)
        assert before in z
        try: check_catalog(z.replace(before,after,1).splitlines())
        except AssertionError: n+=1
        else: raise AssertionError(before)
    for before,after in [('DD_DIO 1 ','DD_DIO 2 '),('[Akad]','[akad]'),('[kamelo]','[penso]'),
                         ('[1 [5000]]','[1 [5001]]'),('DD_LIMO 1 ','DD_LIMO 3 '),
                         ('DD_TEKSADO 1 2','DD_TEKSADO 1 1'),('DD_LONGESI 115','DD_LONGESI 114'),
                         ('[joyo] [1 [105]]','[joyo] [1 [104]]'),('DD_SUMO 4244','DD_SUMO 4243'),
                         ('DD_DATO_PASIS','DD_DATO_ERORO')]:
        z='\n'.join(b)
        assert before in z
        try: check_dates(z.replace(before,after,1).splitlines(),source,0)
        except AssertionError: n+=1
        else: raise AssertionError(before)
    assert n==16
    print('DF_REFUZI_PASIS',n)

if __name__=='__main__':
    if sys.argv[1:] and sys.argv[1]=='lokala' and len(sys.argv)==3: check_local(sys.argv[2])
    elif sys.argv[1:] and sys.argv[1]=='refuzi' and len(sys.argv)==3: mutations(sys.argv[2])
    elif sys.argv[1:] and sys.argv[1]=='integra' and len(sys.argv)==4: check_integrated(sys.argv[2],sys.argv[3])
    else: raise ValueError('Kontrolez la argumenti')
