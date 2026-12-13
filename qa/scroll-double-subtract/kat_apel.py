"""Kat apèl dirèk nan pyebwa src/ ki fikse a. Pa entèprete kòd Lua."""
from pathlib import Path
import hashlib
import json
import re

PIN = "893df97aacb9a4f86e6761f2df851a72f58c84cc"
RASIN = Path(__file__).resolve().parents[2] / "src"

def git(t, d):
    return hashlib.sha1(t + b" %d\0"%len(d) + d).digest()

def kat():
    pyebwa = bytearray()
    okte = 0
    tablo = {k:{} for k in ("mod","savePatch","oldRemainder","answerAt")}
    lis = sorted(RASIN.iterdir(), key=lambda f: f.name.encode())
    for p in lis:
        if p.is_symlink() or not p.is_file() or p.suffix != ".lua":
            raise ValueError("Fichye andeyò kontra a")
        b = p.read_bytes()
        pyebwa.extend(b"100644 " + p.name.encode() + b"\0" + git(b"blob", b))
        okte += len(b)
        for i, liy in enumerate(b.decode().splitlines(), 1):
            kod = liy.split("--",1)[0].strip()
            if kod.startswith("function ") and " end" not in kod:
                continue
            for k in tablo:
                for _ in re.finditer(r"\."+k+r"\s*\(", kod):
                    tablo[k].setdefault(p.name, []).append(i)
    sha = git(b"tree", pyebwa).hex()
    if sha != PIN:
        raise ValueError("Pyebwa sous la diferan")
    total = {k:sum(map(len, v.values())) for k,v in tablo.items()}
    return dict(pyebwa=sha,fichye=len(lis),okte=okte,apel=tablo,total=total)

if __name__ == "__main__":
    print(json.dumps(kat(),sort_keys=True,indent=2))
