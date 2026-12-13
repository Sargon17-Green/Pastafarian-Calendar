"""Odit an lekti sèlman pou ZIP ki deja fèt la. Pa egzekite manm achiv la."""
from pathlib import Path
from hashlib import sha1, sha256
from zipfile import ZipFile
import argparse
import json

RASIN = Path(__file__).resolve().parents[2]
PIN = "1dad94b502776bda38d8b34f8fa476540371455d"
ZIP = "6207103dcfbeb0a6d397df12c23f1b3f7dc10496471b7fa2d593349a6fcba798"
BLOB = {
    "qa/scroll-double-subtract/double_subtract.lua": "639529b3aacde63171d8c56e34d8a2f7ba6692d4",
    "qa/scroll-double-subtract/tests.lua": "8ea56a536f7ffa1f5b687fecb0ed22dc554c1d6d",
    "src/bigint.lua": "fcff58bcaaf8bb3f205e7a9c624a51069c0e5a5d",
    "src/save_patch.lua": "b7231f86ff8503bc9649cf1225b8c80c928d8798",
    "src/legacy_save.lua": "86d8bee9f0976c6f0394de96bf0d23d31c505ecd",
    "src/legacy_biased_choice.lua": "5145cbba53bd8a98e8b48c649b69a214fba24dff",
    "src/short_choice_patch.lua": "c15a61d8c75f2312816bdc1beab3603cf3af4636",
    "src/monster_base.lua": "7e2ca2cb8b79169a5d0bfa89ab7f7e5d145a5f12"
}

def mande(ok, detay):
    if not ok:
        raise ValueError(detay)

def kadna():
    for non, h in BLOB.items():
        b = (RASIN / non).read_bytes()
        mande(sha1(b"blob %d\0" % len(b) + b).hexdigest() == h, non)
    return len(BLOB)

def li(p):
    mande(p.stat().st_size == 6669 and sha256(p.read_bytes()).hexdigest() == ZIP, "ZIP pa matche")
    with ZipFile(p) as z:
        mande(len(z.namelist()) == len(set(z.namelist())) == 16 and z.testzip() is None, "CRC oswa kantite")
        fichye = {k: z.read(k) for k in z.namelist()}
    non = set()
    for fich, kantite in (("SHA256SUMS", 12), ("run.log.sha256", 1)):
        liy = fichye[fich].decode().splitlines()
        mande(len(liy) == kantite, fich)
        for s in liy:
            h, chemen = s.split("  ", 1)
            k = Path(chemen).name
            mande(k not in non and sha256(fichye[k]).hexdigest() == h, k)
            non.add(k)
    mande(set(fichye) - non == {"SHA256SUMS", "run.log.sha256", "RUN_SCROLL_DOUBLE_SUBTRACT_QA_20261213.cmd"}, "Lis manm")
    sous = set()
    for s in fichye["source_blobs.txt"].decode().splitlines():
        k, a, b = s.split()
        mande(k not in sous and a == b == BLOB[k], k)
        sous.add(k)
    mande(sous == {k for k in BLOB if k.startswith("src/")}, "Sis sous obligatwa")
    mande(fichye["git_head.txt"] == (PIN+"\n").encode(), "HEAD")
    mande(fichye["lua.exit"] == b"0\n" and fichye["lua.stderr"] == b"", "Sòti Lua")
    mande(fichye["lua.version"].startswith(b"Lua 5.3.6 "), "Vèsyon")
    temwen = "PASS QA doubman/soustraksyon; ka=172; pozisyon PATCH13=60; gwo rejè=%d\n" % (2**126-2)
    mande(fichye["lua.stdout"] == temwen.encode(), "Temwen")
    rezime = dict(s.split("=", 1) for s in fichye["run_summary.txt"].decode().splitlines())
    mande(all(rezime[k] == v for k, v in {
        "MODE":"ISOLATED_LUA_QA_ONLY", "HEAD":PIN, "LUA_QA_STATUS":"PASS", "LUA_EXIT":"0",
        "FULL_CONVERTER_NATIVE":"NOT_RUN", "SOAK":"NOT_RUN", "CI_SUITE":"NOT_DISPATCHED",
        "BRANCH":"qa/lua-haitian-scroll-double-subtract-20261213"
    }.items()), "Rezime")
    mande(b"LUA_QA_STATUS=PASS\nLUA_EXIT=0\n" in fichye["run.log"], "Jounal")
    mande(b"ulimit -f 32768\n" in fichye["run.sh"], "Inite Bash")
    return dict(zip_sha256=ZIP, crc=16, manifes=12, jounal=1, sous=len(sous),
                ka_anonse=172, pozisyon_anonse=60, stdout_sha256=sha256(fichye["lua.stdout"]).hexdigest(),
                chemen="QA izole", resi_limit_eritye=False, temwen_netwayaj=False,
                tras_brid_pa_ka=False, akseptasyon_P02=False)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("achiv", type=Path)
    rezilta = dict(blob_git=kadna(), **li(ap.parse_args().achiv))
    print(json.dumps(rezilta, ensure_ascii=False, sort_keys=True))
