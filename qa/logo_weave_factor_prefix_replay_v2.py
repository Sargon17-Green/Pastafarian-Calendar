"""Verifikar la du-direciona trairo v2 per la 2120 pozitiva kontroli di v1."""
import hashlib
import sys
from pathlib import Path

def load_checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit('Falsa haketuro di ' + str(path))
    return data.decode('utf-8')

def build(path):
    source = path.read_text()
    head, tail = source.split('make "v ', 1)
    tests = ('make "v ' + tail).split('print (sentence [FW_2121]', 1)[0]
    if tests.count('print (sentence [FW_') != 2120:
        raise SystemExit('Nombro di kontroli ne valida')
    return head+'''load "qa/logo_weave_factor_prefix_v2.logo
to qa.fp.test :v :g :arg :decode
 localmake "x qa.fp.walk :v :g :arg :decode (qa.wx.mod.total :v)
 if emptyp :x [output []]
 if :decode [output first :x]
 output item 2 :x
end
load "qa/logo_weave_modular_crt_pilot.logo
'''+tests.replace('qa.fw.walk','qa.fp.test')+'print [FW_FIN]\nbye\n'

def main():
    mode, folder, target = sys.argv[1:]
    src = build(Path(folder)/'walk.logo')
    dst = Path(target)
    if mode=='preti':
        dst.mkdir(exist_ok=True)
        (dst/'walk.logo').write_text(src)
        return
    if mode!='kontrolo' or (dst/'walk.logo').read_text()!=src:
        raise SystemExit('Programo ne valida')
    ref = load_checked(Path('qa/evidence/weave-factor-20261212/walk.log'),
                       '511a1c405cc2a2e0e7ef106ae37dd8fc3d0e17ab4f34964d3d4a9ff44501b446')
    expected = ''.join(ref.splitlines(keepends=True)[:2120])+'FW_FIN\n'
    if (dst/'walk.log').read_text()!=expected:
        raise SystemExit('Rezulto ne konkordas')
    print('FP_KONKORDAS 2120')

if __name__=='__main__':
    main()
