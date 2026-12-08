#!/usr/bin/env python3
"""Q1: pembekuan rujukan bebas; bukan penerimaan Native atau Stage56.

Jalankan dengan had masa dan sumber luaran pada salinan kanonik bersih.
Argumen: repositori_kanonik ZIP_bersejarah direktori_output_baharu.
Jangan berikan expected.json kepada proses calon.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

SOURCE = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
CONTEXT = -13334246
ZIP_SHA = "27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500"
REF_SHA = "46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880"
GATES_SHA = "f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1"
SCROLL_SHA = "21c103d3540eb5481445a190cef98f2628de7eb90b7240879fede0d519cf4a95"
CORE = "implementations/python/pastafari_calendar/core.py"
SCROLL = "verification/reference-oracle/reference.mjs"
PROJECT = "PC-BRANCH-PHP-MALAY"

def require(ok, code):
    if not ok:
        raise RuntimeError("Q1_" + code)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "DUPLICATE_JSON_KEY")
        result[key] = value
    return result

def parse(data):
    return json.loads(data, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def git(root, *args):
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=60)
    require(p.returncode == 0 and p.stderr == b"", "GIT")
    return p.stdout

def check_source(root, core_sha):
    require(git(root, "rev-parse", "HEAD").strip().decode() == SOURCE, "HEAD")
    require(git(root, "status", "--porcelain", "--untracked-files=all") == b"", "DIRTY")
    origin = git(root, "remote", "get-url", "origin").strip().decode()
    require(origin in ("https://github.com/Sargon17-Green/pastafari-calendar",
                       "https://github.com/Sargon17-Green/pastafari-calendar.git",
                       "git@github.com:Sargon17-Green/pastafari-calendar.git"), "ORIGIN")
    for name, pin in ((CORE, core_sha), (SCROLL, SCROLL_SHA)):
        data = (root / name).read_bytes()
        require(data == git(root, "show", SOURCE + ":" + name), "SOURCE_BYTES")
        require(digest(data) == pin, "SOURCE_PIN")
    require(git(root, "rev-parse", SOURCE + ":" + CORE).strip().decode()
            == "e99f6a6b2413bed2f972ef24360a466df59e34cd", "CORE_BLOB")

def read_inputs(path):
    require(path.stat().st_size <= 64 * 1024 * 1024, "ZIP_SIZE")
    require(digest(path.read_bytes()) == ZIP_SHA, "ZIP_PIN")
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        require(len(entries) <= 256 and sum(x.file_size for x in entries) <= 128 * 1024 * 1024, "ZIP_LIMIT")
        require(len({x.filename for x in entries}) == len(entries), "ZIP_DUPLICATE")
        require(z.testzip() is None, "ZIP_CRC")
        # Pencarian mengikut cap byte, bukan nama yang diandaikan.
        found = {REF_SHA: [], GATES_SHA: []}
        for e in entries:
            if e.is_dir():
                continue
            raw = z.read(e)
            d = digest(raw)
            if d in found:
                found[d].append(raw)
        require(all(len(a) == 1 for a in found.values()), "INPUT_PIN_OR_MULTIPLICITY")
    return parse(found[REF_SHA][0]), parse(found[GATES_SHA][0])

def record(y):
    return {"number": y.number, "openGateIndex": y.open_index,
            "closeGateIndex": y.close_index, "openGateDay": y.start_jdn - 1,
            "closeGateDay": y.end_jdn}

def tuple_of(d):
    require(type(d) is dict and set(d) == {"year", "cutletName", "dayInCutlet", "monthName", "dayInMonth"}, "TUPLE_KEYS")
    y = d["year"]
    require(type(y) is str and re.fullmatch(r"[1-9][0-9]*", y) is not None and len(y) <= 4, "YEAR_DECIMAL")
    number = int(y)
    require(number in (4999, 5000, 5001), "YEAR_RANGE")
    for k in ("cutletName", "monthName"):
        require(type(d[k]) is str and d[k] != "", "NAME")
    for k in ("dayInCutlet", "dayInMonth"):
        require(type(d[k]) is int and d[k] > 0, "DAY_TYPE")
    return [number, d["cutletName"], d["dayInCutlet"], d["monthName"], d["dayInMonth"]]

JS = r"""
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
const {ReferenceCalendar, serializeBigInts} = await import(pathToFileURL(process.argv[1]).href);
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const calendar = new ReferenceCalendar(BigInt(input.context));
const anchor = calendar.years.get('5000');
const years = [calendar.previousYear(anchor), anchor, calendar.nextYear(anchor)];
const records = years.map(y => ({number:Number(y.number), openGateIndex:y.openGateIndex,
  closeGateIndex:y.closeGateIndex, openGateDay:Number(y.openingGate), closeGateDay:Number(y.closingGate)}));
