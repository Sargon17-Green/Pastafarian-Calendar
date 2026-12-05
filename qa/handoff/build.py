#!/usr/bin/env python3
"""Build an internal, byte-pinned source handoff; never publish."""
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PINS = json.loads((ROOT / "qa/handoff/pins.json").read_text(encoding="utf-8"))

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], timeout=30)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def build(out):
    base = PINS["source_commit"]
    assert git("rev-parse", base + "^{tree}").decode().strip() == PINS["source_tree"]
    payload = {}
    for path, blob in sorted(PINS["files"].items()):
        data = git("show", base + ":" + path)
        assert hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest() == blob, path
        assert (ROOT / path).read_bytes() == data, path
        dest = "modules/" + path if path.startswith("pastafari/") else "source-metadata/" + path
        if path == "LICENSE":
            dest = "LICENSE"
        elif path == "qa/post55/external_consumer.v":
            dest = "consumer/main.v"
        assert dest not in payload
        payload[dest] = data
    assert len([p for p in payload if p.startswith("modules/pastafari/")]) == 35
    assert not any(p.endswith("_test.v") for p in payload)
    payload["consumer/v.mod"] = b"Module {\n name: 'external_consumer'\n version: '0.0.1'\n dependencies: []\n}\n"
    for name in ("pins.json", "HANDOFF.md"):
        payload[name] = (ROOT / "qa/handoff" / name).read_bytes()
    payload["SHA256SUMS"] = "".join(f"{sha(data)}  {path}\n" for path, data in sorted(payload.items())).encode()
    def write(path):
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as z:
            for name, data in sorted(payload.items()):
                entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                z.writestr(entry, data)
    out.mkdir(parents=True, exist_ok=False)
    archive = out / "V-AMHARIC-INTERNAL-HANDOFF.zip"
    repeat = out / "reproducibility.zip"
    write(archive)
    write(repeat)
    assert archive.read_bytes() == repeat.read_bytes()
    repeat.unlink()
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and z.namelist() == sorted(payload)
        assert all(z.read(name) == data for name, data in payload.items())
    (out / "archive.sha256").write_text(f"{sha(archive.read_bytes())}  {archive.name}\n")
    (out / "receipt.json").write_text(json.dumps({"source_commit":base,"packager_commit":git("rev-parse","HEAD").decode().strip(),"files":len(payload),"source_files":35,"archive_sha256":sha(archive.read_bytes()),"archive_bytes":archive.stat().st_size,"reproducible":True,"crc":"PASS","release_authorized":False},indent=2)+"\n")
    print("HANDOFF_ARCHIVE_VERIFIED SOURCE_FILES=35 REPRODUCIBLE=YES")

if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("usage: python3 build.py OUTPUT_DIR (assertions required)")
    build(Path(sys.argv[1]).resolve())
