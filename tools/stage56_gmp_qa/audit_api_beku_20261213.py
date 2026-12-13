#!/usr/bin/env python3
"""Ulang tayang struktur tersimpan pada API QA. Tiada penjanaan tahun."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys
from zipfile import ZipFile

from audit_sempadan_20261212 import baca, tepat, sah, masa

AKAR = Path(__file__).resolve().parents[2]
ASAS = 'dba5004da095febb68cc960d2370e0707912b6d90d1ff2f5dac315fd6ed53179'
PINTU = '4473f8a72d4a4043345bd28a8ddc2dbb981bfdb4fca1938d0c3badce67212e15'
PHP = 'fcaf1674d2c4125b6794fd37312f68d11aa2a8dd'
SUMBER = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786'
HARI = [-13334246, -13333901]
TAHUN = [4999, 5000, 5001]
PROJEK = 'PC-BRANCH-PHP-MALAY'


def padat(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def cap(b):
    return sha256(b).hexdigest()


def arkib(p, h, bil):
    sah(p.stat().st_size <= 4194304 and cap(p.read_bytes()) == h, 'Cap ' + p.name)
    with ZipFile(p) as z:
        sah(len(z.namelist()) == len(set(z.namelist())) == bil, 'Entri')
        sah(sum(x.file_size for x in z.infolist()) < 16777216 and z.testzip() is None, 'CRC')
        d = {k: z.read(k) for k in z.namelist()}
    for awalan in (['', 'provenance/'] if h == ASAS else ['']):
        tepat(sorted(d[awalan+'SHA256SUMS'].decode().splitlines()),
              sorted(f'{cap(v)}  ./{k[len(awalan):]}' for k, v in d.items()
                     if k.startswith(awalan) and not k.endswith('SHA256SUMS')), 'Manifes')
    return d


def muat():
    p = AKAR / 'qa/bukti'
    a = arkib(p/'asas_20261212/eksport.zip', ASAS, 84)
    z = p/'pintu_satu_20261212/pintu.zip'
    proses = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('audit_pintu_satu_20261212.py')),
                             str(z), PINTU, '95252'], capture_output=True, timeout=30)
    sah(proses.returncode == 0 and not proses.stderr and baca(proses.stdout)['tuple'] == 11317, 'Audit G1')
    b = arkib(z, PINTU, 41)
    sa, sb = baca(a['provenance/gate-witness.json']), baca(b['saksi.json'])
    asal = baca((AKAR/'tests/fixtures/stage56_opt_in_api_20261211.json').read_bytes())
    g = asal['gate_positions']
    tepat(g, sa['gate_positions'], '27 pintu asas')
    tepat({k:g[k] for k in sb['gate_positions']}, sb['gate_positions'], 'Pintu G1')
    tepat(sa['years'], asal['trusted_years'], 'Tahun asas')
    r = baca(a['provenance/external-reference.json'])
    src = (AKAR/'src/SourceLanguageCatalog.php').read_text()
    def katalog(n):
        blok = src.split('private const '+n+' = [', 1)[1].split('];', 1)[0]
        return {int(i):s for i,s in re.findall(r"(\d+) => '([^']*)'", blok)}
    pot, bul = katalog('CUTLETS'), katalog('MONTHS')
    sah(len(pot) == 17 and len(bul) == 47, 'Katalog')
    data, hasil = [], [{}, {}]
    for i, saksi in enumerate([sa, sb]):
        sah(saksi['calculation_jdn'] == HARI[i] and saksi['source_commit'] == SUMBER, 'Saksi')
        rekod = {}
        for j, n in enumerate(TAHUN):
            y = saksi['years'][j]
            sah(y['number'] == n and g[str(y['openGateIndex'])] == y['openGateDay']
                and g[str(y['closeGateIndex'])] == y['closeGateDay'], 'Tahun')
            if i == 0:
                fail = a[f'php/year{n}.json']
                x = baca(fail)
                semak = baca(a[f'php/year{n}.tuples.json'])
                sah(x['branch_sha'] == PHP and x['source_commit'] == SUMBER
                    and x['month_differential'] == x['rank_roundtrip'] == 'PASS'
                    and semak['source_bound_export_sha256'] == cap(fail)
                    and semak['tuple_samples_match'] is True
                    and semak['tuple_samples_checked'] == [75,97,99][j], 'Eksport asas')
                tepat(x['year_record'], y, 'Tahun PHP')
                tepat(x['structure']['monthWeaving'], r['years'][j]['month_weaving'], 'Tenunan asas')
                tepat(x['structure']['monthLengths'], r['years'][j]['month_lengths'], 'Panjang asas')
            else:
                x = baca(b[f'php-{n}.json'])
                tepat(x['year'], y, 'Tahun PHP G1')
            sah(x['project_id'] == PROJEK and x['calculation_jdn'] == HARI[i]
                and x['stage56_accepted'] is False, 'Asal rekod')
            s = x['structure']
            rekod[str(n)] = dict(tahun=y, struktur=s)
            k = 0
            kira = Counter()
            for t in range(y['openGateDay']+1, y['closeGateDay']+1):
                while t > s['cutlets'][k]['lastDay']:
                    k += 1
                c = s['cutlets'][k]
                h = t-y['openGateDay']-1
                m = s['monthWeaving'][h]
                kira[m] += 1
                u, v = c['canonicalIndex'], s['monthNameIndices'][m-1]
                hari = t-c['firstDay']+1
                sah(t not in hasil[i] and hari >= 1, 'Liputan')
                if i:
                    tepat([n,u,hari,v,kira[m]], x['tuples'][h], 'ID G1')
                hasil[i][t] = [n,pot[u],hari,bul[v],kira[m]]
        data.append(dict(hari=HARI[i], rekod=rekod))
    tepat([list(x) for x in hasil], [list(range(-13340403,-13326466)), list(range(-13339657,-13328340))], 'Julat')
    sah(all(hasil[0][t] != v for t,v in hasil[1].items()), 'Konteks tidak dibezakan')
    return padat(dict(pintu=g, konteks=data)), hasil


def jadual():
    for tag, arah, susunan in [('AB', range(-13339657,-13328340), [0,1]),
                               ('BA', range(-13328341,-13339658,-1), [1,0])]:
        for k in range(0,len(arah),9):
            for i in susunan:
                yield [tag,i,list(arah[k:k+9]),None]
    for hujung in [range(-13340403,-13339657),range(-13328340,-13326466)]:
        for k in range(0,len(hujung),9):
            yield ['luar',0,list(hujung[k:k+9]),None]
    for i in (0,1):
        for j,n in enumerate(TAHUN):
            for tag,kod in [('silang','STAGE56_API_CUTLET_PARTITION_TOTAL'),('tenun','STAGE56_API_WEAVING_ID')]:
                t = [-13339000,-13334000,-13330000]
                t.append(t.pop(j))
                yield [tag,i,t,kod]
                for l in (i,1-i):
                    yield ['pulih',l,[-13332034,-13332033,-13336711,-13336710,-13336278,
                                      -13336277,-13333901,-13333901,-13339000],None]


def periksa(hasil, jejak):
    baris = iter(jejak.splitlines())
    kira = Counter()
    for tag,i,t,kod in jadual():
        v = [hasil[i][x] for x in t]
        tahun = list(dict.fromkeys(x[0] for x in v))
        nilai = kod if kod else cap(padat(v))
        tepat(baca(next(baris)), [tag,HARI[i],t,tahun,nilai], f'Jejak {tag} {t[0]}')
        if kod:
            kira['tolak'] += 1
        elif tag == 'pulih':
            kira['pulih'] += 1
        else:
            kira['kelompok'] += 1
            kira['tuple'] += len(t)
            kira['muat'] += len(tahun)
    sah(next(baris, None) is None and kira['tolak'] == 12 and kira['pulih'] == 24
        and kira['tuple'] == 47888 and kira['kelompok'] == 5324, 'Bilangan')
    return dict(kira, komponen=kira['tuple']*5, tuple_pulih=kira['pulih']*9,
                pasangan_unik=sum(map(len,hasil)), berbeza=sum(hasil[0][t]!=v for t,v in hasil[1].items()),
                jejak=cap(jejak), stage56_accepted=False)


def utama():
    mentah, hasil = muat()
    if sys.argv[1:] == ['sedia']:
        with open('beku.json','xb') as f:
            f.write(mentah)
        print(cap(mentah))
    elif sys.argv[1:] == ['semak']:
        sah(Path('beku.json').read_bytes() == mentah, 'Input berubah')
        print(json.dumps(periksa(hasil, Path('bukti/jejak.jsonl').read_bytes())))
    elif len(sys.argv) == 5 and sys.argv[1] == 'zip':
        p, h, sha = sys.argv[2:]
        with ZipFile(p) as z:
            sah(len(z.namelist()) == 17, 'Bilangan fail')
        d = arkib(Path(p), h, 17)
        sah(d['sha.txt'].decode().strip() == sha and d['sedia.txt'].decode().strip() == cap(mentah), 'SHA')
        sah(d['php.txt'].startswith(b'PHP 8.3.37 ') and b'No syntax errors' in d['lint.txt'], 'PHP')
        jam = {}
        for k in ['sedia','php','semak']:
            sah(d[k+'.exit'].strip() == b'0' and not d[k+'.stderr'], 'Proses '+k)
            jam[k] = masa(d[k+'.masa'],180 if k=='php' else 90)
        rekod = periksa(hasil,d['jejak.jsonl'])
        tepat(rekod,baca(d['audit.json']),'Audit')
        print(json.dumps(dict(hasil=rekod,proses=jam)))
    else:
        sys.exit('Gunakan sedia, semak atau zip FAIL SHA256 KOMIT')


if __name__ == '__main__':
    utama()
