"""PC-BRANCH-LOGO-IDO. Preparar izolita QA sen reproduktar la preiranta Native-provi."""
from pathlib import Path
import re, sys
from logo_date_oracle_v1 import sha, single, parse, check_local, mutations

if not __debug__:
    raise RuntimeError("Kontroli bezonata")

def checked(path,h):
    b=Path(path).read_bytes()
    assert sha(b)==h, path
    return b.decode()

def literal(a):
    if type(a) is int: return str(a)
    assert type(a) is list
    return '['+' '.join(map(literal,a))+']'

def fixture():
    # La du proceduri pri la pordegi venas rekte de la akceptita arkivo.
    body=checked('yr/driver.logo','ad83239a8b681340c852e556096992a89fb4b6dce0cb1e38837b963d34ec583c')
    start=body.index('to y.candidate.table')
    end=body.index('\nend\n',body.index('to y.oracle.seed',start))+5
    gates=body[start:end]
    ref=checked('test/normative_reference.logo','851eb3812cabe6e89e5bb548e32c98968f7182970319346b66973c23b1aced8f')
    start=ref.index('  localmake "cutlets nr.structure.cutlets :structure',ref.index('to nr.calendar.date '))
    tail=ref[start:ref.index('\nend\n',start)+5]
    assert 'nr.count.month.occurrences' in tail and 'nr.find.cutlet' in tail
    return gates+'to dd.reference :year :structure :targetDay\n'+tail

def driver(p):
    header=checked(p,'27f141a7ae8fe05c2d500ff495ba17b5de8b81114ea3abd5541082bf0a1556c5').split('make "WX.ASK.N 0')[0]
    header=''.join(s+'\n' for s in header.splitlines() if s.startswith('load "'))
    header+='load "src/source_language_catalog.logo\n'
    for t in ('cutlet_partition_candidate','ask21_cutlet_candidate','gate_year_candidate',
              'final_date_names_candidate','date_catalog_v1','date_catalog_gate_v1',
              'date_five_v1','date_five_gate_v1','date_assembly_v1','date_assembly_gate_v1'):
        header+='load "qa/logo_'+t+'.logo\n'
    paths=[s[6:] for s in header.splitlines()]
    assert len(paths)==len(set(paths)) and all(Path(p).is_file() for p in paths)
    for tag in ('assembly','catalog','five'):
        code=Path('qa/logo_date_'+tag+'_v1.logo').read_text()
        assert not re.search(r'nr\.(?!foundation\b)|:DF\.|:Y\.|dd\.reference|nr\.gate\.ensure',code,re.I)
    return header+fixture()+'''
to df.run
  localmake "table dk.gates
  if :DK.BAD [stop]
  localmake "actual qa.df.assemble :table nr.foundation
  if emptyp :actual [print [DF_ERORO] stop]
  load "df/oracle.logo
  df.verify :actual
end
df.run
bye
'''

def reference(weave,lens,points):
    report=parse(checked('yr/native.log','02f12aa56fcaf5d027223e18a76c33f3ba0395f3f7f3cbccb5e8688acc85a081').splitlines()[3])[0]
    assert len(lens)==45 and len(weave)==4244 and len(points)==151
    assert sha(','.join(str(x-1) for x in weave).encode())=='b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f'
    return ''.join('make "'+n+' '+literal(a)+'\n' for n,a in [('Y.ANCHOR.REPORT',report),
        ('DF.LONGESI',lens),('DF.TEKSADO',weave),('DF.KAZUI',points)])

def prepare():
    # La arkivo de la 24 aserti esas jam kontrolita per SHA-256 e per manifesto.
    prior=Path('ask4')
    assert (prior/'source-sha.txt').read_text().strip()=='e86561d935af1316cb5fd082fd316387a322ff0c'
    assert (prior/'ucblogo-sha.txt').read_text().strip()=='a0215433f07384e4c42fe247525867f11e6f32f7'
    assert (prior/'native-exit.txt').read_text().strip()=='0'
    before=(prior/'native.log').read_text().splitlines()
    for mark in ['WX_ASK_CHECKS 24','WX_ASK_NATIVE_PASIS','FZ_H 4244 0 4244']:
        assert before.count(mark)==1
    assert 'WX_ASK_HOST_VERIFY_PASS' in (prior/'host-verify.log').read_text().splitlines()
    for orig,name,h in [('arit.logo','fzn/arit.logo','da39add8640efe88a78197ed6dff62a69fe59eca0ec486b3b11e1c3b7edcf181'),
                        ('komenco.logo','fzb/komenco.logo','717e0f42512fb7a9a5c17de1e8907f9d5d8f85f5b421efe12ae366cb01edf16d'),
                        ('v3.logo','v3.logo','fbd164d3c2299303ce25b952882c372988da09ced3f6941a29197c116ae0249d'),
                        ('crt-cache.logo','crt-cache.logo','92c267f9d27225494dae8939e9477b4e736a9bcc0866f14bdfe5f188c3bf7c4a')]:
        s=checked(prior/orig,h)
        p=Path(name)
        p.parent.mkdir(exist_ok=True)
        if p.exists(): assert p.read_text()==s
        else:
            with p.open('x') as f: f.write(s)
    points=check_local('lokala')
    mutations('lokala')
    d=Path('df')
    d.mkdir()
    (d/'driver.logo').write_text(driver(prior/'driver.logo'))
    (d/'oracle.logo').write_text(reference(single(before,'WX_ASK_WEAVE'),single(before,'WX_ASK_LENGTHS'),points))
    print('DF_PRETA')

if __name__=='__main__':
    assert len(sys.argv)==1
    prepare()
