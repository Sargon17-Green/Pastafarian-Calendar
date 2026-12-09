#!/usr/bin/env python3
"""QA31EC: чийки изден өзүнчө абал салыштыруусу жана терс көзөмөлдөр."""
import collections as C,gzip,hashlib,io,json,pathlib,resource,sys,zipfile
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,)*2);resource.setrlimit(resource.RLIMIT_CPU,(60,65))
def checkzip(z):
 assert z.testzip() is None
 names=z.namelist();assert len(set(names))==len(names)
 entries=[l.split(maxsplit=1) for l in z.read('SHA256SUMS').decode().splitlines()];assert len(entries)==len(names)-1 and {n.removeprefix('./') for h,n in entries}==set(names)-{'SHA256SUMS'}
 assert all(hashlib.sha256(z.read(n.removeprefix('./'))).hexdigest()==h for h,n in entries)
def scan(z,case,coords):
 r=json.loads(z.read(case+'/candidate_receipt.json'));data=z.read(case+'/trace.jsonl.gz');assert hashlib.sha256(data).hexdigest()==r['trace_sha256'];raw=z.read(case+'/input.txt');assert raw.hex()==r['raw_hex'];mem={c:32 for c in coords};p=0;eof=False;output=[];frames=[];prev=None;last=None
 for tick,line in enumerate(gzip.GzipFile(fileobj=io.BytesIO(data)),1):
  d=json.loads(line);assert d['tick']==tick;v=d['pre'];s=d['stack'];q=d['post'];t=d['post_stack'];op=chr(d['raw']);pos=tuple(v['pos']);assert not any(v[k] for k in ('invert','queue','string'))
  def snapshot(v,s):
   return (tuple(sorted(mem.items())),p,raw[p:],eof,tuple(output)),(tuple(v['pos']),tuple(v['delta']),tuple(v['offset']),v['invert'],v['queue'],v['string'],tuple(s),tuple(map(tuple,frames)))
  yield 'pre',pos,op,tick,*snapshot(v,s),last
  if q is None:assert op=='@' and tick==r['ticks'];continue
  if op=='p':
   a=d['pg'];c=tuple(a['xy']);assert c in mem and a['before']==mem[c] and a['after']==a['value'];mem[c]=a['after']
  elif op=='g':a=d['pg'];assert a['before']==a['after']==mem[tuple(a['xy'])]
  elif op=='~':
   if len(t)==len(s)+1:assert p<len(raw) and t[-1]==raw[p];last=(p,raw[p]);p+=1
   else:assert p==len(raw);eof=True;last=(p,None)
  elif op=='.':output.append(s[-1] if s else 0)
  elif op=='{':
   # Төмөнкү стек түздөн-түз pre сүрөтүнөн түзүлөт.
   n=s[-1] if s else 0;rest=list(s[:-1]);assert abs(n)<=16
   if n>0:rest=rest[:-min(n,len(rest))] if rest else []
   elif n<0:rest.extend([0]*-n)
   frames.append(rest+list(v['offset']))
  elif op=='u':
   n=s[-1] if s else 0;assert frames and abs(n)<=16
   if n>0:
    old=frames[-1];frames[-1]=old[:-min(n,len(old))] if old else []
   elif n<0:
    rest=s[:-1];frames[-1].extend(list(reversed(rest[-(-n):]))+[0]*max(0,-n-len(rest)))
  elif op=='}':assert frames;frames.pop()
  if op=='p' and pos==(152,26):yield 'root_post',pos,op,tick,*snapshot(q,t),last
 assert tick==r['ticks'] and not frames and eof and p==len(raw) and list(map(str,output))==r['output']
def main():
 root=pathlib.Path(sys.argv[1]);ref=json.loads(pathlib.Path(sys.argv[2]).read_text());assert hashlib.sha256(root.read_bytes()).hexdigest()==ref['archive_sha'];archives=[];cases=[]
 with zipfile.ZipFile(root) as z:
  checkzip(z);pr=json.loads(z.read('source_projection.json'));coords={tuple(map(int,v.split(','))) for v in pr['initial'].split()};assert len(coords)==41
  for n in z.namelist():
   if n.endswith('.zip'):
    q=zipfile.ZipFile(io.BytesIO(z.read(n)));checkzip(q);archives.append(q)
    for m in q.namelist():
     if m.endswith('/trace.jsonl.gz'):
      case=m.split('/')[0]
      if case not in ('two_field_eof','two_field_lf'):cases.append((q,case))
  # Ар бир coarse абал кайсы учурларда болгонун саноо, андан кийин бирдей coarse абалдарды гана так салыштыруу.
  coarse=C.defaultdict(set);pos=C.defaultdict(set);roots=0;ticks=0
  for z,case in cases:
   for phase,xy,op,tick,c,l,last in scan(z,case,coords):
    coarse[c].add(case)
    if phase=='pre':pos[xy].add(case);ticks+=1
    else:roots+=1
  shared={c for c,v in coarse.items() if len(v)>1};groups=C.defaultdict(C.Counter);filtered=0
  for z,case in cases:
   for phase,xy,op,tick,c,l,last in scan(z,case,coords):
    if c in shared:groups[(phase,xy,op,c,l)][case]+=1;filtered+=1
  matches=sum(sum(a*b for i,a in enumerate(v.values()) for b in list(v.values())[i+1:]) for v in groups.values());assert matches==0
  assert (len(cases),ticks,roots,len(pos),sum(len(v)>1 for v in pos.values()),sum(len(v)==18 for v in pos.values()),len(coarse),len(shared),len(groups))==(18,ref['ticks'],ref['root_posts'],ref['distinct_pre_positions'],ref['shared_pre_positions'],ref['all18_pre_positions'],ref['coarse_keys'],ref['shared_coarse_keys'],ref['distinct_filtered_state_keys'])
  # Оң жана терс көзөмөл: так бирдей ачкыч өтөт; ар бир өзүнчө талаа өзгөрсө четке кагылат.
  baseline=next(iter(groups));phase,xy,op,c,l=baseline
  assert baseline==(phase,xy,op,c,l)
  rejected=0
  for i in range(len(c)):
   altered=c[:i]+(('өзгөртүү',),)+c[i+1:];assert (phase,xy,op,altered,l)!=baseline;rejected+=1
  for i in range(len(l)):
   altered=l[:i]+(('өзгөртүү',),)+l[i+1:];assert (phase,xy,op,c,altered)!=baseline;rejected+=1
  print(json.dumps(dict(cases=len(cases),ticks=ticks,root_posts=roots,shared_coarse=len(shared),filtered_events=filtered,exact_keys=len(groups),cross_case_matches=matches,positive_control=1,field_difference_controls=rejected),ensure_ascii=False))
if __name__=='__main__':main()
