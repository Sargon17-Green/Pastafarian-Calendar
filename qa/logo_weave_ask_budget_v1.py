"""Mezurar la fazi di ASK exter la teksado. Nur QA, nula 24-aserta rezulto."""
from pathlib import Path
from hashlib import sha256
import json, resource, sys, subprocess, time

def sha(b):
    return sha256(b).hexdigest()

def read(p, digest):
    b=Path(p).read_bytes()
    assert sha(b)==digest, p
    return b.decode()

def line(s,tag):
    a=[x for x in s.splitlines() if x.startswith(tag+' ')]
    assert len(a)==1
    return a[0][len(tag)+1:]

def build():
    s=read('fzb/plena.logo','a4e379d92625986d63a40103c9ea72cfb86b7a2687b8249be3a316200b8cb15e')
    read('fzb/arit.logo','94097c405df5cb7af0d20f34ace12e65f9a8f511f95fcdd6eb4b12a65c47d8f7')
    read('fzb/komenco.logo','717e0f42512fb7a9a5c17de1e8907f9d5d8f85f5b421efe12ae366cb01edf16d')
    read('v3.logo','fbd164d3c2299303ce25b952882c372988da09ced3f6941a29197c116ae0249d')
    read('crt-cache.logo','92c267f9d27225494dae8939e9477b4e736a9bcc0866f14bdfe5f188c3bf7c4a')
    part='make "WX.ASK.N 0'
    assert s.count(part)==1
    s=s.replace(part,'load "qa/logo_weave_month_bin_v1.logo\n'+part)
    assert s.count('  wx.ask.require ')==24
    prefix=s.split('  localmake "result qa.wx.choose.weaving :ctx :lengths\n')[0]
    assert prefix.count('  wx.ask.require ')==10
    task=prefix+'''  localmake "stream monster.stage02.ask :ctx 4 32
  localmake "N qa.wx.dual :lengths 0
  if not (equalp (qa.fz.initial :lengths) :FZ.G) [print [FZ_ERORO] stop]
  print [FZ_RANGO]
  localmake "rank monster.stage02.choose.rank :stream :N
  print [FZ_ORAKLO]
  localmake "oracleRank nr.choose.rank :oracleStream :N
  print [FZ_KOMPARO]
  if :WX.ASK.FAIL [print [FZ_ERORO] stop]
  if not equalp :stream :oracleStream [print [FZ_ERORO] stop]
  if not bi.eq :rank :oracleRank [print [FZ_ERORO] stop]
  print sentence [FZ_CHECKS] :WX.ASK.N
  print sentence [FZ_FIRST] first :stream
  print sentence [FZ_STEP] last :stream
  print sentence [FZ_K] :monthCount
  print sentence [FZ_V] :lengths
  print sentence [FZ_N] :N
  print sentence [FZ_Q] :rank
  print sentence [FZ_REF] :oracleRank
  print sentence [FZ_CRT] :WX.CRT.HITS
  print (sentence [FZ_BIN] :fz.bin.new :fz.bin.hits :fz.bin.max)
  print [FZ_FIN]
end

wx.ask.run
bye
'''
    return s,task

assert sys.argv[1] in ('preti','mezurar','kontrolo')
fast=sys.argv[-1]=='fn'
d=Path('fzn' if fast else 'fzt')
complete,task=build()
if fast:
    read('qa/logo_weave_short_div_v1.logo','e69b5e7cc50f46a10d50fe49257f22f55e2b7527938bf065dc63a74e1986d636')
    original=read('proof/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7')
    a='localmake "raw bi.mag.divmod bi.digits bi.abs :a bi.digits :d'
    b=a.replace('bi.mag.divmod','qa.fn.divmod')
    assert original.count(a)==1
    new=original.replace(a,b)
    assert new.replace(b,a)==original
    if sys.argv[1]=='preti':
        with (d/'arit.logo').open('x') as f:f.write(new)
    else:
        assert (d/'arit.logo').read_text()==new
    oldhead='load "qa/logo_weave_leading_zero_v1.logo\nload "fzb/arit.logo\n'
    newhead='load "qa/logo_weave_short_div_v1.logo\nload "fzn/arit.logo\n'
    assert complete.startswith(oldhead) and task.startswith(oldhead)
    complete=newhead+complete[len(oldhead):]
    task=newhead+task[len(oldhead):]
marks=['WX_ASK_STEP REAL_SAUCE','WX_ASK_STEP MONTH_GEOMETRY','WX_ASK_STEP APPENDIX_A_ASK_4_32','FZ_RANGO','FZ_ORAKLO','FZ_KOMPARO','FZ_FIN']
va=2147483648
if sys.argv[1]=='preti':
    for p,s in [('plena.logo',complete),('walk.logo',task)]:
        with (d/p).open('x') as f:f.write(s)
elif sys.argv[1]=='mezurar':
    assert (d/'walk.logo').read_text()==task
    resource.setrlimit(resource.RLIMIT_AS,(va,va))
    times={}
    start=time.monotonic()
    with (d/'walk.log').open('xb') as f:
        proc=subprocess.Popen(['timeout','-k','5s','1198s','stdbuf','-oL','-eL',sys.argv[2],str(d/'walk.logo')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        for b in proc.stdout:
            f.write(b)
            f.flush()
            if f.tell()>120000:
                proc.terminate()
                raise RuntimeError('Ekiro tro longa')
            tag=b.decode().strip()
            if tag in marks:
                assert tag not in times
                times[tag]=time.monotonic()-start
                print(tag,times[tag],flush=True)
        code=proc.wait()
    stat=resource.getrusage(resource.RUSAGE_CHILDREN)
    m=dict(code=code,wall=time.monotonic()-start,cpu=stat.ru_utime+stat.ru_stime,rss=stat.ru_maxrss,va=va,marks=times)
    (d/'walk.json').write_text(json.dumps(m))
    assert code==0
else:
    assert sys.argv[1]=='kontrolo'
    assert (d/'walk.logo').read_text()==task and (d/'plena.logo').read_text()==complete
    m=json.loads((d/'walk.json').read_text())
    assert m['code']==0 and 0<m['wall']<=1200 and m['cpu']>0 and 0<m['rss']<2097152 and m['va']==va
    assert list(m['marks'])==marks
    nums=list(m['marks'].values())
    assert all(a<b for a,b in zip([0]+nums,nums+[m['wall']]))
    log=(d/'walk.log').read_text()
    reference=read('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e')
    stats=list(map(int,line(log,'FZ_BIN').split()))
    assert len(stats)==3 and min(stats)>0 and stats[2]<=5778
    pairs=[('FIRST','STREAM_FIRST'),('STEP','STREAM_STEP'),('K','MONTH_COUNT'),('V','LENGTHS'),('N','TOTAL'),('Q','RANK'),('REF','RANK'),('CRT','CRT_CACHE_HITS')]
    expected=marks[:-1]+['FZ_CHECKS 10']+['FZ_'+a+' '+line(reference,'WX_ASK_'+b) for a,b in pairs]+['FZ_BIN '+' '.join(map(str,stats)),marks[-1],'']
    assert log=='\n'.join(expected)
    print(json.dumps(dict(m=m,stats=stats,driver=sha(task.encode()),full=sha(complete.encode()),log=sha(log.encode()))))
    print('FZ_TEMPO_PASIS')
