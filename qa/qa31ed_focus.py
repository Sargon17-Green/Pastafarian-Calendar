#!/usr/bin/env python3
"""QA31ED: эң аз айырмаланган жуптардын деталдары."""
import collections as C,itertools,json,sys,pathlib
x=json.loads(pathlib.Path(sys.argv[1]).read_text());out={};groups=[]
for i in range(1,8):
 rows=[r for j,r in x['rows'] if j==i];receipts=[]
 for a,b in itertools.combinations(rows,2):
  if a[0]==b[0] or a[2][1]!=b[2][1]:continue
  ka,kb=a[2],b[2];s,t=ka[9],kb[9]
  assert len(s)==len(t)>0 and s[1:]==t[1:] and s[0]!=t[0] and s[0]==a[3][1] and t[0]==b[3][1]
  receipts.append(dict(a=a[:2],b=b[:2],site=ka[1],stack_a=s,stack_b=t,read_a=a[3],read_b=b[3]))
 assert len(receipts)==47;groups.append(dict(group=i,receipts=receipts))
mem=[];remaining=[]
for a,b in itertools.combinations(x['roots'],2):
 if a[0]==b[0]:continue
 ka,kb=a[2],b[2];d=[i for i,(p,q) in enumerate(zip(ka,kb)) if p!=q]
 if d==[11]:
  diff=[dict(xy=xy,a=p,b=q) for xy,p,q in zip(x['coordinate_order'],ka[11],kb[11]) if p!=q];mem.append(dict(a=a[:2],b=b[:2],diff=diff,read_a=a[3],read_b=b[3]))
 if d==[13]:remaining.append(dict(a=a[:2],b=b[:2],a_remaining=ka[13],b_remaining=kb[13],read_a=a[3],read_b=b[3]))
assert len(mem)==51 and len(remaining)==74 and sum(len(g['receipts']) for g in groups)==329
assert sum(len(r['diff'])==1 for r in mem)==10
out=dict(groups=groups,memory_only=mem,remaining_only=remaining,one_cell_pairs=10)
pathlib.Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print('329/329 bottom byte; 51 memory-only; 74 remaining-only; 10 one-cell')
