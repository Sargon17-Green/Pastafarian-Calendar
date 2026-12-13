"""Pwodui antre ak tras atandi an memwa. Pa lanse Lua, Native, CI oswa Soak."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
import json
import runpy

M = 2**127 - 1
N = 2**126 + 1
REP = Path(__file__).resolve().parent
CAP = 16*1024*1024

def mande(ok, rezon):
    if not ok:
        raise ValueError(rezon)

def liy(*v):
    return ("\t".join(map(str, v)) + "\n").encode("ascii")

def ka():
    # Ka R se valè API, menm siy negatif. D bay toude operann yo.
    for k in [0, 1, 2, 3, 4, 5, 8, 13, 2**64-1, 2**64, 2**126+5, M, M**2]:
        for off in (-1, 0, 1):
            for siy in (-1, 1):
                yield ("R", siy*(k*M+off), 0, 0)
    for a in [0, 1, 7, M-1, M, M+1, 13*M+19]:
        for b in [0, a, max(0, a-1), a+1, a+M, a+M+1, a+3*M-1, a+64*M]:
            yield ("D", a, b, 0)
    for x in (1, M//2, M):
        for d in (-1, 1):
            for k in [0, 1, x, x+1, M-1, M, M+1, 3*M+7]:
                yield ("L", x, d, k)
    for n in (1, 2, 7, 720, N, M-65, M-64, M-63, M-1, M):
        t = M - M % n
        for d in (-1, 1):
            for x in (1, t-1, t, t+1, t+63, t+64, t+65, M-64, M-63, M-62, M-1, M):
                if 1 <= x <= M:
                    yield ("S", x, d, n)

def verite(x, d, n, m=M):
    # Vèsyon matematik. Pa repwodui sik rejè a pou gwo valè yo.
    t = m - m % n
    j = 0 if x <= t else (m+1-x if d == 1 else x-t)
    r = 1 + (x-1+d*j) % m
    mande(1 <= r <= t, "Repons andeyò limit")
    if j:
        # Tout repons rejte yo fòme yon entèval san retou nan kòmansman an.
        fin = x + d*(j-1)
        mande(t < min(x, fin) and max(x, fin) <= m, "Gen yon twou nan rejè yo")
    return t, j, r, 1+(r-1) % n

def sik_kout():
    # Tout gwosè 1..64, tout N, tout depa, toude sans.
    ka_total = distribisyon = 0
    for m in range(1, 65):
        for n in range(1, m+1):
            t = 0
            while t+n <= m:
                t += n
            for d in (-1, 1):
                kantite = [0]*n
                for x in range(1, m+1):
                    a, j = x, 0
                    while a > t:
                        a += d
                        if a > m:
                            a = 1
                        j += 1
                        mande(j < m, "Sik san repons")
                    rank = a
                    while rank > n:
                        rank -= n
                    mande(verite(x, d, n, m) == (t, j, a, rank), "Sik pa matche")
                    kantite[rank-1] += 1
                    ka_total += 1
                baz = [m//n]*n
                baz[0 if d == 1 else -1] += m-t
                mande(kantite == baz, "Kantite pa ran pa matche")
                distribisyon += 1
    return dict(ka=ka_total, distribisyon=distribisyon)

def mod_indep(x, ekri):
    # Kwosyan antye a bay kantite ranje yo ak desizyon chak ranje.
    q, r = divmod(abs(x), M)
    h = q.bit_length()
    ekri("R", x, M, (x>0)-(x<0), abs(x), M << h)
    for i in range(h):
        ekri("P", M << i)
    for i in reversed(range(h)):
        avan = abs(x) - ((q >> (i+1)) << (i+1))*M
        apre = abs(x) - ((q >> i) << i)*M
        ekri("T", M << i, avan, (q >> i) & 1, apre)
    ekri("F", r, int(x < 0 and r != 0), x % M)
    return x % M

def retire_indep(a, b, ekri):
    mande(a >= 0 and b >= 0, "Operann negatif")
    n = max(0, (b-a+M-1)//M)
    mande(n <= 64, "Depase limit adisyon M")
    ekri("D", a, b)
    for i in range(n):
        ekri("A", a+i*M, a+(i+1)*M)
    ekri("B", a+n*M, b, a+n*M-b)
    return a+n*M-b

def atandi(op, x, y, z, ekri):
    def repons(k):
        val = retire_indep(x, k, ekri) if y == -1 and k else x+y*k
        mande(val >= 0, "Soustraksyon an twò bonè")
        r = mod_indep(val, ekri) or M
        mande(r == 1+(x-1+y*k) % M, "Erè nan sik la")
        return r
    if op in ("D", "R"):
        a = retire_indep(x, y, ekri) if op == "D" else x
        mod_indep(a, ekri)  # LegacySave.execute
        r = mod_indep(a, ekri)  # SavePatch.savePatch
        ekri("Z", r or M, a, r, "UNCHANGED" if r else "ZERO_TO_M", 2, "LEGACY_SAVE,SAVE_PATCH")
    elif op == "L":
        ekri("L", repons(z))
    else:
        mande(op == "S", "Operasyon enkoni")
        t, j, r, rank = verite(x, y, z)
        repons(0)
        repons(1)
        if x > 1:
            repons(M-1)
        repons(0)
        ekri("K", x-1, z, (x-1) % z)
        repons(1)
        ekri("V", x-1, z, (x-1) % z)
        repons(1)
        mande(repons(j) == r, "Move endèks")
        if j:
            mande(repons(j-1) > t, "Move dènye rejè")
        for i in range(min(j, 64)):
            mande(repons(i) > t, "Move echantiyon")
        ekri("V", r-1, z, rank-1)
        ekri("S", rank, t, r, j, j, min(j, 64), int(j > 64), 1+(x-1) % z, 3,
             "LEGACY_REPLY_STREAM,LEGACY_BIASED_MODULO_PICK,SHORT_CHOICE_REJECTION_PATCH")

def model(op, x, y, z, ekri):
    # Dezyèm chemen. Aplike aksyon yo youn apre lòt sou menm antre yo.
    def retire(a, b):
        ekri("D", a, b)
        n = 0
        while a < b:
            mande(n < 64, "Twòp adisyon")
            ekri("A", a, a+M)
            a += M
            n += 1
        ekri("B", a, b, a-b)
        return a-b
    def res(v):
        p, r, lis = M, abs(v), []
        while p <= r:
            lis.append(p)
            p += p
        ekri("R", v, M, -1 if v<0 else (1 if v else 0), r, p)
        for p in lis:
            ekri("P", p)
        while lis:
            p = lis.pop()
            pran = r >= p
            apre = r-p if pran else r
            ekri("T", p, r, int(pran), apre)
            r = apre
        korije = v < 0 and r > 0
        fin = M-r if korije else r
        ekri("F", r, int(korije), fin)
        return fin
    def repons(k):
        v = retire(x, k) if y*k < 0 else x+y*k
        return res(v) or M
    if op in ("D", "R"):
        v = retire(x, y) if op == "D" else x
        r = res(v)
        rez = res(v) or M
        ekri("Z", rez, v, r, "ZERO_TO_M" if r == 0 else "UNCHANGED", 2, "LEGACY_SAVE,SAVE_PATCH")
    elif op == "L":
        ekri("L", repons(z))
    else:
        t = M//z*z
        pou_teste = [0, 1] + ([M-1] if x > 1 else []) + [0]
        for k in pou_teste:
            repons(k)
        pou = divmod(x-1, z)[1]
        for kod in ("K", "V"):
            ekri(kod, x-1, z, pou)
            repons(1)
        # Jiska 1 024, swiv tout rejè yo. Pi lwen, tcheke limit matematik yo.
        j, a = 0, x
        while a > t and j < 1024:
            j += 1
            a += y
            if a > M:
                a = 1
        if a > t:
            j += a-t if y < 0 else M-a+1
        a = repons(j)
        mande(1 <= a <= t, "Akseptasyon")
        if j > 0:
            mande(repons(j-1) > t, "Rejè")
        for i in range(min(j, 64)):
            repons(i)
        rank = divmod(a-1, z)[1]+1
        ekri("V", a-1, z, rank-1)
        ekri("S", rank, t, a, j, j, min(64, j), int(j > 64), pou+1, 3,
             "LEGACY_REPLY_STREAM,LEGACY_BIASED_MODULO_PICK,SHORT_CHOICE_REJECTION_PATCH")

def konpare(antandi, aktyel):
    if antandi != aktyel:
        i = next((i for i,(a,b) in enumerate(zip(antandi, aktyel)) if a != b),
                 min(len(antandi),len(aktyel)))
        raise ValueError("Premye diferans nan liy %d" % (1+antandi.count(b"\n", 0, i)))

def kontwol_negatif(tr):
    lis = tr.splitlines(keepends=True)
    def plas(k):
        return next(i for i,a in enumerate(lis) if a.startswith(k+b"\t"))
    def modifye(k, chan, v):
        i = plas(k)
        pati = lis[i].rstrip(b"\n").split(b"\t")
        pati[chan] = v
        return i, b"\t".join(pati)+b"\n"
    a, p = plas(b"A"), plas(b"P")
    t = next(i for i,s in enumerate(lis[:-1]) if s.startswith(b"T\t") and lis[i+1].startswith(b"T\t"))
    chanjman = [
        (a, b""), (p, b""), (t, lis[t+1]), (t+1, lis[t]),
        modifye(b"F", 2, b"1"), modifye(b"Z", 4, b"PA_KOREK"),
        modifye(b"K", 0, b"R"), modifye(b"S", 5, b"99"),
        modifye(b"V", 3, b"-1"), (plas(b"FIN"), b""),
        (plas(b"FIN"), lis[-1]+b"X\n")
    ]
    for i, nouvo in chanjman:
        v = lis[:]
        v[i] = nouvo
        try:
            konpare(tr, b"".join(v))
        except ValueError:
            continue
        raise ValueError("Chanjman pase san deteksyon")
    for operann in ((0,64*M+1), (-1,0), (0,-1)):
        try:
            retire_indep(*operann, lambda *a: None)
        except ValueError:
            continue
        raise ValueError("Gad pa mache")
    return len(chanjman)+3

def bati():
    seri = list(dict.fromkeys(ka()))
    done, tras = bytearray(), bytearray()
    rej = set()
    for i, k in enumerate(seri, 1):
        depi = liy(i, *k)
        done.extend(depi)
        tras.extend(b"I\t"+depi)
        prev = bytearray()
        atandi(*k, lambda *v: prev.extend(liy(*v)))
        lot = bytearray()
        model(*k, lambda *v: lot.extend(liy(*v)))
        konpare(prev, lot)
        tras.extend(prev)
        if k[0] == "S":
            rej.add(verite(*k[1:])[1])
    mande({0, 1, 63, 64, 65, 2**126-2} <= rej, "Manke fwontyè rejè")
    tras.extend(liy("FIN", len(seri)))
    mande(len(tras) < CAP, "Tras twò gwo")
    return bytes(done), bytes(tras), seri

def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--antre", type=Path, help="Ekri TSV antre a nan yon nouvo fichye")
    ap.add_argument("--tras", type=Path, help="Tcheke yon tras Lua ki deja egziste")
    ag = ap.parse_args()
    blob = runpy.run_path(str(REP / "odit_resi.py"))["kadna"]()
    done, tr, seri = bati()
    negatif = kontwol_negatif(tr)
    sik = sik_kout()
    if ag.antre:
        with ag.antre.open("xb") as f:
            f.write(done)
    if ag.tras:
        mande(ag.tras.stat().st_size <= CAP, "Tras depase limit")
        konpare(tr, ag.tras.read_bytes())
    print(json.dumps(dict(blob=blob, sik=sik, ka=len(seri), kalite=Counter(k[0] for k in seri),
        liy=tr.count(b"\n"), okte=len(tr), antre_sha256=sha256(done).hexdigest(),
        tras_sha256=sha256(tr).hexdigest(), kontwol_negatif=negatif,
        chwa_N_egal_M=sum(k[0]=="S" and k[3]==M for k in seri),
        gwo_reje=sum(k[0]=="S" and verite(*k[1:])[1]>2**64 for k in seri),
        Python="PASE", tras_founi="EGZAK" if ag.tras else "PA_FOUNI",
        egzekisyon_Lua=False, akseptasyon_P02=False), sort_keys=True))

if __name__ == "__main__":
    main()
