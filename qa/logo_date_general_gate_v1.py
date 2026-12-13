"""PC-BRANCH-LOGO-IDO. Nula vorto, N, rango o koeficiento en la Native-eniro."""
from pathlib import Path
import sys, json
from logo_date_limits_v1 import test,fmt
from logo_date_oracle_v1 import sha,parse,single,bi,choose,query,clean
if not __debug__:raise RuntimeError()
cases=[[4,4],[123,123,6],[6,123,123],[42]*6,[32,31,30,33,32,30,31,33]]
bad=[[],[3,4],[124,4],[4]*48,[123]*47,[123]*46+[121],[4,'4.5']]
files=['src/exact_integer.logo','src/monster_bootstrap.logo','src/stage02_boundary.logo','src/stage02_context.logo','src/stage02_ask.logo',
       'src/stage02_choose_short.logo','qa/logo_choose_wide_limb_candidate_v3.logo','qa/logo_choose_rank_candidate.logo',
       'qa/logo_ask21_cutlet_candidate.logo','qa/logo_weave_factor_walk_v1.logo','qa/logo_weave_factor_pack_v3.logo',
       'dg/v3.logo','qa/logo_date_general_weave_v1.logo']
def sauce():
    raw=Path('d7/native.log').read_bytes()
    assert sha(raw)=='b46794d21778c27fbf49b58f22bb93ddc9d314ff575b61b05f6b020e140cb411'
    return single(raw.decode().splitlines(),'DK_SAUCO')
def build():
    assert sha(Path('dg/v3.logo').read_bytes())=='fbd164d3c2299303ce25b952882c372988da09ced3f6941a29197c116ae0249d'
    bowls,order=sauce()
    body=''.join('load "'+s+'\n' for s in files)
    body+='make "ctx [[status SAUCE_ONLY] [sauceBowls '+fmt(bowls)+'] [sauceOrder46 '+fmt(order)+']]\n'
    for i,v in enumerate(cases):
        body+='print (sentence [DG_KAZO] '+str(i)+' (qa.dg.choose :ctx '+fmt(v)+') :fm.hits :fm.misses)\n'
    for v in bad:
        if v==[4,'4.5']:t='[4 4.5]'
        else:t=fmt(v)
        body+='print sentence [DG_REFUZO] (emptyp qa.dg.choose :ctx '+t+')\n'
    return body+'print sentence [DG_REFUZO] (emptyp qa.dg.choose [] [4 4])\nprint [DG_FINO]\nbye\n'

def verify(d):
    t=json.loads((d/'time.json').read_text())
    assert t['exit']==0 and 0<t['wall']<t['cap']==600 and t['va']==2**31 and 0<t['rss']<2**21 and t['cpu']>0
    assert sha(build().encode())==sha((d/'driver.logo').read_bytes())==t['driver']
    assert sha((d/'native.log').read_bytes())==t['log']
    a=clean((d/'native.log').read_text().splitlines())
    raw,order=sauce()
    flow=query(list(map(bi,raw)),order,4,32)
    out=[]
    for i,v in enumerate(cases):
        assert a[i].startswith('DG_KAZO ')
        j,f,n,q,word,hits,misses=parse(a[i][8:])
        assert j==i and (bi(f[0]),f[1])==flow and len(word)==hits==sum(v) and misses==0
        assert choose(flow,bi(n))==bi(q)
        out.append(dict(v=v,N=str(bi(n)),q=str(bi(q)),w=[x-1 for x in word]))
    assert a[len(cases):]==['DG_REFUZO true']*(len(bad)+1)+['DG_FINO']
    print(json.dumps(out))
if __name__=='__main__':
    if sys.argv[1]=='exekutar':test(Path('dg'),sys.argv[2],build)
    elif sys.argv[1]=='kontrolar':verify(Path('dg'))
    else: raise ValueError()
