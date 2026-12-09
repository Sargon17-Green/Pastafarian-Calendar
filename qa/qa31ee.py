#!/usr/bin/env python3
"""QA31EE: айырмаланган уячалардын жана кириш калдыктарынын кийинки колдонулушу."""
import audit as A
import array, collections as C, io, itertools, json, pathlib, sys, zipfile
ED='0a395068e97231fd962327b507b86e884ca165ea24283ecc57daabb0dfed8cae'
F=('ip','delta','offset','invert','queue','string','TOSS','SOSS','memory','cursor','remaining','EOF','output')
def main(dh,ed,out):
 assert A.H(dh.read_bytes())==A.PIN and A.H(ed.read_bytes())==ED
 with zipfile.ZipFile(ed) as z:
  assert A.verify(z)==16; f=json.loads(z.read('focus.json')); prev=json.loads(z.read('ed_replay.json'));assert z.read('ed_replay.json')==z.read('ed_snapshot.json')
 mem=[p for p in f['memory_only'] if len(p['diff'])==1]; rem=f['remaining_only']; assert len(mem)==10 and len(rem)==74
 roots={(r[0],r[1]):r[2] for r in prev['roots']};wanted={tuple(p[k]) for p in mem+rem for k in ('a','b')};cases={c for c,t in wanted}; pools=[{} for _ in F]; nfield=len(F);traces={};rootkeys={};access={};reads={};counts={}
 def freeze(v):return tuple(map(freeze,v)) if isinstance(v,(list,tuple)) else v
 def keyid(k):return tuple(p.setdefault(v,len(p)) for p,v in zip(pools,k))
 with zipfile.ZipFile(dh) as z:
  assert A.verify(z)==8;pr=json.loads(z.read('source_projection.json'));assert pr['initial_value']==32;targets={tuple(map(int,x.split(','))):i for i,x in enumerate(pr['initial'].split())};assert len(targets)==41 and list(targets)==[tuple(x) for x in prev['coordinate_order']]
  for aid,pin in A.N.items():
   b=z.read('github-actions-artifact-'+aid+'.zip');assert A.H(b)==pin
   with zipfile.ZipFile(io.BytesIO(b)) as zz:
    A.verify(zz)
    for name in sorted(zz.namelist()):
     if not name.endswith('/trace.jsonl.gz'):continue
     c=name.split('/')[0]
     if c not in cases:continue
     r=json.loads(zz.read(c+'/candidate_receipt.json'));raw=bytes.fromhex(r['raw_hex']);data=array.array('I');ops=bytearray();ac=C.defaultdict(list);rd=[];found=set()
     def record(phase,pos,op,tick,k,last,prev_event):
      if phase=='root_post':
       if (c,tick) in wanted:
        exp=tuple(freeze(v) for v in roots[c,tick][3:]);exp=exp[:10]+(bytes.fromhex(exp[10]),)+exp[11:];assert k==exp,(c,tick);rootkeys[c,tick]=keyid(k);found.add((c,tick))
       return
      assert tick==len(ops)+1;data.extend(keyid(k));ops.append(ord(op))
      if pos in targets:ac[pos].append((tick,'fetch',k[8][targets[pos]]))
      if op in 'pg':
       s=k[6]; y=s[-1] if s else 0;x=s[-2] if len(s)>1 else 0;xy=(x+k[2][0],y+k[2][1]);assert xy in targets;before=k[8][targets[xy]];value=(s[-3] if len(s)>2 else 0) if op=='p' else before;ac[xy].append((tick,op,before,value))
      if op=='~':rd.append((tick,k[9],raw[k[9]] if k[9]<len(raw) else None))
     counts[c]=A.replay(zz,name,r,targets,record);assert found=={q for q in wanted if q[0]==c};traces[c]=(data,ops);access[c]=ac;reads[c]=rd
 assert set(traces)==cases and set(rootkeys)==wanted
 def state(c,t):return tuple(traces[c][0][(t-1)*nfield:t*nfield])
 def dif(a,b):return [f for f,x,y in zip(F,a,b) if x!=y]
 def compare(p,kind):
  ca,ta=p['a'];cb,tb=p['b'];assert dif(rootkeys[ca,ta],rootkeys[cb,tb])==(['memory'] if kind=='memory' else ['remaining']);a,oa=traces[ca];b,ob=traces[cb];na=len(oa)-ta;nb=len(ob)-tb;first=None;eq=None;first_exec=None;common=0;last=None
  for k in range(1,min(na,nb)+1):
   sa=state(ca,ta+k);sb=state(cb,tb+k);d=dif(sa,sb);op_a=chr(oa[ta+k-1]);op_b=chr(ob[tb+k-1]);execdiff=[x for x in d if x not in ('memory','cursor','remaining','EOF')]
   if op_a!=op_b:execdiff.append('op')
   if not execdiff and first_exec is None:common+=1
   elif execdiff and first_exec is None:first_exec={'step':k,'fields':execdiff,'ops':[op_a,op_b]}
   if not d and op_a==op_b and eq is None:eq=k
   if d!=(['memory'] if kind=='memory' else ['remaining']) and first is None:first={'step':k,'fields':d,'ops':[op_a,op_b]}
   last=d
  q=dict(kind=kind,a=p['a'],b=p['b'],root_difference=dif(rootkeys[ca,ta],rootkeys[cb,tb]),suffix_lengths=[na,nb],common_execution_prefix=common,first_execution_difference=first_exec,first_changed_mask=first,first_aligned_full_equality=eq,last_aligned_fields=last,outputs=[counts[ca]['outputs'],counts[cb]['outputs']])
  if kind=='memory':
   xy=tuple(p['diff'][0]['xy']);q['cell']=p['diff'][0];q['accesses']={}
   for label,c,t in [('a',ca,ta),('b',cb,tb)]:
    events=[e for e in access[c][xy] if e[0]>t];first_write=next((e for e in events if e[1]=='p'),None);before=[e for e in events if first_write is None or e[0]<first_write[0]];q['accesses'][label]={'first':events[0] if events else None,'first_write':first_write,'reads_before_write':[e for e in before if e[1] in ('g','fetch')],'counts':dict(C.Counter(e[1] for e in events))}
  else:
   ra=bytes.fromhex(p['a_remaining']);rb=bytes.fromhex(p['b_remaining']);assert ra!=rb
   j=next(i for i,(x,y) in enumerate(itertools.zip_longest(ra,rb)) if x!=y);q['first_different_byte_index']=j;q['first_different_bytes']=[ra[j] if j<len(ra) else None,rb[j] if j<len(rb) else None];q['read_receipts']=[]
   for c,t,remaining in [(ca,ta,ra),(cb,tb,rb)]:
    rr=[r for r in reads[c] if r[0]>t];assert bytes(v for _,_,v in rr if v is not None)==remaining;assert len(rr)==len(remaining)+1 and rr[-1][2] is None
    q['read_receipts'].append(rr[j]);assert rr[j][2]==(remaining[j] if j<len(remaining) else None)
  return q
 result=[compare(p,'memory') for p in mem]+[compare(p,'remaining') for p in rem];assert len(result)==84 and not any(q['first_aligned_full_equality'] is not None for q in result)
 x=rootkeys[next(iter(wanted))];assert dif(x,x)==[]
 for i,f in enumerate(F):assert dif(x,x[:i]+(-1,)+x[i+1:])==[f]
 summary={'cases':len(cases),'ticks':sum(v['ticks'] for v in counts.values()),'memory_pairs':len(mem),'remaining_pairs':len(rem),'root_states':len(wanted),'aligned_equal':0,'memory_first_access':dict(C.Counter((q['accesses']['a']['first'] or [0,'none'])[1]+'|'+(q['accesses']['b']['first'] or [0,'none'])[1] for q in result[:10])),'memory_read_before_write_pairs':sum(all(q['accesses'][k]['reads_before_write'] for k in ('a','b')) for q in result[:10]),'remaining_different_read_pairs':sum(q['read_receipts'][0][2]!=q['read_receipts'][1][2] for q in result[10:]),'remaining_eof_difference_pairs':sum(None in q['first_different_bytes'] for q in result[10:]),'memory_equal_outputs':sum(q['outputs'][0]==q['outputs'][1] for q in result[:10]),'remaining_equal_outputs':sum(q['outputs'][0]==q['outputs'][1] for q in result[10:]),'controls':14}
 out.write_text(json.dumps({'summary':summary,'pairs':result},ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main(*map(pathlib.Path,sys.argv[1:]))
