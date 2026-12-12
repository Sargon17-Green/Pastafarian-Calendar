"""தரவரிசையை மீளக் கணக்கிடாமல் வெவ்வேறு பெயர்களை நேரடியாகத் தேர்ந்தெடுத்து ஒப்பிடுக."""
import csv,io,json,math,sys,zipfile
from collections import Counter
M=2**127-1
z=zipfile.ZipFile(sys.argv[1])
ranks=list(csv.DictReader(io.StringIO(z.read('ranks.csv').decode())))
actual=list(map(json.loads,z.read('actual.jsonl').splitlines()))
sauces={s['id']:s for s in json.loads(z.read('fixtures.json'))['sauces']}
def check(n,k,q,old,prod,out):
    rank=q-1
    candidate=[]
    available=list(range(1,n+1))
    for p in range(k):
        step=math.factorial(n-p-1)//math.factorial(n-k)
        i,rank=divmod(rank,step)
        candidate.append(available.pop(i))
    assert rank==0 and candidate==prod
    assert len(old)==k and all(type(x) is int and 1<=x<=n for x in old)
    assert q-1==sum((x-1)*n**j for j,x in enumerate(old))
    out['total']+=1
    out['unequal']+=old!=prod
    out['repeat']+=len(set(old))<k
ids={(n,k,q) for n in range(1,8) for k in range(1,n+1) for q in range(1,math.perm(n,k)+1)}
for k in range(6,18):
    m=math.perm(17,k)
    ids.update((17,k,q) for q in [1,2,17,18,m//2,m-1,m])
counts=Counter()
for row in ranks:
    n,k,q=[int(row[x]) for x in ('n','k','q')]
    ids.remove((n,k,q))
    check(n,k,q,*[list(map(int,row[x].split(':'))) for x in ['legacy','prod']],counts)
    if 'patched' in row:assert row['patched']==row['prod']
assert not ids
print(counts)
keys={(s,k) for s in sauces for k in range(6,18)}
c=Counter()
for r in actual:
    key=r['seed'],r['k']
    keys.remove(key)
    s=sauces[key[0]]
    b=s['bowls']
    following=dict(zip(s['order'],s['order'][1:]+s['order'][:1]))[5]
    first=1+((b[4]+203)**2+179*b[following-1]+21)%M
    n=math.perm(17,key[1])
    assert n==r['total_count'] and first<=M-M%n and r['chosen_rank']==1+(first-1)%n
    check(17,key[1],r['chosen_rank'],r['legacy'],r['prod'],c)
    if 'patched' in r:assert r['patched']==r['prod']
assert not keys
print(c)
