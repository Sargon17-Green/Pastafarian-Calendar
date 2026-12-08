#!/usr/bin/env python3
"""Pembanding Q2 berasingan bagi sembilan sasaran beku sahaja."""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
EXPECTED = "6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47"
CORE = "e99f6a6b2413bed2f972ef24360a466df59e34cd"
CATALOG = "e01ddb69525e866bad46b943189c3f5050750a03"


def wajib(ok, why):
    if not ok:
        raise RuntimeError("Q2_COMPARE_" + why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def pairs(items):
    out = {}
    for k, v in items:
        wajib(k not in out, "DUPLICATE")
        out[k] = v
    return out


def read_json(path, limit):
    wajib(path.stat().st_size <= limit, "SIZE")
    raw = path.read_bytes()
    return raw, json.loads(raw, object_pairs_hook=pairs,
                           parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def canonical(raw):
    wajib(blob(raw) == CORE, "CORE_PIN")
    names = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("CUTLET_NAMES", "MONTH_NAMES"):
                wajib(name not in names, "CATALOG_DUPLICATE")
                names[name] = ast.literal_eval(node.value)
    return names["CUTLET_NAMES"], names["MONTH_NAMES"]


def malay(raw):
    wajib(blob(raw) == CATALOG, "MALAY_PIN")
    names = []
    for key, size in (("CUTLETS", 17), ("MONTHS", 47)):
        match = re.search(r"private const " + key + r" = \[\n(.*?)\n    \];", raw.decode("utf-8"), re.S)
        wajib(match is not None, "CATALOG_BLOCK")
        rows = [re.fullmatch(r"\s*(\d+) => '([^']+)',", s) for s in match[1].splitlines()]
        wajib(len(rows) == size and all(rows), "CATALOG_ROWS")
        wajib([int(x[1]) for x in rows] == list(range(1, size+1)), "CATALOG_INDEX")
        names.append(tuple(x[2] for x in rows))
    return tuple(names)


def main():
    wajib(len(sys.argv) == 6, "USAGE_EXPECTED_ACTUAL_CORE_CATALOG_OUTPUT")
    expected, actual, core, catalog, output = map(Path, sys.argv[1:])
    er, e = read_json(expected, 65536)
    ar, a = read_json(actual, 2*1024**2)
    wajib(sha(er) == EXPECTED and e["status"] == "Q1_EXPECTED_FROZEN_NOT_STAGE56_ACCEPTANCE",
          "EXPECTED_PIN")
    wajib(a["status"] == "Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE" and
          a["source_commit"] == e["source_commit"] == SOURCE and
          a["calculation_jdn"] == e["calculation_jdn"] == -13334246, "IDENTITY")
    h, m = canonical(core.read_bytes()), malay(catalog.read_bytes())
    for i, count in enumerate((17, 47)):
        wajib(len(h[i]) == len(m[i]) == len(set(h[i])) == len(set(m[i])) == count, "CATALOG_SIZE")
    wajib(len(a["records"]) == len(e["records"]) == 9 and len(a["structures"]) == 3 and
          a["builds"] == {"4999": 1, "5000": 1, "5001": 1}, "COVERAGE")
    report = []
    for i, (x, y) in enumerate(zip(a["records"], e["records"])):
        t = x["target"]
        av, ev = x["tuple"], y["tuple"]
        year = e["years"][i//3]
        n, op, cl = (year[k] for k in ("number", "openGateDay", "closeGateDay"))
        wajib(type(t) is int and t == y["target"] == (op+1, op+(cl-op)//2, cl)[i%3], "TARGET")
        wajib(len(av) == len(ev) == 5, "TUPLE_SHAPE")
        for j in (0, 2, 4):
            wajib(type(av[j]) is type(ev[j]) is int and av[j] == ev[j], "INTEGER_COMPONENT")
        for j, k, name in ((1, 0, "cutlet_index"), (3, 1, "month_index")):
            idx = x[name]
            wajib(type(idx) is int and 1 <= idx <= len(h[k]), "NAME_INDEX")
            wajib(type(ev[j]) is type(av[j]) is str and ev[j] == h[k][idx-1] and av[j] == m[k][idx-1],
                  "NAME_IDENTITY")
        s = a["structures"][str(n)]
        cut = [r for r in s["cutlets"] if r["firstDay"] <= t <= r["lastDay"]]
        month_id = s["monthWeaving"][t-op-1]
        wajib(len(cut) == 1 and cut[0]["canonicalIndex"] == x["cutlet_index"] and
              av[2] == t-cut[0]["firstDay"]+1 and
              s["monthNameIndices"][month_id-1] == x["month_index"] and
              av[4] == s["monthWeaving"][:t-op].count(month_id), "STRUCTURE_TUPLE")
        wajib(x["calls"] == {"pn": int(n==5001), "pp": int(n==4999),
                             "cn": int(n==5001), "cp": int(n==4999), "provider": 1}, "CALL_COUNTS")
        report.append({"target": t, "year": n, "cutlet_index": x["cutlet_index"],
                       "month_index": x["month_index"], "components": 5})
    wajib(len({r["target"] for r in report}) == 9, "TARGET_DUPLICATE")
    for i in (2, 5):
        wajib(report[i]["target"] + 1 == report[i+1]["target"] and
              report[i]["year"] + 1 == report[i+1]["year"], "YEAR_SEAM")
    result = {"status": "Q2_NINE_TARGETS_COMPARISON_ONLY", "expected_sha256": sha(er),
              "actual_sha256": sha(ar), "target_count": 9, "component_count": 45,
              "year_seams": 2, "records": report,
              "internal_cutlet_seams": "NOT_RUN", "stage56_accepted": False}
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    print("Q2_NINE_TARGETS_COMPARISON_ONLY targets=9 components=45")


if __name__ == "__main__":
    main()
