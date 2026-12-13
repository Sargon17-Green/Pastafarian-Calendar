#!/usr/bin/env python3
"""Audit arkib sahaja. Argumen ialah core.py daripada sumber kanonik yang dipin."""
import ast
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from audit_api_beku_20261213 import AKAR, baca, cap, muat, sah, tepat
from audit_api_context_isolation_20261213 import SOURCE_SHAS, BASE_SHA, BRANCH

BUKTI = AKAR / 'qa/bukti'
ALAT = Path(__file__).resolve().parent
ARKIB = [
    ('gagal_1', '26597ec9bbcae8402be7dd6442df167eeb60f9d9',
     'f8f91d4ac0f5bdc362fc732743fcb39bbb60f3a56ff4ff7a16ad1b480ebbabf8'),
    ('gagal_2', 'e73ad72d1547b4ba862e0f2017119797aa2f542b',
     '39623f1e8edc6083d8a4acf3fd22e2ff739a55c2adc4ce3c65d398ce1d6aa9c9'),
    ('lulus', '52d560e175d898d2468e3cc385b9abe92fb611db',
     'd8300c8df6e8a71a92a59b5379cc8d9353aced3521022b8c43a57af3f3b727e5'),
]


def blob(b):
    return sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()


def arkib_api(nama, sha, digest):
    p = BUKTI / 'api_20261213' / (nama+'.zip')
    sah(cap(p.read_bytes()) == digest, 'Cap '+nama)
    with ZipFile(p) as z:
        sah(z.testzip() is None and sorted(z.namelist()) == ['evidence.zip','evidence.zip.sha256'], 'ZIP luar')
        raw = z.read('evidence.zip')
        sah(z.read('evidence.zip.sha256').decode().strip() == cap(raw)+'  evidence.zip', 'Cap dalaman')
    with ZipFile(BytesIO(raw)) as z:
        sah(len(z.namelist()) == len(set(z.namelist())) and z.testzip() is None, 'CRC dalaman')
        sah(all(re.fullmatch(r'evidence/[\w.-]*', t) for t in z.namelist()), 'Nama entri')
        d = {t[9:]:z.read(t) for t in z.namelist() if t != 'evidence/'}
    tepat(sorted(d.pop('SHA256SUMS').decode().splitlines()),
          sorted(f'{cap(v)}  ./{k}' for k,v in d.items()), 'Manifes')
    tepat(d['branch.txt'].decode().splitlines(), [f'branch={BRANCH}',f'head={sha}',f'base={BASE_SHA}'], 'Cabang')
    if nama.startswith('gagal'):
        tepat(d['source-shas.txt'].decode().splitlines(),
              [f'{k} {v}' for k,v in list(SOURCE_SHAS.items())[:10]], 'Sepuluh cap')
        sah(len(d) == 7 and 'php.exit' not in d, 'Gagal sebelum PHP')
        return
    sah(len(d) == 16, 'Entri lulus')
    for k,v in SOURCE_SHAS.items():
        sah(blob((AKAR/k).read_bytes()) == v, 'Sumber '+k)
    skop = d['skop.txt'].decode().splitlines()
    sah(len(skop) == 3, 'Skop sintetik')
    for baris in skop:
        _, _, h, f = baris.split()
        sah(blob(d[Path(f).name]) == h == blob((AKAR/f).read_bytes()), 'Blob '+f)
    with TemporaryDirectory() as nama_sementara:
        tmp = Path(nama_sementara)
        for k,v in d.items():
            (tmp/k).write_bytes(v)
        arahan = [sys.executable,'-B',str(ALAT/'audit_api_context_isolation_20261213.py')]
        for pilihan, fail in [('fixture','php_api_context_isolation_20261213.json'),('php-json','php.stdout.json'),
                              ('php-stderr','php.stderr.log'),('php-exit','php.exit'),('time','time.txt'),
                              ('branch','branch.txt'),('source-shas','source-shas.txt'),('diff','diff-name-only.txt')]:
            arahan.extend(['--'+pilihan, str(tmp/fail)])
        def uji():
            return subprocess.run(arahan, capture_output=True, timeout=10)
        r = uji()
        sah(r.returncode == 0 and not r.stderr and r.stdout == d['audit.txt'], 'Audit asal')
        qa = SOURCE_SHAS['src/BigInt.php'].encode()
        asal = b'3ec9a816ed2c704998018abab36efa5a8e98d20c'
        for fail, lama, baharu, sebab in [
            ('bigint.txt',qa,asal,'cap-dua-sumber'),
            ('source-shas.txt',qa,asal,'source-blob-sha-mismatch'),
            ('php.stdout.json',b'gangsa',b'rubah','tuple-sebenar'),
            ('php.stdout.json',b'"4999":1',b'"4999":2','cache-call-count:A_THEN_B_A'),
            ('php.stderr.log',b'',b'x','stderr-not-empty')]:
            (tmp/fail).write_bytes(d[fail].replace(lama,baharu,1))
            r = uji()
            sah(r.returncode != 0 and r.stderr.decode().strip() == 'AUDIT_FAIL:'+sebab, 'Kawalan '+sebab)
            (tmp/fail).write_bytes(d[fail])


