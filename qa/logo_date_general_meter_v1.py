"""PC-BRANCH-LOGO-IDO. Mezurar komencala strato e prefixo dil sequanta."""
import json,math,sys
from pathlib import Path
from logo_date_oracle_v1 import sha,single,bi,parse,clean
from logo_date_limits_v1 import fmt,test
from logo_date_general_gate_v1 import files

if not __debug__: raise RuntimeError()
def vector():
    b=Path('d7/native.log').read_bytes()
    assert sha(b)=='b46794d21778c27fbf49b58f22bb93ddc9d314ff575b61b05f6b020e140cb411'
    v=single(b.decode().splitlines(),'DD_LONGESI')
    assert len(v)==45 and sum(v)==4244
    return v

def build():
    s=Path('qa/logo_date_general_weave_v1.logo').read_text().split('to qa.dg.choose')[0]
    a='  localmake "gs (list :x :one)'
    b='      setitem :u :a :x'
    assert s.count(a)==s.count(b)==1
    s=s.replace(a,a+'\n  print (sentence [DI_UNESMA] :n :x)')
    s=s.replace(b,b+'''
      if equalp (remainder repcount 128) 0 [print (sentence [DI_DUESMA] repcount :x)]
      if repcount = 512 [output :x]''')
    return ''.join('load "'+f+'\n' for f in files if f in ['src/exact_integer.logo','qa/logo_weave_factor_walk_v1.logo','qa/logo_weave_factor_pack_v3.logo'])+s+'print [DI_KOMENCO]\nmake "z qa.dg.start '+fmt(vector())+'\nprint [DI_FINO]\nbye\n'

def verify():
    p=Path('di')
    t=json.loads((p/'time.json').read_text())
    assert 0<t['wall']<t['cap']==600 and t['va']==2**31 and 0<t['rss']<2097152 and t['exit']==0
    assert t['driver']==sha((p/'driver.logo').read_bytes())==sha(build().encode())
    assert t['log']==sha((p/'native.log').read_bytes())
    log=clean((p/'native.log').read_text().splitlines())
    v=vector()
    m=v[-1]
    k=v[-2]
    n=sum(z-1 for z in v[:-1])
    assert log[0]=='DI_KOMENCO' and log[-1]=='DI_FINO' and len(log)==7
    a=single(log,'DI_UNESMA')
    assert a[0]==n and bi(a[1:])==math.comb(n+m-1,m-1)
    assert n-k+2>=512
    for step,line in enumerate(log[2:6],1):
        assert line.startswith('DI_DUESMA ')
        pnt,*digits=parse(line.split(' ',1)[1])
        assert pnt==128*step
        acc=sum(math.comb(u+k-2,k-2)*math.comb(u+k+m-2,m-1) for u in range(pnt))
        assert bi(digits)==acc
    print(json.dumps(dict(lasta=n+1,sequanta=n-k+2,mezurita=512,marki=5,wall=t['wall'],cpu=t['cpu'],rss=t['rss'])))
    print('DI_PREFIXO_PASIS')

if __name__=='__main__':
    if sys.argv[1]=='exekutar': test(Path('di'),sys.argv[2],build)
    elif sys.argv[1]=='kontrolar':verify()
    else:raise ValueError()
