#!/usr/bin/env python3
"""QA31EF: TOSS түбүндөгү айырмаланган байттын биринчи жазылышы."""
import audit as A
import collections as C, io, json, pathlib, sys, zipfile
ED='0a395068e97231fd962327b507b86e884ca165ea24283ecc57daabb0dfed8cae'
def main(dh,ed,out):
 assert A.H(dh.read_bytes())==A.PIN and A.H(ed.read_bytes())==ED
 with zipfile.ZipFile(ed) as z:
  assert A.verify(z)==16;f=json.loads(z.read('focus.json'));prev=json.loads(z.read('ed_replay.json'));assert z.read('ed_replay.json')==z.read('ed_snapshot.json')
 pairs=[p for g in f['groups'] for p in g['receipts']];assert len(pairs)==329
 wanted={tuple(p[k]) for p in pairs for k in ('a','b')};cases={c for c,t in wanted};rows={(r[0],r[1]):r[2] for _,r in prev['rows']};receipts={};counts={};raws={}
 with zipfile.ZipFile(dh) as z:
  assert A.verify(z)==8;pr=json.loads(z.read('source_projection.json'));targets={tuple(map(int,x.split(','))):i for i,x in enumerate(pr['initial'].split())}
  for aid,pin in A.N.items():
   b=z.read('github-actions-artifact-'+aid+'.zip');assert A.H(b)==pin
   with zipfile.ZipFile(io.BytesIO(b)) as zz:
    A.verify(zz)
    for name in sorted(zz.namelist()):
     if not name.endswith('/trace.jsonl.gz'):continue
     c=name.split('/')[0]
     if c not in cases:continue
     r=json.loads(zz.read(c+'/candidate_receipt.json'));raw=bytes.fromhex(r['raw_hex']);raws[c]=raw;active=[];count=0
     for d in A.events(zz,name,r):
      t=d['tick'];count+=1;assert t==count;op=chr(d['raw']);s=d['stack'];pos=d['pre']['pos']
      if (c,t) in wanted:
       row=rows[c,t];assert row[1]==pos and row[2]==op and row[9]==s
       q={'start':t,'path':[]};receipts[c,t]=q;active.append(q)
      if not active:continue
      e={'tick':t,'pos':pos,'op':op,'pre':d['pre'],'stack':s,'post':d['post'],'post_stack':d['post_stack'],'pg':d['pg']}
      for q in active:q['path'].append(e)
      if op=='p':
       assert d['pg']['value']==s[-3] and d['pg']['after']==s[-3];active=[]
     assert not active and count==r['ticks'];counts[c]={'ticks':count,'output':r['output']}
 assert set(receipts)==wanted
 result=[]
 for p in pairs:
  a,b=tuple(p['a']),tuple(p['b']);x,y=receipts[a]['path'],receipts[b]['path'];v,w=p['read_a'][1],p['read_b'][1];assert v!=w and raws[a[0]][p['read_a'][0]]==v and raws[b[0]][p['read_b'][0]]==w
  assert len(x)==len(y) and x[0]['stack']==p['stack_a'] and y[0]['stack']==p['stack_b'];assert x[-1]['op']==y[-1]['op']=='p';assert all(e['op']!='p' for e in x[:-1]+y[:-1])
  same_control=all(e['pre']==g['pre'] and e['post']==g['post'] and e['op']==g['op'] for e,g in zip(x,y));bottom=all(e['stack'] and g['stack'] and e['stack'][0]==v and g['stack'][0]==w and e['stack'][1:]==g['stack'][1:] for e,g in zip(x,y));wa,wb=x[-1]['pg'],y[-1]['pg'];assert wa['xy']==wb['xy'] and wa['before']==wb['before'];assert [wa['value'],wb['value']]==[v,w]
  result.append({'a':p['a'],'b':p['b'],'byte':[v,w],'steps_to_p':len(x)-1,'same_control':same_control,'bottom_only_through_p':bottom,'p_pos':x[-1]['pos'],'p_xy':wa['xy'],'p_before':wa['before'],'p_values':[wa['value'],wb['value']],'post_stack_equal':x[-1]['post_stack']==y[-1]['post_stack'],'outputs':[counts[a[0]]['output'],counts[b[0]]['output']]})
 summary={'cases':len(cases),'ticks':sum(v['ticks'] for v in counts.values()),'pairs':len(result),'same_control':sum(r['same_control'] for r in result),'bottom_only_through_p':sum(r['bottom_only_through_p'] for r in result),'post_stack_equal':sum(r['post_stack_equal'] for r in result),'p_sites':dict(C.Counter(str(r['p_pos']) for r in result)),'p_cells':dict(C.Counter(str(r['p_xy']) for r in result)),'delays':[min(r['steps_to_p'] for r in result),max(r['steps_to_p'] for r in result)],'equal_outputs':sum(r['outputs'][0]==r['outputs'][1] for r in result)}
 out.write_text(json.dumps({'summary':summary,'pairs':result},ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main(*map(pathlib.Path,sys.argv[1:]))
