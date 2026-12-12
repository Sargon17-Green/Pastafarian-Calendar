#!/usr/bin/env python3
"""Audit arkib QA pintu +1 tanpa menjalankan semula PHP atau Scroll."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from audit_sempadan_20261212 import baca, masa, sah, tepat

SELEPAS = sys.argv[4:] == ['selepas']
KOMIT = "b6b45ec4479fce281fbe19196741be066d7fd533"
PHP = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
SUMBER = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
CALON = "6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8"
HARI = -13333900 if SELEPAS else -13333901
SKOP = {
    "tools/stage56_gmp_qa/penyedia_pintu_satu_20261212.php": "71da6a64a54026636c4e07548a44daea449ca99e",
    "tools/stage56_gmp_qa/scroll_pintu_satu_20261212.mjs": "0686dc82cb9ddedbf18cdcf6279381ffa7057fe0",
    ".github/workflows/php-malay-stage56-pintu-satu-20261212.yml": "72ee826495daa493ffd1af2cf2fcbbac79813eac",
    "qa/STAGE56_PHP_PINTU_SATU_KONTRAK_20261212.md": "4eb68826ec7e263a521a5d4f7387290710c838de",
}

if SELEPAS:
    KOMIT = "9b4634f3d26e21f057754f856b84d7b0362b3482"
    SKOP = {
        "tools/stage56_gmp_qa/penyedia_pintu_satu_20261212.php": "e34226d25184abc57b5e345763be5b10ea1febcd",
        ".github/workflows/php-malay-stage56-pintu-satu-20261212.yml": "48b658414d6a5be41819e162e11d739987fabc32",
        "qa/STAGE56_PHP_SELEPAS_PINTU_DIAGNOSIS_20261212.md": "d545af31b673d9344bdfd2b02300431f3b607f3d",
        "qa/bukti/selepas_pintu_20261212/gagal.zip": "da4bf317b7ba671fae2020d68a6b0d20103025a7",
    }


def cap(b):
    return sha256(b).hexdigest()


def arkib(fail, digest, saiz):
    p = Path(fail)
    sah(0 < p.stat().st_size == int(saiz) <= 8 * 1024**2, "Saiz ZIP")
    sah(cap(p.read_bytes()) == digest, "Cap ZIP")
    with ZipFile(p) as z:
        nama = z.namelist()
        sah(len(nama) == len(set(nama)), "Entri ZIP pendua")
        sah(all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", n) for n in nama), "Nama entri")
        sah(sum(f.file_size for f in z.infolist()) < 16 * 1024**2, "Saiz arkib terbuka")
        sah(z.testzip() is None, "CRC")
        data = {n: z.read(n) for n in nama}
    rekod = {}
    for l in data.pop("SHA256SUMS").decode().splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  \./(.+)", l)
        sah(m and m[2] not in rekod, "Format manifes")
        rekod[m[2]] = m[1]
    tepat(rekod, {k: cap(v) for k, v in data.items()}, "Manifes")
    sah(data["sha.txt"].decode().strip() == KOMIT, "SHA ujian")
    skop = {l.split()[3]: l.split()[2] for l in data["skop.txt"].decode().splitlines()}
    tepat(skop, SKOP, "Skop empat fail")
    sah(data["sumber-php.txt"].decode().split() == [PHP, "d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974"], "PHP")
    sah(data["sumber-scroll.txt"].decode().strip() == SUMBER, "Scroll")
    sah(data["node-version.txt"].strip() == b"v22.16.0" and data["php-version.txt"].startswith(b"PHP 8.3.37 "), "Versi")
    sah(data["calon.sha256"].decode().split()[0] == CALON, "Cap input")
    for k in ("saksi", "php-4999", "php-5000", "php-5001"):
        sah(data[k+".sha256"].decode().split()[0] == cap(data[k+".json"]), "Cap " + k)
    return data


def proses(data, k, had):
    sah(data[k+".exit"].strip() == b"0" and not data[k+".stderr"], "Kod keluar atau stderr " + k)
    return masa(data[k+".masa"], had)


def audit_tahun(d, n, y, g):
    p, r = "php-" + str(n), "scroll-" + str(n)
    php, ref = baca(d[p+".json"]), baca(d[r+".json"])
    tepat(php["year"], y, "Identiti tahun")
    for a in (php, ref):
        sah(a["project_id"] == "PC-BRANCH-PHP-MALAY" and a["stage56_accepted"] is False and
            a["calculation_jdn"] == HARI, "Identiti konteks")
    sah(php["candidate_sha256"] == CALON and php["rank_roundtrip"] is True, "Asal dan songsangan")
    sah(0 < php["peak_bytes"] <= 512 * 1024**2, "Puncak PHP")
    for f in ("rank", "count"):
        sah(re.fullmatch("[1-9][0-9]*", php[f]), "Perpuluhan " + f)
    sah((len(php["rank"]), php["rank"]) <= (len(php["count"]), php["count"]), "Pangkat")
    t = php["structure"]
    panjang = y["closeGateDay"] - y["openGateDay"]
    a, b = y["openGateIndex"], y["closeGateIndex"]
    sah(g[a] == y["openGateDay"] and g[b] == y["closeGateDay"], "Hujung")
    k, m = t["cutletCount"], t["monthCount"]
    sah(6 <= k <= min(17, b-a) and 3 <= m <= 47, "Bilangan")
    ids, bulan = t["cutletNameIndices"], t["monthNameIndices"]
    sah(len(set(ids)) == len(ids) == k and set(ids) <= set(range(1,18)), "ID potongan")
    sah(len(set(bulan)) == len(bulan) == m and set(bulan) <= set(range(1,48)), "ID bulan")
    baris, potongan = [], []
    i = a
    for j, jurang in enumerate(t["cutletPartition"]):
        sah(type(jurang) is int and jurang >= 1, "Jurang")
        akhir = i + jurang
        baris.append(dict(canonicalIndex=ids[j], openGateIndex=i, closeGateIndex=akhir,
                          firstDay=g[i]+1, lastDay=g[akhir]))
        potongan.extend((ids[j], h) for h in range(1, g[akhir]-g[i]+1))
        i = akhir
    sah(i == b and len(baris) == k and len(potongan) == panjang, "Liputan potongan")
    tepat(t["cutlets"], baris, "Jadual potongan")
    wajib = n == 5000 and not SELEPAS
    sah(any(x["lastDay"] == HARI for x in baris) == wajib, "Potongan wajib")
    tenun, saiz = t["monthWeaving"], t["monthLengths"]
    sah(len(saiz) == m and all(4 <= x <= 123 for x in saiz) and sum(saiz) == panjang, "Panjang bulan")
    sah(len(tenun) == panjang and set(tenun) == set(range(1, m+1)), "Liputan bulan")
    sah(list(dict.fromkeys(tenun)) == list(range(1,m+1)), "Urutan pembukaan")
    sah(list(dict.fromkeys(reversed(tenun))) == list(range(m,0,-1)), "Urutan penutupan")
    kira = Counter()
    for h, ((id_k, hari_k), nombor, tuple_hari) in enumerate(zip(potongan, tenun, php["tuples"], strict=True)):
        kira[nombor] += 1
        tepat(tuple_hari, [n, id_k, hari_k, bulan[nombor-1], kira[nombor]], "Tuple " + str(g[a]+1+h))
    tepat([kira[j] for j in range(1,m+1)], saiz, "Kekerapan bulan")
    butir = dict(year=n, days=panjang, first_day=g[a]+1, last_day=g[b], cutlets=k, months=m,
                 mandatory_cut=6 if wajib else None, structure_fields_checked=8,
                 tuples_checked=panjang, tuple_components_checked=5*panjang, source_commit=SUMBER,
                 status="STRUKTUR_TUPLE_QA_PASS", negative_controls=3)
    tepat({k: ref[k] for k in butir}, butir, "Laporan Scroll")
    return dict(tahun=n, hari=panjang, potongan=k, bulan=m, digit_pangkat=len(php["rank"]),
                PHP=proses(d,p,900), Scroll=proses(d,r,180), puncak=php["peak_bytes"])


def utama():
    sah(len(sys.argv) == 4 or SELEPAS, "Argumen ZIP SHA256 SAIZ [selepas]")
    d = arkib(*sys.argv[1:4])
    calon = (Path(__file__).resolve().parents[2] / "qa/bukti/sempadan_20261212/php.json").read_bytes()
    sah(cap(calon) == CALON, "Fail calon")
    awal = baca(calon)
    if SELEPAS:
        sah(cap(d["saksi.json"]) == "c26c28603a21688f64a572ba74a88cb1fc0ac01ae5157d201ca26c2c3aeeb12f", "Cap saksi selepas")
    saksi = baca(d["saksi.json"])
    sah(saksi["source_commit"] == SUMBER and saksi["calculation_jdn"] == HARI, "Saksi")
    indeks = range(-14, 13) if SELEPAS else range(-11, 11)
    g = {i: awal["gate_positions"][str(i)] for i in indeks}
    kes = awal["contexts"][5 if SELEPAS else 4]
    sah(kes["calculation_jdn"] == HARI == g[1] + int(SELEPAS), "Hari pintu")
    sah(kes["interval"] == int(SELEPAS), "Selang pintu")
    tepat(saksi["gate_positions"], {str(i):v for i,v in g.items()}, "Peta")
    tahun = [s["year"] for s in kes["selection"]]
    tepat(saksi["years"], tahun, "Tahun saksi")
    for a, b in zip(tahun, tahun[1:]):
        sah(a["closeGateDay"] == b["openGateDay"] and a["closeGateIndex"] == b["openGateIndex"], "Jahitan")
    hasil = [audit_tahun(d,n,y,g) for n,y in enumerate(tahun,4999)]
    panjang = [4163,5349,4628] if SELEPAS else [2947,4677,3693]
    tepat([h["hari"] for h in hasil], panjang, "Liputan tiga tahun")
    print(json.dumps(dict(CRC=len(d)+1, manifes=len(d), saksi=proses(d,"saksi",180), tahun=hasil,
                          tuple=sum(panjang), komponen=5*sum(panjang), jahitan=2, kawalan=9, stage56_accepted=False)))


if __name__ == "__main__":
    utama()