def sampel(fail):
    sumber = Path(fail).read_bytes()
    sah(blob(sumber) == 'e99f6a6b2413bed2f972ef24360a466df59e34cd', 'Cap katalog kanonik')
    katalog = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(sumber).body
               if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
               and n.targets[0].id in ('CUTLET_NAMES','MONTH_NAMES')}
    src = (AKAR/'src/SourceLanguageCatalog.php').read_text()
    def nama(k, n):
        blok = src.split('private const '+k+' = [',1)[1].split('];',1)[0]
        susun = {int(i):v for i,v in re.findall(r"(\d+) => '([^']*)'",blok)}
        sah(len(susun) == len(set(katalog[n])) == len(katalog[n]), 'Nama unik')
        return {v:susun[i] for i,v in enumerate(katalog[n],1)}
    pot = nama('CUTLETS','CUTLET_NAMES')
    bul = nama('MONTHS','MONTH_NAMES')
    _, h = muat()
    with ZipFile(BUKTI/'asas_20261212/eksport.zip') as z:
        mentah = z.read('provenance/python-samples.json')
    sah(sha256(mentah).hexdigest() == '10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635','Cap sampel')
    unik = set()
    for tahun in baca(mentah)['years']:
        for baris in tahun['samples']:
            t, j = baris['tuple'],baris['jdn']
            unik.add(j)
            tepat(h[0][j],[int(t['year']),pot[t['cutletName']],t['dayInCutlet'],bul[t['monthName']],
                           t['dayInMonth']], 'Sampel '+str(j))
    sah(len(unik) == 271, 'Sampel unik')


def semak_beku():
    from audit_api_beku_20261213 import periksa
    p = BUKTI/'api_20261213/beku.zip'
    sha = '6fb606a31ddf560451c408ce7b1e04ad50f6db23'
    digest = 'ec95c239d2d5dc7c5b4fc92b558a317a3b0d0f4d0bccd6b29a137b246a2d3913'
    semak = subprocess.run([sys.executable,'-B',str(ALAT/'audit_api_beku_20261213.py'),
                            'zip',str(p),digest,sha],capture_output=True,timeout=30)
    sah(semak.returncode == 0 and not semak.stderr, 'Audit ZIP beku')
    with ZipFile(p) as z:
        skop = z.read('skop.txt').decode().splitlines()
        baris = z.read('jejak.jsonl').splitlines()
    tepat({f:blob((AKAR/f).read_bytes()) for f in [
        '.github/workflows/php-malay-api-beku-20261213.yml', 'qa/PHP_API_BEKU_KONTRAK_20261213.md',
        'tools/stage56_gmp_qa/api_beku_20261213.php', 'tools/stage56_gmp_qa/audit_api_beku_20261213.py']},
        {s.split()[3]:s.split()[2] for s in skop}, 'Skop empat fail')
    sah(len(baris) == 5360 and len(skop) == 4, 'Saiz jejak')
    luar = baca(semak.stdout)['hasil']
    for k,v in dict(kelompok=5324, tuple=47888, komponen=239440, muat=5331, tolak=12, pulih=24,
                    tuple_pulih=216, pasangan_unik=25254, berbeza=11317, stage56_accepted=False).items():
        tepat(luar[k],v,k)
    _, h = muat()
    from audit_api_beku_20261213 import padat
    for i, medan, ganti in [(0,1,-13333901),(0,2,list(reversed(baca(baris[0])[2]))),
                            (0,3,[4999,4999]),(0,4,baca(baris[1])[4]),
                            (5324,4,'STAGE56_API_WEAVING_ID'),(5359,4,'0'*64)]:
        rosak = baris.copy()
        nilai = baca(rosak[i])
        sah(nilai[medan] != ganti, 'Kawalan mesti berbeza')
        nilai[medan] = ganti
        rosak[i] = padat(nilai)
        try:
            periksa(h,b'\n'.join(rosak))
        except ValueError as e:
            sah(str(e) == f'Jejak {nilai[0]} {nilai[2][0] if medan != 2 else baca(baris[i])[2][0]}',
                'Penolakan di lokasi salah')
        else:
            raise ValueError('Jejak rosak diterima')


