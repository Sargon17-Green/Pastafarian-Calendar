"""Prevol estatik Linux. Li sentaks tèks Lua sèlman, san egzekite chenn lan."""
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import random
import resource
import runpy
import subprocess
import sys

REP = Path(__file__).resolve().parent
LIMIT = {"CPU":30, "AS":512*1024**2, "FSIZE":16*1024**2, "CORE":0}
DIRE = 60

def mande(ok, detay):
    if not ok:
        raise ValueError(detay)

def enpoze():
    for non, lim in LIMIT.items():
        k = getattr(resource, "RLIMIT_"+non)
        mou, di = resource.getrlimit(k)
        mande(all(v == resource.RLIM_INFINITY or v >= lim for v in (mou, di)), non)
        resource.setrlimit(k, (lim, lim))
    os.execv(sys.executable, [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--andan"])

def limit_eritye():
    aktyel = {k: list(resource.getrlimit(getattr(resource, "RLIMIT_"+k))) for k in LIMIT}
    mande(aktyel == {k:[v,v] for k,v in LIMIT.items()}, "Limit yo pa matche")
    return aktyel

def sentaks():
    # Pa louvri bibliyotèk estanda Lua. Pa rele fonksyon ki nan fichye a.
    l = c.CDLL("libtexlua53.so.5")
    l.lua_version.argtypes = [c.c_void_p]
    l.lua_version.restype = c.POINTER(c.c_double)
    mande(l.lua_version(None)[0] == 503, "Bezwen analizè Lua 5.3")
    l.luaL_newstate.restype = c.c_void_p
    l.luaL_loadbufferx.argtypes = [c.c_void_p, c.c_char_p, c.c_size_t, c.c_char_p, c.c_char_p]
    l.luaL_loadbufferx.restype = c.c_int
    l.lua_close.argtypes = [c.c_void_p]
    l.lua_close.restype = None
    def estati(s):
        t = l.luaL_newstate()
        mande(t, "Pa gen ase memwa")
        try:
            return l.luaL_loadbufferx(t, s, len(s), b"@chenn_qa.lua", b"t")
        finally:
            l.lua_close(t)
    s = (REP/"chenn_qa.lua").read_bytes()
    mande(estati(s) == 0, "Sentaks pa valab")
    for move in (s + b" end", s.replace(b"local function liy(...)", b"local function liy(")):
        mande(estati(move) == 3, "Analizè a dwe rapòte erè sentaks")
    return dict(vesyon=503, pozitif=1, negatif=2, sha256=hashlib.sha256(s).hexdigest())

def konte_ansyen():
    # Rekalkile total yo apati bit kwosyan yo sèlman. Pa rele verify_model.py.
    m = 2**127-1
    lis = [(0,m), (1,m), (-1,m)]
    for k in range(1,5):
        lis.extend((k*m+i,m) for i in (-1,0,1))
    lis += [(5*m+17,m), (m*m-1,m), (m*m,m), (m*m+1,m), (m**5+123456789,m)]
    lis.extend((-k*m+i,m) for k in (1,2) for i in (-1,0,1))
    lis.append((-(m**5+987654321),m))
    for d in (1,2,3,7,9,10,10**7-1,10**7,10**7+1,2**64-1,2**64+1):
        lis.extend((a,d) for a in (0,1,-1,d-1,d,d+1,2*d-1,2*d,2*d+1,3*d+17,-3*d-17,10**100+123))
    rng = random.Random(20261213)
    for _ in range(5000):
        d = rng.getrandbits(rng.randint(1,1024)) or 1
        a = rng.getrandbits(rng.randint(0,8192))
        rng.randrange(2)
        lis.append((a,d))
    ran = sou = 0
    for a,d in lis:
        q = abs(a)//d
        ran += q.bit_length()
        sou += q.bit_count()
    mande((len(lis),ran,sou) == (5159,17825844,8915729), "Total istorik yo diferan")
    return dict(ka=len(lis), ranje=ran, soustraksyon=sou)

def andan():
    anvan = limit_eritye()
    o = runpy.run_path(str(REP / "odit_resi.py"))
    k = runpy.run_path(str(REP / "kontwol.py"))
    mande(o["kadna"]() == 8, "Kadna")
    s = sentaks()
    ansyen = konte_ansyen()
    done, tr, seri = k["bati"]()
    nb = k["kontwol_negatif"](tr)
    sik = k["sik_kout"]()
    mande(o["kadna"]() == 8 and anvan == limit_eritye(), "Verifikasyon apre")
    return dict(limit_eritye=anvan, miray_maks_s=DIRE, analiz=s, total_istorik=ansyen,
                blob_anvan_apre=8, sik=sik, ka=len(seri), kontwol_negatif=nb, liy=tr.count(b"\n"),
                okte=len(tr), antre_sha256=hashlib.sha256(done).hexdigest(),
                tras_sha256=hashlib.sha256(tr).hexdigest(), chenn_Lua_egzekite=False,
                P02_aksepte=False)

def main():
    if sys.argv[1:] == ["--andan"]:
        print(json.dumps(andan(), sort_keys=True))
    elif sys.argv[1:] == ["--limit"]:
        enpoze()
    else:
        mande(len(sys.argv) == 1, "Paramèt enkoni")
        p = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--limit"],
                           timeout=DIRE, capture_output=True, check=False)
        mande(p.returncode == 0 and not p.stderr, p.stderr.decode(errors="replace") or str(p.returncode))
        rez = json.loads(p.stdout)
        rez.update(soti=p.returncode, okte_stderr=len(p.stderr))
        print(json.dumps(rez, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
