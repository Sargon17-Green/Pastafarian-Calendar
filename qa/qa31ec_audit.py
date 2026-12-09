#!/usr/bin/env python3
"""QA31EC: сакталган издердин ар бир аткарылган чекитиндеги абалды салыштыруу."""
import collections as C, gzip, hashlib, io, json, pathlib, resource, sys, zipfile
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,)*2)
resource.setrlimit(resource.RLIMIT_CPU,(60,65))
H=lambda b:hashlib.sha256(b).hexdigest()
PIN='b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e'
N={'15925764543':'a368fff5c1d7bde7db5d9f9ccf860223cebe5649cc425fe90c181f7ce3dda3e2','15929599297':'b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f'}
SITES={(950,1335),(1471,100),(1430,1293)}
ROOT=(152,26)
def verify(z):
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 m=dict((n.removeprefix('./'),h) for h,n in (l.split(maxsplit=1) for l in z.read('SHA256SUMS').decode().splitlines()))
 assert set(m)==set(z.namelist())-{'SHA256SUMS'} and all(H(z.read(n))==h for n,h in m.items());return len(m)
def pop(s):return s.pop() if s else 0
def take(s,n):assert 0<=n<=16;return [pop(s) for _ in range(n)]
def input_step(raw,cursor,eof,s,d):
 if len(d['post_stack'])==len(s)+1:
  assert cursor<len(raw) and d['post_stack'][-1]==raw[cursor] and not eof
  s.append(raw[cursor]);return cursor+1,eof
 assert cursor==len(raw) and d['post']['delta']==[-x for x in d['pre']['delta']]
 return cursor,True
def local(d,s,frames,off,mem,raw,cursor,eof,out,phase):
 v=d[phase];return (tuple(v['pos']),tuple(v['delta']),tuple(off),v['invert'],v['queue'],v['string'],tuple(s),tuple(map(tuple,frames)),mem,cursor,raw[cursor:],eof,tuple(out))
def events(z,n,r):
 b=z.read(n);assert H(b)==r['trace_sha256'];assert r['source_git_blob']=='7418e1ec5fe88fe5c14b75710dea2d5607527f28' and r['source_sha256']=='a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137' and r['runtime_sha256']=='e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac';assert r['project_id']=='PC-BRANCH-BEFUNGE98-KYRGYZ' and r['branch']=='qa-befunge98-stage1-order-isolation-20261008' and r['stage1_accepted'] is False
 with gzip.GzipFile(fileobj=io.BytesIO(b)) as f:
  for l in f:yield json.loads(l)
