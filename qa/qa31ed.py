#!/usr/bin/env python3
"""QA31ED: айырмаланган талаалардын жуптук аудити."""
import collections as C, itertools, io, json, pathlib, sys, zipfile
import audit as A
import verify as V
F=('phase','site','op','ip','delta','offset','invert','queue','string','TOSS','SOSS','memory','cursor','remaining','EOF','output')
def dump(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2,default=lambda v:v.hex() if isinstance(v,bytes) else None)+'\n'
def mask(a,b):return tuple(f for f,x,y in zip(F,a,b) if x!=y)
def pairs(rows):return ((a,b) for a,b in itertools.combinations(rows,2) if a[0]!=b[0])
def stats(rows):
 m=C.Counter();f=C.Counter();ex={};cs=set()
 for a,b in pairs(rows):
  d=mask(a[2],b[2]);m[d]+=1;f.update(d);cs.add(tuple(sorted((a[0],b[0]))));ex.setdefault(d,[a[:2],b[:2]])
 return dict(events=len(rows),cases=dict(C.Counter(r[0] for r in rows)),pairs=sum(m.values()),equal=m[()],fields=dict(f),masks=[dict(fields=k,count=v,example=ex[k]) for k,v in sorted(m.items()) if v],case_pairs=len(cs))
def main():
 path=pathlib.Path(sys.argv[1]);mode=sys.argv[2];out=pathlib.Path(sys.argv[3]);assert A.H(path.read_bytes())==A.PIN
 coarse=C.defaultdict(set);groups=C.defaultdict(list);roots=[];ticks=0;cases=[];raws={}
 with zipfile.ZipFile(path) as outer:
  assert A.verify(outer)==8;pr=json.loads(outer.read('source_projection.json'));assert pr['initial_value']==32
  targets={tuple(map(int,x.split(','))):i for i,x in enumerate(pr['initial'].split())};assert len(targets)==41;order=tuple(targets)
  archives=[]
  for aid,pin in A.N.items():
   b=outer.read('github-actions-artifact-'+aid+'.zip');assert A.H(b)==pin;z=zipfile.ZipFile(io.BytesIO(b));archives.append(z);A.verify(z)
   for n in sorted(z.namelist()):
    if not n.endswith('/trace.jsonl.gz'):continue
    c=n.split('/')[0]
    if c in ('two_field_eof','two_field_lf'):continue
    r=json.loads(z.read(c+'/candidate_receipt.json'));cases.append((z,n,r));raws[c]=bytes.fromhex(r['raw_hex'])
  def scan(z,n,r,cb):
   if mode=='replay':
    def record(phase,pos,op,tick,key,last,prev):cb(phase,pos,op,tick,key,last[:2] if last else None)
    A.replay(z,n,r,targets,record)
   elif mode=='snapshot':
    for phase,pos,op,tick,c,l,last in V.scan(z,r['case'],set(targets)):
     mem=dict(c[0]);cb(phase,pos,op,tick,l+(tuple(mem[k] for k in order),)+c[1:],last)
   else:raise ValueError(mode)
  for z,n,r in cases:
   def first(phase,pos,op,tick,key,last):coarse[key[8:]].add(r['case'])
   scan(z,n,r,first)
  shared={k for k,v in coarse.items() if len(v)>1};assert len(coarse)==2938 and len(shared)==7
  for z,n,r in cases:
   def second(phase,pos,op,tick,key,last):
    nonlocal ticks
    ticks+=phase=='pre';row=(r['case'],tick,(phase,pos,op)+key,last)
    if key[8:] in shared:groups[key[8:]].append(row)
    if phase=='root_post':roots.append(row)
   scan(z,n,r,second)
  for z in archives:z.close()
 assert len(cases)==18 and ticks==721743 and len(roots)==72 and sum(map(len,groups.values()))==658
 reports=[];allrows=[];total=C.Counter();masks=C.Counter()
 for i,(k,rows) in enumerate(sorted(groups.items(),key=lambda x:dump(x[0])),1):
  s=stats(rows);assert s['equal']==0;reports.append(dict(group=i,coarse=k,**s));allrows.extend((i,r) for r in rows);total.update(s['fields']);masks.update({tuple(m['fields']):m['count'] for m in s['masks']})
 rootstats=stats(roots);assert rootstats['equal']==0
 ix=order.index((0,49));receipts=[];cross=C.Counter();exceptions=[]
 for case,tick,k,last in roots:
  cursor=k[12];actual=raws[case][cursor-1] if cursor else None;cell=k[11][ix];receipts.append(dict(case=case,tick=tick,cursor=cursor,last_read=last,byte=actual,cell=cell,matches=actual==cell))
 for a,b in pairs(roots):
  ka,kb=a[2],b[2];ba=raws[a[0]][ka[12]-1];bb=raws[b[0]][kb[12]-1];changed=ba!=bb;cell_diff=ka[11][ix]!=kb[11][ix];cross[(changed,cell_diff)]+=1
  if changed and not cell_diff:exceptions.append([a[:2],b[:2]])
 sample=roots[0][2];assert mask(sample,sample)==()
 for i,f in enumerate(F):assert mask(sample,sample[:i]+(('QA31ED',i),)+sample[i+1:])==(f,)
 result=dict(archive_sha=A.PIN,ticks=ticks,groups=reports,filtered_events=len(allrows),cross_case_pairs=sum(s['pairs'] for s in reports),fields=dict(total),masks=[dict(fields=k,count=v) for k,v in sorted(masks.items())],root=rootstats,root_cell_receipts=receipts,root_cell_pair_counts=[dict(changed_byte=k[0],cell_diff=k[1],count=v) for k,v in sorted(cross.items())],root_cell_counterexamples=exceptions,controls=dict(positive=1,single_field=len(F)),coordinate_order=order,rows=allrows,roots=roots)
 out.write_text(dump(result));print('pairs',result['cross_case_pairs'],'fields',dict(total),'root',rootstats['pairs'],'cell',dict(C.Counter(x['matches'] for x in receipts)),'cross',cross)
if __name__=='__main__':main()
