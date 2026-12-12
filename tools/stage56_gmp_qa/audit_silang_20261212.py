#!/usr/bin/env python3
"""Audit pengasingan konteks. Hanya struktur, peta dan saksi diberikan kepada PHP."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

from audit_sempadan_20261212 import baca, tepat, sah, masa

AKAR = Path(__file__).resolve().parents[2]
BEKU = AKAR / "qa/bukti"
SUMBER = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
PEPOHON = "d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974"
PROJEK = "PC-BRANCH-PHP-MALAY"
INPUT = (
    ("pintu_satu_20261212/pintu.zip", "4473f8a72d4a4043345bd28a8ddc2dbb981bfdb4fca1938d0c3badce67212e15", 95252),
    ("selepas_pintu_20261212/selepas.zip", "4cbf820c47470dd4b5fa9e475c175adc1742d13e791f049ff2383c90bd96bc9a", 113918),
)
TAHUN = range(4999, 5002)
MULA, AKHIR = -13339657, -13328341
HARI = [-13333901, -13333900]


def cap(data):
    return sha256(data).hexdigest()


def padat(data):
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()


def muat():
    awal = baca((BEKU / "sempadan_20261212/php.json").read_bytes())
    semua, jawapan, asal = [], [], []
    for i, (fail, digest, saiz) in enumerate(INPUT):
        p = BEKU / fail
        audit = Path(__file__).with_name("audit_pintu_satu_20261212.py")
        proses = subprocess.run([sys.executable, "-B", str(audit), str(p), digest, str(saiz)]
                                + (["selepas"] if i else []), capture_output=True, timeout=30)
        sah(proses.returncode == 0 and not proses.stderr, f"Audit input {i} {proses.stderr!r}")
        a = baca(proses.stdout)
        sah((a["CRC"], a["manifes"], a["tuple"]) == (41, 40, [11317, 14140][i]), "Liputan")
        asal.append([digest, saiz, a["CRC"], a["manifes"]])
        with ZipFile(p) as z:
            saksi = baca(z.read("saksi.json"))
            rekod = [baca(z.read(f"php-{n}.json")) for n in TAHUN]
        calon = awal["contexts"][i+4]
        tahun = {str(s["year"]["number"]): s["year"] for s in calon["selection"]}
        saksi["years"] = {str(y["number"]): y for y in saksi["years"]}
        pintu = {k: awal["gate_positions"][k] for k in saksi["gate_positions"]}
        struktur, rujukan = {}, {}
        for n, r in zip(TAHUN, rekod, strict=True):
            y = tahun[str(n)]
            struktur[str(n)] = {k: r[k] for k in ("calculation_jdn", "year", "structure")}
            for j, t in enumerate(r["tuples"], y["openGateDay"] + 1):
                sah(j not in rujukan, "Tarikh pendua")
                rujukan[j] = t
        semua.append(dict(c=calon["calculation_jdn"], tahun=tahun, saksi=saksi,
                          pintu=pintu, struktur=struktur))
        jawapan.append(rujukan)
    bersama = set(jawapan[0]) & set(jawapan[1])
    sah(bersama == set(range(MULA, AKHIR+1)) and len(bersama) == 11317, "Persilangan")
    sah(all(jawapan[0][j] != jawapan[1][j] for j in bersama), "Pertembungan tidak unik")
    return padat(semua), jawapan, asal


def kes(i):
    for pasangan in [
        ("saksi", "KONTEKS"), ("label", "IDENTITI"), ("sumber", "SUMBER"),
        ("pintu", "HARI"), ("kosong", "KELOMPOK"), ("sepuluh", "KELOMPOK"),
        ("kunci", "KELOMPOK"), ("jenis", "JENIS"), ("sebelum", "JULAT"), ("selepas", "JULAT"),
    ]:
        yield pasangan
    for n in TAHUN:
        yield f"sampul-{n}", "KONTEKS_STRUKTUR"
        yield f"tahun-{n}", "TAHUN_STRUKTUR"
        yield f"mentah-{n}", "STAGE56_API_CUTLET_" + (
            "GATE_OR_NAME_MISMATCH" if n == 5000 else "PARTITION_TOTAL")
        yield f"nama-{n}", "CAP_STRUKTUR"


def semak(data, jejak, akhir):
    mentah, jawapan, asal = data
    baris = iter(jejak.splitlines())
    bil = hit = miss = pulih = 0

    def satu(tag, i, sasaran, sebab=None):
        nonlocal hit, miss
        r = [jawapan[i][j] for j in sasaran]
        unik = len({t[0] for t in r})
        hit += len(r) - unik
        miss += unik
        tepat(baca(next(baris)), [tag, HARI[i], sasaran, r, unik, len(r)-unik, sebab],
              f"Jejak {tag} {i} {sasaran[0]}")

    for tag, urutan in [("AB", (0, 1)), ("BA", (1, 0))]:
        tarikh = list(range(MULA, AKHIR+1))
        if tag == "BA":
            tarikh.reverse()
        for k in range(0, len(tarikh), 9):
            for i in urutan:
                satu(tag, i, tarikh[k:k+9])
                bil += 1
    sah(bil == 5032, "Bilangan kelompok")
    utama = (miss, hit)
    for i in (0, 1):
        for nama, sebab in kes(i):
            for k in (i, 1-i):
                satu(nama, k, [MULA, HARI[0], AKHIR, HARI[1], MULA, AKHIR,
                               -13336711, -13332251, HARI[0]], sebab)
            pulih += 1
    sah(next(baris, None) is None and pulih == 44, "Bilangan kawalan")
    tepat(akhir, dict(project_id=PROJEK, stage56_accepted=False, sha256=cap(mentah),
                      kelompok=bil, penolakan=pulih, pemulihan=2*pulih,
                      muat=miss, guna_semula=hit, proses=1), "Ringkasan PHP")
    return dict(input=asal, cap=cap(mentah), bertindih=11317, kelompok=bil, tuple=45268,
                komponen=226340, muat_utama=utama[0], guna_semula_utama=utama[1],
                penolakan=pulih, kelompok_pemulihan=2*pulih, tuple_pemulihan=18*pulih,
                jejak_sha256=cap(jejak), stage56_accepted=False)


def audit_zip(p, digest, saiz, sha):
    sah(re.fullmatch("[0-9a-f]{40}", sha), "SHA komit")
    sah(0 < p.stat().st_size == int(saiz) <= 4*1024**2 and cap(p.read_bytes()) == digest, "ZIP")
    with ZipFile(p) as z:
        nama = z.namelist()
        sah(len(set(nama)) == len(nama) and all(re.fullmatch("[A-Za-z0-9_.-]+", k)
                                                for k in nama), "Nama ZIP")
        sah(sum(e.file_size for e in z.infolist()) < 12*1024**2 and z.testzip() is None, "CRC")
        d = {k: z.read(k) for k in nama}
    baris = d.pop("SHA256SUMS").decode().splitlines()
    tepat(sorted(baris), sorted(f"{cap(v)}  ./{k}" for k, v in d.items()), "Manifes")
    sah(d["sha.txt"].strip().decode() == sha and d["sumber.txt"].decode().split()
        == [SUMBER, PEPOHON], "Sumber")
    sah(d["php.txt"].startswith(b"PHP 8.3.37 ") and b"No syntax errors" in d["lint.txt"], "PHP")
    rekod = {}
    for f in ("sedia", "php", "audit"):
        sah(not d[f+".stderr"] and d[f+".exit"].strip() == b"0", "Proses " + f)
        rekod[f] = masa(d[f+".masa"], 180 if f == "php" else 90)
    data = muat()
    sah(d["sedia.txt"].decode().strip() == cap(data[0]), "Cap input PHP")
    hasil = semak(data, d["jejak.jsonl"], baca(d["php.json"]))
    tepat(hasil, baca(d["audit.json"]), "Audit CI")
    return dict(hasil=hasil, proses=rekod, CRC=len(nama), manifes=len(d))


if __name__ == "__main__":
    if sys.argv[1:] == ["sedia"]:
        fail = muat()[0]
        with Path("input-silang.json").open("xb") as f:
            f.write(fail)
        print(cap(fail))
    elif sys.argv[1:] == ["semak"]:
        data = muat()
        sah(Path("input-silang.json").read_bytes() == data[0], "Input berubah")
        print(json.dumps(semak(data, Path("bukti/jejak.jsonl").read_bytes(),
                                baca(Path("bukti/php.json").read_bytes()))))
    elif len(sys.argv) == 6 and sys.argv[1] == "zip":
        print(json.dumps(audit_zip(Path(sys.argv[2]), *sys.argv[3:])))
    else:
        sys.exit("Gunakan sedia, semak atau zip FAIL SHA256 SAIZ KOMIT")
