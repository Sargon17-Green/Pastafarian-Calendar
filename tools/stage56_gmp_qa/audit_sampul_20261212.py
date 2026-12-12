"""Semak ZIP sampul terikat SHA dari akar repositori QA."""
import json, hashlib, zipfile, pathlib, re
if not __debug__:
    raise RuntimeError("Aktifkan semakan assert")
from audit_sempadan_20261212 import baca, masa
p=pathlib.Path('qa/bukti/sampul_20261212/sampul.zip')
def cap(b):return hashlib.sha256(b).hexdigest()
assert cap(p.read_bytes())=='e049f7b8789bd23b977a5f045db169768c038dea32551e0b9348fc7aa1f7b289' and p.stat().st_size==5616
z=zipfile.ZipFile(p)
assert len(set(z.namelist()))==len(z.namelist()) and all(re.fullmatch(r'[a-z0-9A-Z_.-]+',n) for n in z.namelist())
assert sum(x.file_size for x in z.infolist())<2000000 and z.testzip() is None
d={n:z.read(n) for n in z.namelist()}
m=d.pop('SHA256SUMS').decode().splitlines()
assert len(m)==len(d) and {l.split()[1][2:]:l.split()[0] for l in m}=={k:cap(v) for k,v in d.items()}
assert d['sha.txt'].decode().strip()=='ee6de2a4b7e9fbf1cd00188faf5f5fd143c9c4b4'
assert {l.split()[3]:l.split()[2] for l in d['skop.txt'].decode().splitlines()}=={x['path']:x['sha'] for x in [
  {
    "path": "tools/stage56_gmp_qa/SampulPintuQa56.php",
    "mode": "100644",
    "type": "blob",
    "sha": "f41b0f6d40b76caa5fa4af73f8d64e026bf89ec4"
  },
  {
    "path": "tools/stage56_gmp_qa/uji_sampul_20261212.php",
    "mode": "100644",
    "type": "blob",
    "sha": "84b21cb430414846eeeedd7074b8f17017153e6b"
  },
  {
    "path": "tools/stage56_gmp_qa/saksi_sampul_20261212.mjs",
    "mode": "100644",
    "type": "blob",
    "sha": "56d6dd99e8a58db7a866d07497ca06cdd3e8da67"
  },
  {
    "path": ".github/workflows/php-malay-stage56-sampul-20261212.yml",
    "mode": "100644",
    "type": "blob",
    "sha": "c9a2f6866314ea527d4a1e915a43a2d7d628a100"
  },
  {
    "path": "qa/STAGE56_PHP_SAMPUL_KONTRAK_20261212.md",
    "mode": "100644",
    "type": "blob",
    "sha": "58969c62a1ac5f21de17bc64e7837995067b4993"
  }
]}
assert d['sumber-php.txt'].decode().split()==['fcaf1674d2c4125b6794fd37312f68d11aa2a8dd','d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974']
assert d['sumber-scroll.txt'].decode().strip()=='cc2cf0b422757a5e7c33218ce30cffa8f99c6786'
assert d['node-version.txt'].strip()==b'v22.16.0' and d['php-version.txt'].startswith(b'PHP 8.3.37 ')
for k in ('php','saksi'):
 if d[k+'.stderr']:print(d[k+'.stderr'][:440])
 assert d[k+'.exit'].strip()==b'0' and not d[k+'.stderr']
assert cap(d['saksi.json'])==d['saksi.sha256'].decode().split()[0]
raw=pathlib.Path('qa/bukti/sempadan_20261212/php.json').read_bytes()
assert cap(raw)==d['calon.sha256'].decode().split()[0]=='6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8'
awal=baca(raw); saksi=baca(d['saksi.json']); hasil=baca(d['php.json'])
assert hasil['stage56_accepted'] is False and hasil['project_id']=='PC-BRANCH-PHP-MALAY' and hasil['status']=='SAMPUL_QA_PASS'
assert len(hasil['contexts'])==6
for a,s,r in zip(awal['contexts'],saksi,hasil['contexts'],strict=True):
 ys=[q['year'] for q in a['selection']]
 assert s['calculation_jdn']==a['calculation_jdn']==r['calculation_jdn'] and s['source_commit']=='cc2cf0b422757a5e7c33218ce30cffa8f99c6786'
 assert s['years']=={str(y['number']):y for y in ys}
 lo=ys[0]['openGateIndex'];hi=ys[-1]['closeGateIndex']
 assert [lo,hi,hi-lo+1]==[r['first'],r['last'],r['count']]
 assert s['gate_positions']=={str(i):awal['gate_positions'][str(i)] for i in range(lo,hi+1)}
 luar=sorted(set(range(lo,hi+1))-set(range(-12,15)))
 assert r['outside']==luar and r['legacy_error']==('STAGE56_API_GATE_MISSING_OR_TYPE' if luar else None)
 assert r['negative_controls']==8 and r['recovery'] is True
print(json.dumps(dict(CRC=len(d)+1,manifes=len(d),php=masa(d['php.masa'],60),node=masa(d['saksi.masa'],60),hasil=hasil)))