def replay(z,n,r,targets,record):
 raw=bytes.fromhex(r['raw_hex']);assert raw==z.read(r['case']+'/input.txt');s=[];frames=[];off=(0,0);m=[32]*len(targets);cursor=0;eof=False;out=[];ticks=0;cnt=C.Counter();prev=None;last_read=None;mid=tuple(m);root_count=0
 for d in events(z,n,r):
  ticks+=1;assert d['tick']==ticks;pre=d['pre'];post=d['post'];op=chr(d['raw']);pos=tuple(pre['pos']);cnt[op]+=1
  assert s==d['stack'] and tuple(pre['offset'])==off and not any(pre[k] for k in ('string','queue','invert'))
  if pos in targets:assert d['raw']==m[targets[pos]]
  record('pre',pos,op,ticks,local(d,s,frames,off,mid,raw,cursor,eof,out,'pre'),last_read,prev)
  if post is None:assert op=='@' and ticks==r['ticks'];continue
  if op in '0123456789abcdef':s.append(int(op,16))
  elif op in '+-*`/%':
   b,a=pop(s),pop(s);s.append({'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,'`':lambda:int(a>b),'/':lambda:a//b if b else 0,'%':lambda:a%b if b else 0}[op]())
  elif op=='!':s.append(int(not pop(s)))
  elif op==':':a=pop(s);s.extend((a,a))
  elif op=='\\':b,a=pop(s),pop(s);s.extend((b,a))
  elif op=='.':out.append(pop(s))
  elif op in '$j_|':pop(s)
  elif op in 'xw':
   b,a=pop(s),pop(s)
   if op=='x':assert post['delta']==[a,b]
  elif op in 'pg':
   b,a=pop(s),pop(s);xy=(a+off[0],b+off[1]);p=d['pg'];assert tuple(p['xy'])==xy and xy in targets;ix=targets[xy];assert p['before']==m[ix]
   if op=='p':
    v=pop(s);assert p['after']==p['value']==v;m[ix]=v;mid=tuple(m)
   else:assert p['after']==m[ix] and p['value'] is None;s.append(m[ix])
  elif op=='~':
   old=cursor;cursor,eof=input_step(raw,cursor,eof,s,d);last_read=(old,raw[old] if cursor>old else None,ticks)
  elif op=='{':
   v=pop(s);b=[]
   if v>0:b=take(s,v)[::-1]
   elif v<0:s.extend(take(b,-v)[::-1])
   s.extend(off);frames.append(s);s=b;off=tuple(x+y for x,y in zip(pos,pre['delta']))
  elif op=='u':
   v=pop(s);assert frames;b=frames[-1]
   if v>0:s.extend(take(b,v))
   elif v<0:b.extend(take(s,-v))
  elif op=='}':
   assert frames;b=frames.pop();y,x=pop(b),pop(b);off=(x,y);v=pop(s)
   if v>0:b.extend(take(s,v)[::-1])
   elif v<0:take(b,-v)
   s=b
  elif op=='k':
   assert pos==(1475,101) and pop(s)==1 and tuple(post['pos'])==(1476,101);b,a=pop(s),pop(s);s.append(a+b)
  else:assert op in '><^v#[]r',op
  assert s==d['post_stack'] and tuple(post['offset'])==off,(r['case'],ticks,op)
  if op=='p' and pos==ROOT:
   root_count+=1;record('root_post',pos,op,ticks,local(d,s,frames,off,mid,raw,cursor,eof,out,'post'),last_read,prev)
  prev=(pos,op,tuple(pre['delta']))
 assert ticks==r['ticks'] and not frames and cursor==len(raw) and eof and list(map(str,out))==r['output'];return dict(ticks=ticks,ops=dict(cnt),root_posts=root_count,input_bytes=cursor,outputs=out)
def main():
 path=pathlib.Path(sys.argv[1]);assert H(path.read_bytes())==PIN
 # Так ачкычтар: хэш кагылышы теңдик катары кабыл алынбайт.
 # Ар бир абал үчүн мурдагы учурлардын санын жана биринчи кадамын сактоо.
 memory_pool={};state_index={};coarse=C.defaultdict(set);positions=C.defaultdict(set);case_rows={};pairs=C.Counter();pair_sites=C.defaultdict(set);examples={};roots=[];counts=C.Counter();route={};allcases=[];tot=0;projection=None
 with zipfile.ZipFile(path) as outer:
  manifests={'outer':verify(outer)};projection=json.loads(outer.read('source_projection.json'));assert projection['initial_value']==32
  targets={tuple(map(int,x.split(','))):i for i,x in enumerate(projection['initial'].split())};assert len(targets)==41
  for aid,pin in N.items():
   b=outer.read('github-actions-artifact-'+aid+'.zip');assert H(b)==pin
   with zipfile.ZipFile(io.BytesIO(b)) as z:
    verify(z)
    for n in sorted(z.namelist()):
     if not n.endswith('/trace.jsonl.gz'):continue
     case=n.split('/')[0];r=json.loads(z.read(case+'/candidate_receipt.json'))
     if case in ('two_field_eof','two_field_lf'):continue
     def coarse_record(phase,pos,op,tick,key,last_read,prev):
      coarse[(key[8],*key[9:])].add(case)
     replay(z,n,r,targets,coarse_record)
  shared_coarse={k for k,v in coarse.items() if len(v)>1}
  print('coarse',len(coarse),'shared',len(shared_coarse),flush=True)
  for aid,pin in N.items():
   b=outer.read('github-actions-artifact-'+aid+'.zip');assert H(b)==pin
   with zipfile.ZipFile(io.BytesIO(b)) as z:
    manifests[aid]=verify(z)
    for n in sorted(z.namelist()):
     if not n.endswith('/trace.jsonl.gz'):continue
     case=n.split('/')[0];r=json.loads(z.read(case+'/candidate_receipt.json'));assert case==r['case'] and case not in allcases;allcases.append(case)
     if case in ('two_field_eof','two_field_lf'):continue
     caseid=len(case_rows);case_rows[case]=None;raw=bytes.fromhex(r['raw_hex'])
     def record(phase,pos,op,tick,key,last_read,prev):
      nonlocal tot
      if phase=='pre':positions[pos].add(caseid);tot+=1
      # Бирдей 41 уячанын векторун бүтүн ID менен алмаштыруу.
      mem=key[8];mid=memory_pool.setdefault(mem,len(memory_pool));key=key[:8]+(mid,)+key[9:];k=(phase,pos,op,key)
      if phase=='root_post':roots.append((case,tick,key,last_read))
      if (mem,*key[9:]) not in shared_coarse:return
      # Салыштырылган абалдын фазасы жана бүткүл талаалары так бирдей болушу керек.
      bucket=state_index.get(k)
      if bucket is None:state_index[k]={caseid:[1,tick,last_read,prev]};return
      for other,(num,ot,ol,opr) in bucket.items():
       if other==caseid:continue
       cat='root_post' if phase=='root_post' else ('old_checkpoints' if pos in SITES else 'other_pre')
       counts[cat]+=num;pair=(other,caseid,cat);pairs[pair]+=num;pair_sites[pair].add(pos)
       if pair not in examples:examples[pair]={'a_tick':ot,'b_tick':tick,'pos':pos,'op':op,'a_last_read':ol,'b_last_read':last_read,'a_prev':opr,'b_prev':prev,'cursor':key[9],'eof':key[11],'remaining_hex':key[10].hex(),'output':key[12]}
      if caseid in bucket:bucket[caseid][0]+=1
      else:bucket[caseid]=[1,tick,last_read,prev]
     case_rows[case]=replay(z,n,r,targets,record)
     print(case,case_rows[case]['ticks'],len(state_index),flush=True)
 assert len(allcases)==20 and len(case_rows)==18 and tot==sum(v['ticks'] for v in case_rows.values())==721743
 # Түпкү p жазуудан кийинки дал келүүлөрдө акыркы чыныгы окуу айырмаланабы?
 root_pairs=[]
 for i,(ca,ta,ka,ra) in enumerate(roots):
  for cb,tb,kb,rb in roots[i+1:]:
   if ca!=cb and ka==kb:root_pairs.append(dict(a=ca,b=cb,a_tick=ta,b_tick=tb,a_read=ra,b_read=rb,changed_read=ra[:2]!=rb[:2]))
 names=list(case_rows);result=dict(project='PC-BRANCH-BEFUNGE98-KYRGYZ',archive_sha=PIN,manifests=manifests,case_rows=case_rows,ticks=tot,distinct_pre_positions=len(positions),shared_pre_positions=sum(len(v)>1 for v in positions.values()),all18_pre_positions=sum(len(v)==18 for v in positions.values()),distinct_memory_vectors=len(memory_pool),coarse_keys=len(coarse),shared_coarse_keys=len(shared_coarse),distinct_filtered_state_keys=len(state_index),matching_event_pairs=dict(counts),matching_case_pairs=[dict(a=names[a],b=names[b],category=c,count=v,distinct_sites=len(pair_sites[a,b,c]),example=examples[a,b,c]) for (a,b,c),v in pairs.items()],root_posts=len(roots),root_matches=root_pairs,scope='Сакталган бир IP издери; 41 жазылган уяча, толук стек/SOSS, багыт, жылыш, желектер, кириш курсору жана калдыгы, EOF, чыгаруу тарыхы. Көрүнбөгөн аткаргыч абалы жана глобалдык жеткиликтүүлүк далилденбейт.')
 pathlib.Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('case_rows','matching_case_pairs','root_matches')});print('root_matches',len(root_pairs),'changed',sum(x['changed_read'] for x in root_pairs))
if __name__=='__main__':main()
