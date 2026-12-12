#!/usr/bin/env python3
"""Audit bacaan sahaja. Guna python3 -B audit_sempadan_20261212.py ZIP SHA256 SAIZ SHA_KOMIT.

Peta PHP menjadi input enumerasi. Tiada pengiraan semula sos atau pangkat
kernel. Audit ini memeriksa calon dan pilihan pada pangkat yang dilaporkan.
"""
import hashlib
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

PROJEK = "PC-BRANCH-PHP-MALAY"
HAD = 5778


def sah(syarat, sebab):
    if not syarat:
        raise ValueError(sebab)


def unik(pasangan):
    hasil = dict(pasangan)
    sah(len(hasil) == len(pasangan), "Kunci JSON pendua")
    return hasil


def nombor(t):
    raise ValueError(f"Nombor JSON tidak sah {t}")


def baca(data):
    return json.loads(data.decode(), object_pairs_hook=unik, parse_constant=nombor)


def tepat(x, y, sebab):
    # Perbandingan JSON kanonik juga menolak true berbanding 1 dan 1.0 berbanding 1.
    sah(json.dumps(x, sort_keys=True) == json.dumps(y, sort_keys=True), sebab)


def arkib(laluan, cap, saiz, komit):
    sah(re.fullmatch("[0-9a-f]{40}", komit), "SHA komit tidak sah")
    sah(Path(laluan).stat().st_size == int(saiz), "Saiz ZIP")
    data = Path(laluan).read_bytes()
    sah(hashlib.sha256(data).hexdigest() == cap, "SHA256 ZIP")
    with ZipFile(io.BytesIO(data)) as z:
        nama = z.namelist()
        sah(len(nama) == len(set(nama)), "Nama pendua dalam ZIP")
        sah(all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", n) for n in nama), "Nama entri ZIP")
        sah(sum(f.file_size for f in z.infolist()) <= 16 * 1024**2, "Saiz data audit")
        sah(z.testzip() is None, "CRC ZIP")
        fail = {n: z.read(n) for n in nama}
    rujukan = {}
    for baris in fail.pop("SHA256SUMS").decode().splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  \./(.+)", baris)
        sah(m and m[2] not in rujukan, "Manifes rosak atau pendua")
        rujukan[m[2]] = m[1]
    sah(rujukan == {n: hashlib.sha256(b).hexdigest() for n, b in fail.items()}, "Kandungan manifes")
    sah(fail["sha.txt"].strip() == komit.encode(), "SHA komit")
    for p in ("php", "semakan"):
        sah(fail[p+".exit.txt"].strip() == b"0" and not fail[p+".stderr.txt"], f"Proses {p}")
    return fail


def masa(data, saat):
    baris = [s.strip() for s in data.decode().splitlines()]

    def ambil(mula):
        nilai, = [s.rsplit(": ", 1)[-1] for s in baris if s.startswith(mula)]
        return nilai

    sah(ambil("Exit status: ") == "0", "Status masa")
    rss = int(ambil("Maximum resident set size (kbytes): "))
    masa_dinding = ambil("Elapsed (wall clock) time ")
    sah(re.fullmatch(r"(?:\d+:)?\d+:[0-5]\d(?:\.\d+)?", masa_dinding), "Bentuk masa dinding")
    d = sum(float(v)*60**k for k, v in enumerate(reversed(masa_dinding.split(":"))))
    sah(0 <= d <= saat and 0 < rss <= 524288, "Had masa atau RSS")
    return {"saat": round(d, 3), "RSS_KiB": rss}


def audit(php):
    sah(php["project_id"] == PROJEK and php["stage56_accepted"] is False, "Identiti PHP")
    mentah = php["gate_positions"]
    sah(type(mentah) is dict and 3 <= len(mentah) <= 600, "Saiz peta")
    sah(all(str(int(k)) == k and type(v) is int for k, v in mentah.items()), "Jenis indeks/hari")
    g = {int(k): v for k, v in mentah.items()}
    lo, hi = min(g), max(g)
    sah(lo < 0 < hi and hi-lo+1 == len(g) and g[0] == -13334246, "Julat atau asas peta")
    sah(all(42 <= g[i+1]-g[i] <= 963 for i in range(lo, hi)), "Jurang pintu")
    # Enumerasi tunggal atas semua pasangan peta, tanpa bergantung pada carian PHP.
    ruang = sorted(((i, j) for i in g for j in g if j-i >= 6 and 252 <= g[j]-g[i] <= HAD),
                   key=lambda t: (g[t[1]]-g[t[0]], g[t[0]]))
    reka = [(j, d) for j in (-1, 1) for d in (-1, 0, 1)]
    hasil = []
    for kes, (j, d) in zip(php["contexts"], reka, strict=True):
        c = g[j] + d
        k, = [i for i in range(lo, hi) if g[i] < c <= g[i+1]]
        sah(k == j - int(d <= 0) and c != g[0], "Selang pintu")
        tepat([kes[n] for n in ("gate_index","offset","calculation_jdn","interval")],
              [j, d, c, k], f"Konteks {c}")
        sah(g[lo] <= c-HAD and g[hi] >= c+HAD, "Pagar sauh tidak lengkap")
        kiri, sauh, kanan = kes["selection"]

        def pilih(no, s, calon):
            tepat(s["candidates"], calon, f"Calon terisih {no}/{c}")
            tepat(s["candidate_count"], len(calon), f"Bilangan calon {no}/{c}")
            r = s["rank"]
            sah(type(r) is int and 1 <= r <= len(calon), f"Pangkat {no}/{c}")
            a, b = calon[r-1]
            tepat(s["year"], dict(number=no, openGateIndex=a, closeGateIndex=b,
                                  openGateDay=g[a], closeGateDay=g[b]), f"Tahun {no}/{c}")
            return a, b

        a, b = pilih(5000, sauh, [(x, y) for x, y in ruang if g[x] < c <= g[y]])
        sah(g[a]-g[lo] > HAD or a-lo >= 137, "Pagar kiri tidak lengkap")
        sah(g[hi]-g[b] > HAD or hi-b >= 137, "Pagar kanan tidak lengkap")
        _, tutup = pilih(4999, kiri, [(x, y) for x, y in ruang if y == a])
        buka, _ = pilih(5001, kanan, [(x, y) for x, y in ruang if x == b])
        sah(tutup == a and buka == b and g[tutup] == g[a] and g[buka] == g[b], "Jahitan")
        hasil.append([c, k, [[s["candidate_count"], s["rank"]] for s in kes["selection"]]])
    return {"pintu": [len(g),lo,hi], "konteks": hasil,
            "calon": sum(n for _,_,senarai in hasil for n,_ in senarai),
            "tahun": len(hasil)*3, "medan": len(hasil)*15, "jahitan": len(hasil)*2}


def utama():
    sah(len(sys.argv) == 5, "Argumen diperlukan ZIP SHA256 SAIZ SHA_KOMIT")
    fail = arkib(*sys.argv[1:])
    bukti = audit(baca(fail["php.json"]))
    semak = baca(fail["semakan.json"])
    piawai = dict(project_id=PROJEK, stage56_accepted=False, status="SEMPADAN_QA_PASS",
                  gate_positions_checked=bukti["pintu"][0], contexts_checked=len(bukti["konteks"]),
                  years_checked=bukti["tahun"], candidate_pairs_checked=bukti["calon"],
                  ranks_checked=bukti["tahun"], negative_controls=8,
                  seams_checked=bukti["jahitan"], year_fields_checked=bukti["medan"])
    tepat(semak["contexts"], bukti["konteks"], "Ringkasan pangkat")
    tepat({k: semak[k] for k in piawai}, piawai, "Keputusan QA")
    bukti.update(CRC=len(fail)+1, manifes=len(fail), PHP=masa(fail["masa-php.txt"],900),
                 Node=masa(fail["masa-node.txt"],180), status=semak["status"],
                 kawalan_negatif=semak["negative_controls"], stage56_accepted=False)
    print(json.dumps(bukti, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    utama()
