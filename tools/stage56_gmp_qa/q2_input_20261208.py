#!/usr/bin/env python3
"""Sediakan input Q2 sahaja; jangan pindahkan struktur rujukan atau tuple Q1."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

PROJECT = "PC-BRANCH-PHP-MALAY"
SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
CONTEXT = -13334246
ZIP_SHA = "27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500"
REF_SHA = "46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880"
GATES_SHA = "f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1"
PREFIX = "stage56-external-evidence/"
FIELDS = ("number", "openGateIndex", "closeGateIndex", "openGateDay", "closeGateDay")


def require(ok, code):
    if not ok:
        raise RuntimeError("Q2_INPUT_" + code)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "DUPLICATE_KEY")
        out[key] = value
    return out


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def prepare(archive):
    require(archive.stat().st_size <= 64 * 1024**2, "ZIP_SIZE")
    require(sha(archive.read_bytes()) == ZIP_SHA, "ZIP_PIN")
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        names = [e.filename for e in entries]
        require(len(names) == len(set(names)) == 81 and
                sum(e.file_size for e in entries) <= 128 * 1024**2, "ZIP_SHAPE")
        require(z.testzip() is None, "CRC")
        m = "stage56-evidence-files.sha256"
        rows = [s.split("  ", 1) for s in z.read(m).decode("ascii").splitlines()]
        require(len(rows) == len({n for _, n in rows}) == 80 and
                {n for _, n in rows} == set(names) - {m}, "MANIFEST_SHAPE")
        require(all(sha(z.read(n)) == h for h, n in rows), "MANIFEST_PIN")
        rr, gg = z.read(PREFIX + "reference.json"), z.read(PREFIX + "external-gates.json")
    require(sha(rr) == REF_SHA and sha(gg) == GATES_SHA, "INPUT_PIN")
    r, g = parse(rr), parse(gg)
    require(r["project_id"] == g["project_id"] == PROJECT and
            r["calculation_jdn"] == g["calculation_jdn"] == CONTEXT and
            r["source"]["source_commit"] == g["source_commit"] == SOURCE and
            g["reference_sha256"] == REF_SHA and
            r["status"] == "EXTERNAL_REFERENCE_NOT_PHP_PROVIDER" and
            g["status"] == "EXTERNAL_GATE_WITNESS_QA_ONLY_NOT_PHP_PRODUCTION", "IDENTITY")
    pos = g["gate_positions"]
    require(set(pos) == {str(i) for i in range(-12, 15)} and
            all(type(v) is int for v in pos.values()) and len(set(pos.values())) == 27, "GATES")
    require(all(42 <= pos[str(i + 1)] - pos[str(i)] <= 963 for i in range(-12, 14)), "GAP")
    inv = {day: int(idx) for idx, day in pos.items()}
    require(len(r["years"]) == len(g["years"]) == 3, "YEARS")
    proposed, trusted, targets = [], [], []
    for i, n in enumerate((4999, 5000, 5001)):
        gy, ry = g["years"][i], r["years"][i]
        require(set(gy) == set(FIELDS) and all(type(gy[k]) is int for k in FIELDS), "FIELDS")
        o, c = ry["open_gate_day"], ry["close_gate_day"]
        require(type(o) is type(c) is type(ry["number"]) is int and ry["number"] == n, "REFERENCE_FIELDS")
        ty = dict(zip(FIELDS, (n, inv[o], inv[c], o, c)))
        require(gy == ty and o < c, "YEAR_MISMATCH")
        if i:
            require(trusted[-1]["closeGateDay"] == o and trusted[-1]["closeGateIndex"] == inv[o], "SEAM")
        proposed.append({k: gy[k] for k in FIELDS})
        trusted.append(ty)
        targets.extend((o + 1, o + (c - o)//2, c))
    ar = r["year5000_anchor"]
    anchor_bytes = (json.dumps(ar, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    require(sha(anchor_bytes) == r["source"]["anchor_sha256"] and
            ar["number"] == 5000 and ar["calculation_jdn"] == CONTEXT and
            g["year5000_anchor"] == proposed[1] and
            (ar["open_gate_index"], ar["close_gate_index"], ar["open_gate_day"]) ==
            (trusted[1]["openGateIndex"], trusted[1]["closeGateIndex"], trusted[1]["openGateDay"]) and
            trusted[1]["openGateDay"] < CONTEXT <= trusted[1]["closeGateDay"], "ANCHOR")
    require(len(set(targets)) == 9, "TARGETS")
    # Senarai izin eksplisit: tiada struktur, nama, tenunan atau hasil dijangka.
    return {"project_id": PROJECT, "status": "Q2_INPUT_ONLY_NOT_ACCEPTANCE", "source_commit": SOURCE,
            "calculation_jdn": CONTEXT, "reference_zip_sha256": ZIP_SHA, "reference_sha256": REF_SHA,
            "gates_sha256": GATES_SHA, "gate_positions": pos, "proposed_years": proposed,
            "trusted_years": trusted, "targets": targets}


def main():
    require(len(sys.argv) == 3, "USAGE")
    out = Path(sys.argv[2])
    raw = (json.dumps(prepare(Path(sys.argv[1])), sort_keys=True, separators=(",", ":")) + "\n").encode()
    with out.open("xb") as f:
        f.write(raw)
    print("Q2_INPUT_ONLY targets=9 gates=27 sha256=" + sha(raw))


if __name__ == "__main__":
    main()
