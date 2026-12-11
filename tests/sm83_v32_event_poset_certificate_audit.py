# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
# ምርመራ ዘርእሱ ለሰማዕተ tree decomposition።
import gzip,hashlib,json,sys
from collections import deque
from pathlib import Path

def verify(c):
    S,L=c['S'],c['L']
    assert isinstance(S,int) and S>=0 and len(L)<=47 and S+sum(L)<=5778
    assert all(isinstance(x,int) and 2<=x<=123 for x in L)
    labels=[(-1,S)]+list(enumerate(L))
    expected=[(j,r) for j,n in labels for r in range(n)]
    vertices=[tuple(x) for x in c['vertices']]
    assert vertices==expected
    ids={p:i for i,p in enumerate(vertices)};n=len(vertices)
    edges={(ids[j,r],ids[j,r+1]) for j,length in labels for r in range(length-1)}
    for j in range(len(L)-1):
        edges.add((ids[j,0],ids[j+1,0]))
        edges.add((ids[j,L[j]-1],ids[j+1,L[j+1]-1]))
    if S and L:edges.add((ids[-1,S-1],ids[0,L[0]-1]))
    assert set(map(tuple,c['edges']))==edges and len(c['edges'])==len(edges)
    forward=[[] for _ in range(n)];degree=[0]*n
    for a,b in edges:forward[a].append(b);degree[b]+=1
    ready=deque(i for i,x in enumerate(degree) if not x);seen=0
    while ready:
        v=ready.popleft();seen+=1
        for w in forward[v]:
            degree[w]-=1
            if not degree[w]:ready.append(w)
    assert seen==n
    bags=c['bags'];parent=c['parents'];assert len(bags)==len(parent)==n+1
    assert sorted(c['order'])==list(range(n)) and bags[-1]==[] and parent[-1]==-1
    tree=[[] for _ in bags];occ=[set() for _ in range(n)];covered=set();width=0
    for i,b in enumerate(bags):
        assert len(b)==len(set(b)) and len(b)<=3
        width=max(width,len(b)-1)
        for v in b:assert 0<=v<n;occ[v].add(i)
        for a in b:
            for d in b:
                if a<d:covered.add((a,d))
        if i<n:
            p=parent[i];assert i<p<=n;tree[i].append(p);tree[p].append(i)
    assert all(tuple(sorted(e)) in covered for e in edges)
    for nodes in occ:
        assert nodes;start=next(iter(nodes));visited={start};stack=[start]
        while stack:
            for v in tree[stack.pop()]:
                if v in nodes and v not in visited:visited.add(v);stack.append(v)
        assert visited==nodes
    return dict(tag=c['tag'],vertices=n,edges=len(edges),width=width,bags=len(bags))

def main():
    result=json.loads(Path(sys.argv[1]).read_text());raw=gzip.decompress(Path(sys.argv[2]).read_bytes());cs=json.loads(raw)
    assert hashlib.sha256(raw).hexdigest()==result['certificates']['plainSHA256']
    audited=[verify(c) for c in cs]
    for a,c,r in zip(audited,cs,result['full'],strict=True):
        assert a['tag']==r['tag']
        for k in ['vertices','edges','width','bags']:assert a[k]==r['proof'][k]
        canonical={k:v for k,v in c.items() if k!='tag'}
        assert hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()==r['proof']['certificateSHA256']
    out=dict(schema='sm83-v32-event-poset-certificate-audit-v1',projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ',result='PASS',certificates=len(cs),vertices=sum(a['vertices'] for a in audited),edges=sum(a['edges'] for a in audited),maxWidth=max(a['width'] for a in audited),plainSHA256=hashlib.sha256(raw).hexdigest(),cases=audited)
    Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='cases'}))

if __name__=='__main__':main()
