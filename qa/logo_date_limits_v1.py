"""PC-BRANCH-LOGO-IDO. Artificala limiti di la dato, izolite de SAUCE e ASK."""
import hashlib, json, resource, subprocess, sys, time
from pathlib import Path
from logo_date_oracle_v1 import catalogs, clean, unpack, sha

if not __debug__:
    raise RuntimeError('Kontroli bezonata')
PINS={
  "src/exact_integer.logo": "f2c1a8aa5822423402cd5825255891183f0fc83c",
  "src/source_language_catalog.logo": "1e1bdde9c0c49cf14f0a51de8e16fb37f69b7625",
  "src/stage02_context.logo": "f8451359e6ddcf38bb823ff2b78c9acbfbcf7830",
  "qa/logo_real_sauce_candidate.logo": "d00b7507f3d36d56bde6e22209dfb3ee1688a874",
  "qa/logo_month_geometry_candidate_v2.logo": "99e8c1477500d997ab3f8885c54f699b96d04ac8",
  "qa/logo_cutlet_partition_candidate.logo": "a5397270fdba58b364b5ff37bd07168662f17e4e",
  "qa/logo_final_date_names_candidate.logo": "ec5271945286741866cc5ae7dd0ca4ddf1a89d24",
  "qa/logo_weave_lexicographic_candidate_v1.logo": "0c8ee24cb04f9ac9528c8b01567538bca4a52792",
  "qa/logo_date_catalog_v1.logo": "f86836ba6b9a8b49a9d0aa33f0b92bc3544724a7",
  "qa/logo_date_five_v1.logo": "2820bf25e2129c88a30fab2cd0c1004d83bcc705"
}
VA=2**31
CAP=600

def fmt(a):
    if isinstance(a,int): return str(a)
    return '['+' '.join(map(fmt,a))+']'

def B(x):
    if not x: return [0,[0]]
    d=[]
    n=abs(x)
    while n:
        n,r=divmod(n,10000)
        d.append(r)
    return [1 if x>0 else -1,d]

def cases():
    # Preciza BI aritmetiko tra zero e kun pli kam 127 biti.
    yield 252,-126,0,[6,123,123]
    yield 252,-(10**57+15),-10**42,[68]+[4]*46
    yield 5778,10**53-8,10**49+1,[120]+[123]*46
    # Artificala integri kun valida monato-sumo ma nevalida yaro.
    yield 251,-1,1,[5,123,123]
    for z in (5779,5780,5781):
        yield z,1,1,[z-46*123]+[123]*46

