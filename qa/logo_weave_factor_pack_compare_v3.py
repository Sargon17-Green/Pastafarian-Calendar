"""Komparo di la sama prefixo, chanjo nur di la tri privata multipliko-voki."""
from pathlib import Path
import hashlib
import json
import sys

def checked(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit('Nekonkordanta haketuro di ' + str(path))
    return data.decode('utf-8')

def driver():
    src = checked('actual/walk.logo', '8653743918faf99623d8bced538703619ffd62c7ab0049b7e8e52f4de82361aa')
    checked('actual/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7')
    checked('qa/logo_weave_factor_pack_v3.logo','f4f073a98d201286dc46c72e409093d8a4d86ac9a9679652d7cb19a71335e4fd')
    walk = checked('qa/logo_weave_factor_walk_v1.logo','fda1192548736b35cc7287a98b3d8521783e292accd442cdeb87d1885612f16a')
    prefix = checked('qa/logo_weave_factor_prefix_v2.logo','704e9c8b877bef68e4f6e9bb852e29c6c7e95053833d384313dbde4fcd31bf05')
    low = walk[walk.index('to qa.fw.lower '):walk.index('to qa.fw.walk ')]
    old = low+prefix
    if old.count('bi.mul ')!=3 or src.count('qa.fp.walk ')!=2:
        raise SystemExit('Nombro di voki ne valida')
    new = old.replace('bi.mul ','qa.fx.mul ').replace('qa.fw.lower ','qa.fx.lower ').replace('qa.fp.walk ','qa.fx.walk ')
    if new.replace('qa.fx.mul ','bi.mul ').replace('qa.fx.lower ','qa.fw.lower ').replace('qa.fx.walk ','qa.fp.walk ')!=old:
        raise SystemExit('Substituco ne inversebla')
    marker='load "qa/logo_weave_factor_prefix_v2.logo'
    return src.replace(marker,'load "qa/logo_weave_factor_pack_v3.logo\n'+new).replace('qa.fp.walk ','qa.fx.walk ')

def main():
    mode, dest = sys.argv[1:]
    dst = Path(dest)
    src = driver()
    if mode=='preti':
        dst.mkdir(exist_ok=True)
        (dst/'walk.logo').write_text(src)
        return
    if mode!='kontrolo' or (dst/'walk.logo').read_text()!=src:
        raise SystemExit('Mala programo')
    expected = checked('actual/walk.log','2d60a3d8392097f7091b9c824b703d52948517fa176e072bbb8401b1bf87fe75')
    if (dst/'walk.log').read_text()!=expected:
        raise SystemExit('La prefixo o la intervalo diferas')
    m = json.loads((dst/'walk.json').read_text())
    base = json.loads(Path('actual/walk.json').read_text())
    if not (m['code']==0 and 0<m['wall']<=180 and 0<m['rss']<2097152 and m['va']==2147483648 and base['code']==0):
        raise SystemExit('La mezuri ne esas valida')
    print(json.dumps(dict(driver=hashlib.sha256(src.encode()).hexdigest(),metrics=m,
                          ratio=base['wall']/m['wall'])))
    print('FX_KOMPARO_PASIS')

if __name__=='__main__':
    main()
