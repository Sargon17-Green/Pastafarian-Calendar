"""Pordego por la dinamika transiro. Nula poziciono di aperto eniras Logo."""
import hashlib
import json
from pathlib import Path
import re
import sys

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def bi(n):
    digits = []
    while n:
        n, x = divmod(n, 10000)
        digits.append(str(x))
    return '[1 ['+' '.join(digits)+']]'

def main():
    mode, base, dest = sys.argv[1:]
    src = (Path(base)/'walk.logo').read_text()
    ref = Path('qa/evidence/weave-factor-20261212/walk.log').read_text()
    if digest(ref)!='511a1c405cc2a2e0e7ef106ae37dd8fc3d0e17ab4f34964d3d4a9ff44501b446':
        raise SystemExit('Referenco chanjita')
    if digest((Path(base)/'bi-optimized.logo').read_text())!='3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7':
        raise SystemExit('BI chanjita')
    start=src.index('make "v ')
    src=src[:start]+'''load "qa/logo_weave_factor_pack_v3.logo
load "qa/logo_weave_open_tail_v1.logo
load "qa/logo_weave_join_v1.logo
to fj.check :x :a :b
  localmake "z qa.ft.from :x 900
  localmake "y qa.ft.from bi.zero 900
  if not (qa.ft.ratio :z :y :a :b) [output []]
  output qa.ft.to :y
end
'''+src[start:]
    src=src.replace('qa.fw.walk :v :g ','qa.fj.walk :v :g ')
    src, n = re.subn(r'qa.fj.walk :v :g (\[[^\n]+?\]) "(true|false)',
                      lambda m:'qa.fj.'+('unrank' if m[2]=='true' else 'rank')+' :v :g '+m[1],src)
    if n!=1776:
        raise SystemExit('Mala nombro di voki')
    # Konservar la ses kontroli dil vektoro. La sequanta dek-un
    # uzas la nova publikala eniri kun explicita longi e pezi.
    src=src.replace('qa.fw.unrank [2 2] ','qa.fj.unrank [2 2] (qa.fw.start [2 2]) ')
    src=src.replace('qa.fw.rank [2 2] ','qa.fj.rank [2 2] (qa.fw.start [2 2]) ')
    src=src.replace('qa.fw.walk [2 2] [] [1 [1]] "true','qa.fj.walk [2 2] [] [1 [1]] "true 4')
    src=src.split('print [FW_FIN]')[0]
    ref=ref.split('FW_FIN')[0]
    # Transporto tra multa ciferi kun valoro B-1. B = 1 (mod 3).
    cases=0
    for k in [2,3,6,13,64,256,560]:
        y=2*10**(12*k)+1
        x,rem=divmod(4*y,3)
        assert rem==0
        cases+=1
        src+=f'print (sentence [FJ_{k}] (list (fj.check {bi(x)} 3 4)))\n'
        ref+=f'FJ_{k} {bi(y)}\n'
    src+='print [FJ_FIN]\nbye\n'
    ref+='FJ_FIN\n'
    d=Path(dest)
    if mode=='preti':
        d.mkdir(exist_ok=True)
        (d/'walk.logo').write_text(src)
        return
    if mode!='kontrolo' or src!=(d/'walk.logo').read_text():
        raise SystemExit('Mala programo')
    got=(d/'walk.log').read_text()
    if got!=ref:
        for i,(a,b) in enumerate(zip(got.splitlines(),ref.splitlines())):
            if a!=b:
                print(i+1,a[:100],b[:100])
                break
        raise SystemExit('Rezulto diferas')
    m=json.loads((d/'walk.json').read_text())
    if not (m['code']==0 and 0<m['wall']<=180 and 0<m['rss']<2097152 and m['va']==2147483648 and m['cpu']>0):
        raise SystemExit('Limito o kodo ne valida')
    print(json.dumps(dict(previous=2138,carry=cases,checks=2138+cases,log=digest(got),driver=digest(src),metrics=m)))
    print('FJ_PASIS')

if __name__=='__main__':
    main()