const gates = Object.fromEntries(Array.from({length:27}, (_,i) => {
  const index=i-12;
  return [String(index), Number(calendar.gateTable.position(index))];
}));
const targets = input.targets.map(t => ({target:t, tuple:serializeBigInts(calendar.convertJdn(BigInt(t)))}));
process.stdout.write(JSON.stringify({years:records,gates,targets}));
"""

def main():
    require(len(sys.argv) == 4, "USAGE")
    root, archive, output = map(lambda p: Path(p).resolve(), sys.argv[1:])
    require(not output.exists() and not output.is_relative_to(root), "OUTPUT_PATH")
    reference, witness = read_inputs(archive)
    require(reference["project_id"] == PROJECT and reference["status"] == "EXTERNAL_REFERENCE_NOT_PHP_PROVIDER"
            and reference["calculation_jdn"] == CONTEXT, "REFERENCE_ID")
    src = reference["source"]
    require(src["kind"] == "external_canonical_reference" and src["repository"] == "Sargon17-Green/pastafari-calendar"
            and src["source_commit"] == SOURCE and src["provider"]["path"] == CORE, "PROVENANCE")
    require(witness["project_id"] == PROJECT and witness["status"] == "EXTERNAL_GATE_WITNESS_QA_ONLY_NOT_PHP_PRODUCTION"
            and witness["source_commit"] == SOURCE and witness["calculation_jdn"] == CONTEXT
            and witness["reference_sha256"] == REF_SHA, "WITNESS_ID")
    anchor_ref = reference["year5000_anchor"]
    anchor_bytes = (json.dumps(anchor_ref, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    require(digest(anchor_bytes) == src["anchor_sha256"] and anchor_ref["number"] == 5000
            and anchor_ref["calculation_jdn"] == CONTEXT, "ANCHOR_PIN")
    check_source(root, src["provider"]["sha256"])
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root / "implementations/python"))
    from pastafari_calendar.core import CalculationState, gate_position
    state = CalculationState(CONTEXT)
    anchor = state.get_year_5000()
    years = [record(x) for x in (state.previous_year(anchor), anchor, state.next_year(anchor))]
    gates = {str(i): gate_position(i) for i in range(-12, 15)}
    expected_gates = witness["gate_positions"]
    require(type(expected_gates) is dict and set(expected_gates) == set(gates)
            and all(type(x) is int for x in expected_gates.values()) and gates == expected_gates, "GATES_27")
    require(type(witness["years"]) is list and len(witness["years"]) == 3 and len(reference["years"]) == 3, "YEAR_COUNT")
    require(witness["year5000_anchor"] == witness["years"][1], "ANCHOR_WITNESS")
    for i, y in enumerate(years):
        w, r = witness["years"][i], reference["years"][i]
        require(all(type(w.get(k)) is int and w[k] == v for k,v in y.items()), "YEAR_FIELDS")
        require(type(r["number"]) is int and type(r["open_gate_day"]) is int and type(r["close_gate_day"]) is int
                and (r["number"], r["open_gate_day"], r["close_gate_day"]) == (y["number"], y["openGateDay"], y["closeGateDay"]), "REFERENCE_YEAR")
        require(y["openGateDay"] == gates[str(y["openGateIndex"])] and y["closeGateDay"] == gates[str(y["closeGateIndex"])], "ENDPOINT")
        if i:
            require(years[i-1]["closeGateDay"] == y["openGateDay"] and years[i-1]["closeGateIndex"] == y["openGateIndex"], "SEAM")
    require((anchor_ref["open_gate_index"],anchor_ref["close_gate_index"],anchor_ref["open_gate_day"])
            == (years[1]["openGateIndex"],years[1]["closeGateIndex"],years[1]["openGateDay"]), "ANCHOR_FIELDS")
    targets = []
    owner_years = []
    for y in years:
        o,c = y["openGateDay"], y["closeGateDay"]
        targets.extend([o+1, o+(c-o)//2, c])
        owner_years.extend([y["number"]]*3)
    require(len(set(targets)) == 9, "TARGET_COVERAGE")
    py = [tuple_of(state.convert(t).to_dict()) for t in targets]
    require([x[0] for x in py] == owner_years, "PYTHON_YEAR")
    p = subprocess.run(["node", "--input-type=module", "-e", JS, str(root / SCROLL)],
                       input=json.dumps({"context":CONTEXT,"targets":targets}).encode(),
                       capture_output=True, timeout=900, env={**os.environ, "PYTHONDONTWRITEBYTECODE":"1"})
    require(p.returncode == 0 and p.stderr == b"" and len(p.stdout) <= 65536, "SCROLL_EXECUTION")
    other = parse(p.stdout)
    require(other["years"] == years and other["gates"] == gates, "SCROLL_YEAR_GATE")
    require([x["target"] for x in other["targets"]] == targets, "SCROLL_TARGET_ORDER")
    js = [tuple_of(x["tuple"]) for x in other["targets"]]
    require(py == js and len(py) == 9, "ORACLE_DIFFERENTIAL")
    check_source(root, src["provider"]["sha256"])
    result = {"project_id":PROJECT,"status":"Q1_EXPECTED_FROZEN_NOT_STAGE56_ACCEPTANCE",
              "source_commit":SOURCE,"calculation_jdn":CONTEXT,"reference_zip_sha256":ZIP_SHA,
              "core_sha256":src["provider"]["sha256"],"scroll_sha256":SCROLL_SHA,
              "gate_count":27,"year_seams":2,"target_count":9,"component_count":45,
              "years":years,"records":[{"target":t,"tuple":v} for t,v in zip(targets,py)]}
    output.mkdir(parents=False)
    encoded = (json.dumps(result,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode()
    (output/"expected.json").write_bytes(encoded)
    (output/"expected.sha256").write_text(digest(encoded)+"  expected.json\n",encoding="ascii")
    print("Q1_EXPECTED_FROZEN targets=9 components=45 gates=27 seams=2 sha256="+digest(encoded))

if __name__ == "__main__":
    main()