def ikat_penjana():
    """Pasang input kedua daripada rekod penjana PHP dan enam struktur sahaja."""
    from copy import deepcopy
    from audit_api_beku_20261213 import arkib, padat, HARI, TAHUN
    a = arkib(BUKTI/'asas_20261212/penjana.zip',
              'fa40dffdd210f7829bde88f9d8341aa66e596cd05d46786657ed883bea040b67', 13)
    b = arkib(BUKTI/'sempadan_20261212/sempadan.zip',
              'e93af862a054ecdaec53ee226f0a7972aeea6444b8a9a1c69e5145956c722395', 17)
    for d, h, status in [(a,'ae5796717021bf2eb169d2fe42bf181d0e903129','PETA_SAUH_JIRAN_QA_PASS'),
                         (b,'fd509e0482674dc0a0053d21e414de92655989ca','SEMPADAN_QA_PASS')]:
        sah(d['sha.txt'].decode().strip() == h and baca(d['semakan.json'])['status'] == status, 'Penjana')
        for f in ['php','semakan']:
            sah(d[f+'.exit.txt'].strip() == b'0' and not d[f+'.stderr.txt'], 'Kod keluar penjana')
    mentah, _ = muat()
    sah(len(mentah) == 77944 and cap(mentah) ==
        '126752e463163f2de98e4196fbeb7a356e61d4aabf66ad4d0493407f54b1f0ba', 'Input larian')
    penjana = [baca(a['php.json']),baca(b['php.json'])]
    tepat(penjana[0]['years'], [x['year'] for x in penjana[0]['selection']], 'Tahun asas')
    pintu = [{k:x['gate_positions'][k] for k in sorted(map(str,range(-12,15)))} for x in penjana]
    tahun = [penjana[0]['years'],[x['year'] for x in penjana[1]['contexts'][4]['selection']]]
    hari = [penjana[0]['calculation_jdn'],penjana[1]['contexts'][4]['calculation_jdn']]
    tetap = []
    for i, z in enumerate(['asas_20261212/eksport.zip','pintu_satu_20261212/pintu.zip']):
        with ZipFile(BUKTI/z) as zip_data:
            tetap.append([baca(zip_data.read(f'php/year{n}.json' if i == 0 else f'php-{n}.json'))['structure']
                          for n in TAHUN])

    def bina(g, y, c):
        tepat(g[0],g[1],'Peta penjana berbeza')
        tepat(c,HARI,'Hari penjana')
        senarai = []
        for i in range(2):
            rekod = {}
            for j, n in enumerate(TAHUN):
                r = dict(sorted(y[i][j].items())) if i == 0 else y[i][j]
                rekod[str(n)] = dict(tahun=r, struktur=tetap[i][j])
            senarai.append(dict(hari=c[i], rekod=rekod))
        sah(padat(dict(pintu=g[0], konteks=senarai)) == mentah, 'Input penjana berbeza')

    bina(pintu, tahun, hari)
    bil = 0
    for i in range(2):
        for k in pintu[i]:
            g = deepcopy(pintu)
            g[i][k] += 1
            try:
                bina(g,tahun,hari)
            except ValueError as e:
                sah(str(e) == 'Peta penjana berbeza','Sebab peta')
                bil += 1
        for j in range(3):
            for k in tahun[i][j]:
                y = deepcopy(tahun)
                y[i][j][k] += 1
                try:
                    bina(pintu,y,hari)
                except ValueError as e:
                    sah(str(e) == 'Input penjana berbeza','Sebab tahun')
                    bil += 1
    sah(bil == 84, 'Kawalan pengikatan')
    print('Input daripada penjana PHP sepadan 77944 bait. Audit menolak 54 perubahan pintu dan 30 perubahan tahun.')


if __name__ == '__main__':
    sah(len(sys.argv) == 2, 'Berikan laluan core.py kanonik')
    for rekod in ARKIB:
        arkib_api(*rekod)
    sampel(sys.argv[1])
    semak_beku()
    ikat_penjana()
    print('Jejak beku 5360 baris dan enam kawalan jejak lulus.')
    print('Tiga arkib disahkan, 54 tuple sintetik, lima kawalan negatif dan 271 sampel asas sepadan.')
