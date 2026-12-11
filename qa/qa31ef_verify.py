#!/usr/bin/env python3
"""QA31EF: чийки издерден уяча жана стек далилдерин текшерүү."""
import audit as A
import collections as C, io, json, pathlib, sys, zipfile

def main(dh,mem,stack,out):
 assert A.H(dh.read_bytes())==A.PIN
 m=json.loads(mem.read_bytes());s=json.loads(stack.read_bytes());cases=set(); checks=C.defaultdict(list); roots=C.defaultdict(list);execs=C.defaultdict(list);writes=C.defaultdict(list);ends={}
 for i,p in enumerate(m['pairs']):
  for j,label in enumerate(('a','b')):
   c,t=p[label];cases.add(c);roots[c].append((i,j,t));e=p['first_execution_difference'];assert e and e['fields']==['TOSS'];execs[c].append((i,j,t+e['step']))
   for k,cell in enumerate(p['cells']):checks[c].append((i,j,k,t,tuple(cell['cell']['xy'])))
 for i,p in enumerate(s['pairs']):
  for j,label in enumerate(('a','b')):
   c,t=p[label];cases.add(c);writes[c].append((i,j,t+p['steps_to_p']))
 first={};rootvalues={};execution={};pw={};ticks=0
 with zipfile.ZipFile(dh) as z:
  assert A.verify(z)==8;pr=json.loads(z.read('source_projection.json'));targets={tuple(map(int,x.split(','))):32 for x in pr['initial'].split()}
  for aid,pin in A.N.items():
   b=z.read('github-actions-artifact-'+aid+'.zip');assert A.H(b)==pin
   with zipfile.ZipFile(io.BytesIO(b)) as zz:
    A.verify(zz)
    for name in sorted(zz.namelist()):
     if not name.endswith('/trace.jsonl.gz'):continue
     c=name.split('/')[0]
     if c not in cases:continue
     r=json.loads(zz.read(c+'/candidate_receipt.json'));memory=targets.copy();pending=C.defaultdict(list);rts=C.defaultdict(list);es=C.defaultdict(list);ws=C.defaultdict(list);output=[];n=0
     for i,j,k,t,xy in checks[c]:pending[xy].append((i,j,k,t))
     for i,j,t in roots[c]:rts[t].append((i,j))
     for i,j,t in execs[c]:es[t].append((i,j))
     for i,j,t in writes[c]:ws[t].append((i,j))
     for d in A.events(zz,name,r):
      t=d['tick'];n+=1;assert t==n;op=chr(d['raw']);pos=tuple(d['pre']['pos']);p=d['pg'];events=[]
      if pos in targets:events.append((pos,[t,'fetch',memory[pos]]))
      if op in 'pg':
       xy=tuple(p['xy']);assert xy in memory and p['before']==memory[xy];v=p['after'] if op=='p' else p['before'];events.append((xy,[t,op,p['before'],v]));memory[xy]=p['after']
      for xy,event in events:
       for i,j,k,rt in pending.get(xy,[]):
        if t>rt:first.setdefault((i,j,k),event)
      for i,j in rts.get(t,[]):
       assert op=='p' and pos==(152,26);rootvalues[i,j]=[memory[tuple(v['cell']['xy'])] for v in m['pairs'][i]['cells']]
      for i,j in es.get(t,[]):execution[i,j]=d['stack']
      for i,j in ws.get(t,[]):
       assert op=='p';pw[i,j]=(list(pos),p['xy'],p['value'],d['post_stack'])
      if op=='.':output.append(str(d['stack'][-1] if d['stack'] else 0))
     assert n==r['ticks'] and output==r['output'];ticks+=n;ends[c]=output
 assert set(ends)==cases
 for i,p in enumerate(m['pairs']):
  assert execution[i,0]!=execution[i,1]
  for j,label in enumerate(('a','b')):
   c,t=p[label];assert ends[c]==list(map(str,p['outputs'][j]))
   for k,cell in enumerate(p['cells']):assert rootvalues[i,j][k]==cell['cell'][label] and first.get((i,j,k))==cell[label]['first']
 for i,p in enumerate(s['pairs']):
  a,b=pw[i,0],pw[i,1];assert a[:3]==(p['p_pos'],p['p_xy'],p['byte'][0]) and b[:3]==(p['p_pos'],p['p_xy'],p['byte'][1]);assert a[3]==b[3]
  for j,label in enumerate(('a','b')):assert ends[p[label][0]]==p['outputs'][j]
 result={'cases':len(cases),'ticks':ticks,'memory_root_values':sum(len(p['cells'])*2 for p in m['pairs']),'memory_first_access':len(first),'memory_stack_differences':len(m['pairs']),'stack_write_pairs':len(s['pairs']),'outputs_verified':len(m['pairs'])+len(s['pairs'])};out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(result)
if __name__=='__main__':main(*map(pathlib.Path,sys.argv[1:]))