def program():
    code=''
    for path,h in PINS.items():
        raw=Path(path).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==h
        code+='load "'+path+'\n'
    code+='''
to dl.check :span :year :table :lengths :word :mnames :expected
  localmake "parts [1 1 1 1 1 1]
  localmake "ids [6 17 1 15 4 10]
  localmake "rows qa.dk.records :table :year :parts :ids
  if not :expected [
    if not emptyp :rows [print [DL_ERORO_REGISTRI] stop]
    if not (qa.ml.domain :span (count :lengths)) [print [DL_ERORO_DOMENO] stop]
    localmake "test (list 6 :parts :ids [] :mnames)
    if not emptyp (qa.dd.make :year :test :lengths :word) [print [DL_ERORO_YARO] stop]
    print sentence [DL_REFUZO] :span
    stop
  ]
  localmake "cat (list 6 :parts :ids :rows :mnames)
  localmake "s qa.dd.make :year :cat :lengths :word
  if emptyp :s [print [DL_ERORO_STRUKTURO] stop]
  localmake "idx qa.dd.index :s
  if emptyp :idx [print [DL_ERORO_INDICO] stop]
  if not emptyp (qa.dd.date :idx (item 4 :year)) [print [DL_ERORO_ANTE] stop]
  if not emptyp (qa.dd.date :idx (bi.add (last :year) (bi.small 1))) [print [DL_ERORO_POS] stop]
  localmake "swap sentence (list (item 2 :word) (first :word)) (butfirst butfirst :word)
  if not emptyp (qa.dd.index (qa.dd.make :year :cat :lengths :swap)) [print [DL_ERORO_APERTO] stop]
  localmake "swap sentence (butlast butlast :word) (list (last :word) (last butlast :word))
  if not emptyp (qa.dd.index (qa.dd.make :year :cat :lengths :swap)) [print [DL_ERORO_KLOZO] stop]
  repeat :span [
    localmake "day bi.add (item 4 :year) (bi.small repcount)
    print (sentence [DL_DIO] repcount (qa.dd.date :idx :day))
  ]
  print (sentence [DL_FINO] :span (count :mnames))
end
'''
    for span,start,year,lengths in cases():
        assert sum(lengths)==span and min(lengths)>=4 and max(lengths)<=123
        m=len(lengths)
        ids=list(range(1,m+1))
        word=ids+[j for j,n in enumerate(lengths,1) for _ in range(n-2)]+ids
        assert len(word)==span
        table=[[i-3,B(start+i*span//6)] for i in range(7)]
        rec=[B(year),B(-3),B(3),B(start),B(start+span)]
        code+='dl.check '+str(span)+' '+' '.join(map(fmt,[rec,table,lengths,word,list(reversed(ids))]))+' "'+('true' if 252<=span<=5778 else 'false')+'\n'
    return code+'bye\n'

def test(d,exe,build=program):
    src=build()
    d.mkdir(exist_ok=True)
    assert not (d/"driver.logo").exists() and not (d/"native.log").exists()
    f=d/'driver.logo'
    f.write_text(src)
    resource.setrlimit(resource.RLIMIT_AS,(VA,VA))
    t=time.monotonic()
    with (d/'native.log').open('xb') as out:
        p=subprocess.run(['timeout','-k','5s',str(CAP)+'s','stdbuf','-oL','-eL',exe,str(f)],stdout=out,stderr=subprocess.STDOUT)
    v=resource.getrusage(resource.RUSAGE_CHILDREN)
    data=dict(wall=time.monotonic()-t,cpu=v.ru_utime+v.ru_stime,rss=v.ru_maxrss,exit=p.returncode,
              va=VA,cap=CAP,driver=sha(f.read_bytes()),log=sha((d/'native.log').read_bytes()),logo=sha(Path(exe).read_bytes()))
    (d/'time.json').write_text(json.dumps(data)+'\n')
    print(data)

def verify(d):
    t=json.loads((d/'time.json').read_text())
    assert t['exit']==0 and t['va']==VA and t['cap']==CAP and 0<t['wall']<CAP
    assert t['cpu']>0 and 0<t['rss']<VA//1024
    assert t['driver']==sha((d/'driver.logo').read_bytes())==sha(program().encode())
    assert t['log']==sha((d/'native.log').read_bytes())
    lines=iter(clean((d/'native.log').read_text().splitlines()))
    c,m=catalogs()
    n=reject=groups=0
    for span,start,y,lengths in cases():
        if not 252<=span<=5778:
            assert next(lines)=='DL_REFUZO '+str(span)
            reject+=1
            continue
        groups+=1
        assert span%6==0
        k=len(lengths)
        for i in range(1,span+1):
            if i<=k: j,day=i,1
            elif i>span-k:
                j=i-span+k
                day=lengths[j-1]
            else:
                p=i-k
                j=1
                while p>lengths[j-1]-2:
                    p-=lengths[j-1]-2
                    j+=1
                day=p+1
            a,b=divmod(i-1,span//6)
            wanted=(i,y,c[[6,17,1,15,4,10][a]],b+1,m[k+1-j],day)
            line=next(lines)
            assert line.startswith('DL_DIO ') and unpack(line)==wanted,(line,wanted)
            n+=1
        assert next(lines)==f'DL_FINO {span} {k}'
    assert next(lines,None) is None and (n,reject,groups)==(6282,4,3)
    print('DL_LIMITI_PASIS',n,reject,groups)

if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='exekutar':test(Path(sys.argv[2]),sys.argv[3])
    elif len(sys.argv)==3 and sys.argv[1]=='kontrolar':verify(Path(sys.argv[2]))
    else:raise ValueError('Uzez exekutar kun dosieruyo e UCBLogo o kontrolar kun dosieruyo')
