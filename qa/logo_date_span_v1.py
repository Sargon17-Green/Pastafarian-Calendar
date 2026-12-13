"""PC-BRANCH-LOGO-IDO. Izolar la kontrolo di la yaro kun integra registri."""
from pathlib import Path
import sys, json
import logo_date_limits_v1 as base
from logo_date_limits_v1 import B, fmt, sha
from logo_date_oracle_v1 import clean

if not __debug__: raise RuntimeError('Kontroli bezonata')
original=base.program

def make():
    source=original().split('to dl.check')[0]
    source+='''
to ds.test :year :rows :len :lens :word :names
  localmake "catalog (list 6 [1 1 1 1 1 1] [6 17 1 15 4 10] :rows :names)
  if not (qa.ml.domain :len (count :names)) [print [DS_DOMENO_ERORO] stop]
  localmake "s qa.dd.make :year :catalog :lens :word
  print (sentence [DS_LONGESO] :len (count :s))
end
'''
    for L in (251,252,253,5777,5778,5779,5780,5781):
        lengths=[L-246,123,123] if L<300 else [L-5658]+[123]*46
        assert sum(lengths)==L and min(lengths)>=4 and max(lengths)<=123
        ids=[6,17,1,15,4,10]
        names=list(range(len(lengths),0,-1))
        edges=[(i*L)//6 for i in range(7)]
        year=[B(5000),B(-3),B(3),B(0),B(L)]
        rows=[[ids[i],B(i-3),B(i-2),B(edges[i]+1),B(edges[i+1])] for i in range(6)]
        word=[i for i,n in enumerate(lengths,1) for _ in range(n)]
        assert len(word)==L
        source+='ds.test '+' '.join(map(fmt,[year,rows,L,lengths,word,names]))+'\n'
    return source+'bye\n'

def verify(d):
    t=json.loads((d/'time.json').read_text())
    assert t['exit']==0 and 0<t['wall']<t['cap']==600 and t['va']==2**31 and 0<t['rss']<2**21
    assert sha(make().encode())==sha((d/'driver.logo').read_bytes())==t['driver']
    assert sha((d/'native.log').read_bytes())==t['log']
    want=[(251,0),(252,9),(253,9),(5777,9),(5778,9),(5779,0),(5780,0),(5781,0)]
    assert clean((d/'native.log').read_text().splitlines())==[f'DS_LONGESO {n} {k}' for n,k in want]
    print('DS_LIMI_PASIS',len(want))

if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='exekutar':
        base.test(Path(sys.argv[2]),sys.argv[3],make)
    elif len(sys.argv)==3 and sys.argv[1]=='kontrolar':
        verify(Path(sys.argv[2]))
    else:raise ValueError('Uzez exekutar kun dosieruyo e UCBLogo o kontrolar kun dosieruyo')
