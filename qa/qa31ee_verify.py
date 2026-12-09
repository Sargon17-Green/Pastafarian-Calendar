#!/usr/bin/env python3
"""QA31EE: чийки издердеги окуу жана стек далилдерин өзүнчө текшерүү."""
import collections as C,gzip,hashlib,io,json,pathlib,resource,sys,zipfile
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,)*2);resource.setrlimit(resource.RLIMIT_CPU,(60,65))
def h(b):return hashlib.sha256(b).hexdigest()
def main(dh,res,out):
 assert h(dh.read_bytes())=='b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e';q=json.loads(res.read_text());pairs=q['pairs'];assert len(pairs)==84
 roots=C.defaultdict(set);reads=C.defaultdict(set);targets=C.defaultdict(set);events={};cell_access=C.defaultdict(list);input_access=C.defaultdict(list);outputs={};raws={};ticks=0
 for p in pairs:
  for i,label in enumerate(('a','b')):
   c,t=p[label];roots[c].add(t);r=p['accesses'][label]['first'] if p['kind']=='memory' else p['read_receipts'][i];reads[c].update((r[0],r[0]+1));
   if p['kind']=='memory':targets[c].add(tuple(p['cell']['xy']))
 with zipfile.ZipFile(dh) as z:
  for n in z.namelist():
   if not n.startswith('github-actions-artifact-'):continue
   with zipfile.ZipFile(io.BytesIO(z.read(n))) as zz:
    for c in roots:
     name=c+'/trace.jsonl.gz'
     if name not in zz.namelist():continue
     r=json.loads(zz.read(c+'/candidate_receipt.json'));b=zz.read(name);assert h(b)==r['trace_sha256'];raw=bytes.fromhex(r['raw_hex']);assert raw==zz.read(c+'/input.txt');raws[c]=raw;cursor=0;last=None;output=[];mem={};prev=None;nr=0
     with gzip.GzipFile(fileobj=io.BytesIO(b)) as stream:
      for line in stream:
       d=json.loads(line);t=d['tick'];nr+=1;assert t==nr;op=chr(d['raw']);pos=tuple(d['pre']['pos']);pg=d['pg'];s=d['stack'];ss=d['post_stack'];
       if prev is not None:assert prev['post']==d['pre'] and prev['post_stack']==s
       if pos in targets[c]:cell_access[c,pos].append([t,'fetch',d['raw']])
       if pg is not None:
        xy=tuple(pg['xy']);assert pg['before']==mem.get(xy,32)
        if op=='p':mem[xy]=pg['after'];assert pg['after']==pg['value']
        else:assert op=='g' and pg['after']==pg['before'] and ss[-1]==pg['before']
        if xy in targets[c]:cell_access[c,xy].append([t,op,pg['before'],pg['after']])
       if op=='~':
        success=len(ss)==len(s)+1;val=raw[cursor] if success else None;assert (success and ss[-1]==val) or (not success and cursor==len(raw));input_access[c].append([t,cursor,val]);cursor+=success
       if op=='.':output.append(s[-1] if s else 0)
       if t in roots[c]:assert op=='p' and pos==(152,26);events[c,t]={'cursor':cursor,'remaining':raw[cursor:].hex(),'mem':dict(mem)}
       if t in reads[c]:events[c,t]=d
       prev=d
     assert nr==r['ticks'] and cursor==len(raw) and list(map(str,output))==r['output'];ticks+=nr;outputs[c]=output
 assert set(outputs)==set(roots)
 receipts=[]
 for p in pairs:
  aa,bb=p['a'],p['b'];kind=p['kind'];rs=[];states=[]
  for i,label in enumerate(('a','b')):
   c,t=p[label];root=events[c,t]
   if kind=='memory':
    xy=tuple(p['cell']['xy']);assert root['mem'].get(xy,32)==p['cell'][label];a=[v for v in cell_access[c,xy] if v[0]>t];assert a and a[0][1]=='g' and a[0]==p['accesses'][label]['first'];rec=a[0];value=rec[2]
   else:
    a=[v for v in input_access[c] if v[0]>t];j=p['first_different_byte_index'];assert bytes(v[2] for v in a if v[2] is not None).hex()==root['remaining'];rec=a[j];assert rec==p['read_receipts'][i];value=rec[2]
   d=events[c,rec[0]];nxt=events[c,rec[0]+1];assert d['post_stack']==nxt['stack'] and d['post']==nxt['pre'] and d['post_stack'][-1]==value;assert rec[0]+1-t==p['first_execution_difference']['step'];rs.append(rec);states.append((d,nxt));assert outputs[c]==p['outputs'][i]
  a,b=states;assert a[0]['pre']==b[0]['pre'] and a[0]['stack']==b[0]['stack'] and a[0]['raw']==b[0]['raw'];assert a[1]['stack'][:-1]==b[1]['stack'][:-1] and a[1]['stack'][-1]!=b[1]['stack'][-1] and a[1]['pre']==b[1]['pre'];assert p['outputs'][0]!=p['outputs'][1]
  receipts.append({'kind':kind,'a':aa,'b':bb,'accesses':rs,'post_stack_top':[a[1]['stack'][-1],b[1]['stack'][-1]],'first_difference_step':p['first_execution_difference']['step']})
 result={'pairs':len(receipts),'ticks':ticks,'raw_stack_divergence':len(receipts),'output_difference':len(receipts),'receipts':receipts};out.write_text(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in result.items() if k!='receipts'})
if __name__=='__main__':main(*map(pathlib.Path,sys.argv[1:]))
