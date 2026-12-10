from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "runner"))
from validate_full_range_boundaries_v001 import EvidenceError, SOURCES, Stream, verify

C = "-15055671"


def gaps_for(year):
    if year == 4999:
        return [515, 515, 515, 515, 516, 516, 517, 517]
    if year == 5000:
        return [530, 530, 530, 530, 531, 531, 531, 531]
    if year == 5001:
        return [556, 556, 556, 557, 557, 557, 557, 557, 557, 557]
    return [42] * 6


def row_for(year):
    gaps = gaps_for(year)
    if year == 4999:
        oi, od = -12, -15061829
    elif year == 5000:
        oi, od = -4, -15057703
    elif year == 5001:
        oi, od = 4, -15053459
    elif year < 4999:
        d = 4999 - year
        oi = -12 - d * 6
        close = -15061829 - (d - 1) * 252
        od = close - 252
    else:
        d = year - 5001
        oi = 14 + (d - 1) * 6
        od = -15047892 + (d - 1) * 252
    gates = [od]
    for gap in gaps:
        gates.append(gates[-1] + gap)
    cd = gates[-1]
    return {
        "record_type": "year", "calculation_day": C, "year": str(year),
        "open_gate_index": str(oi), "close_gate_index": str(oi + len(gaps)),
        "open_gate_day": str(od), "close_gate_day": str(cd),
        "first_target_day": str(od + 1), "last_target_day": str(cd),
        "length_days": str(cd - od), "gate_days": [str(x) for x in gates],
    }


def header_for(source_id):
    return {
        "record_type": "header",
        "schema": "PASTAFARI_FULL_RANGE_BOUNDARY_STREAM_V001/1",
        "source_id": source_id, **SOURCES[source_id],
        "calculation_day": C, "first_year": 0, "last_year": 9999,
        "year_count": 10000,
    }


def write_stream(path, source_id, rows=None):
    if rows is None:
        rows = [row_for(y) for y in range(10000)]
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(header_for(source_id), sort_keys=True, separators=(",", ":")) + "\n")
        for row in rows:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


class FullRangeBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.py, self.kt = self.base / "py.jsonl", self.base / "kt.jsonl"
        self.manifest = self.base / "manifest.jsonl"

    def pair(self, py_rows=None, kt_rows=None):
        write_stream(self.py, "PYTHON_REF41", py_rows)
        write_stream(self.kt, "KOTLIN_PROD_CY", kt_rows)

    def test_10000_synthetic_years_match_and_manifest_hashes(self):
        self.pair()
        result = verify(self.py, self.kt, self.manifest)
        self.assertEqual(result["years_compared"], 10000)
        self.assertEqual(result["status"], "FULL_RANGE_TWO_SOURCE_BOUNDARIES_MATCH_NOT_INDEPENDENT_ORACLE_CERTIFIED")
        self.assertEqual(result["annual_credit"], 0)
        self.assertFalse(result["canonical_oracle_certified"])
        self.assertEqual(len(self.manifest.read_text().splitlines()), 10001)
        self.assertEqual(result["canonical_manifest_sha256"], hashlib.sha256(self.manifest.read_bytes()).hexdigest())
        self.assertEqual(result["python_stream_sha256"], hashlib.sha256(self.py.read_bytes()).hexdigest())
        self.assertEqual(result["kotlin_stream_sha256"], hashlib.sha256(self.kt.read_bytes()).hexdigest())

    def test_5778_is_accepted(self):
        row = row_for(0)
        od, oi = int(row["open_gate_day"]), int(row["open_gate_index"])
        gates = [od + 963 * i for i in range(7)]
        row.update({
            "close_gate_index": str(oi + 6), "close_gate_day": str(gates[-1]),
            "first_target_day": str(od + 1), "last_target_day": str(gates[-1]),
            "length_days": "5778", "gate_days": [str(x) for x in gates],
        })
        write_stream(self.py, "PYTHON_REF41", [row])
        stream = Stream(self.py, "PYTHON_REF41")
        try:
            self.assertEqual(stream.read_year(0, None)["length_days"], "5778")
        finally:
            stream.close()

    def test_5781_is_rejected(self):
        row = row_for(0)
        od, oi = int(row["open_gate_day"]), int(row["open_gate_index"])
        gaps = [825, 825, 825, 825, 825, 825, 831]
        gates = [od]
        for gap in gaps:
            gates.append(gates[-1] + gap)
        row.update({
            "close_gate_index": str(oi + len(gaps)), "close_gate_day": str(gates[-1]),
            "last_target_day": str(gates[-1]), "length_days": str(gates[-1] - od),
            "gate_days": [str(x) for x in gates],
        })
        self.pair([row], [row_for(0)])
        with self.assertRaisesRegex(EvidenceError, "E_YEAR_LENGTH_RANGE"):
            verify(self.py, self.kt, self.manifest)

    def test_gap_964_is_rejected(self):
        row = row_for(0)
        od = int(row["open_gate_day"])
        gaps = [964, 42, 42, 42, 42, 42]
        gates = [od]
        for gap in gaps:
            gates.append(gates[-1] + gap)
        row.update({
            "close_gate_day": str(gates[-1]), "last_target_day": str(gates[-1]),
            "length_days": str(gates[-1] - od), "gate_days": [str(x) for x in gates],
        })
        self.pair([row], [row_for(0)])
        with self.assertRaisesRegex(EvidenceError, "E_GATE_GAP_RANGE"):
            verify(self.py, self.kt, self.manifest)

    def test_fixed_c_is_enforced(self):
        row = row_for(0)
        row["calculation_day"] = "-15055670"
        self.pair([row], [row_for(0)])
        with self.assertRaisesRegex(EvidenceError, "E_CALCULATION_DAY"):
            verify(self.py, self.kt, self.manifest)

    def test_missing_or_out_of_order_year_is_rejected(self):
        rows = [row_for(0), row_for(2)]
        self.pair(rows, rows)
        with self.assertRaisesRegex(EvidenceError, "E_YEAR_ORDER"):
            verify(self.py, self.kt, self.manifest)

    def test_source_mismatch_is_fail_first(self):
        a, b = row_for(0), row_for(0)
        for key in ("open_gate_day", "close_gate_day", "first_target_day", "last_target_day"):
            b[key] = str(int(b[key]) + 1)
        b["gate_days"] = [str(int(x) + 1) for x in b["gate_days"]]
        self.pair([a], [b])
        with self.assertRaisesRegex(EvidenceError, "E_SOURCE_MISMATCH"):
            verify(self.py, self.kt, self.manifest)

    def test_noncontiguous_years_are_rejected(self):
        a, b = row_for(0), row_for(1)
        for key in ("open_gate_day", "close_gate_day", "first_target_day", "last_target_day"):
            b[key] = str(int(b[key]) + 1)
        b["gate_days"] = [str(int(x) + 1) for x in b["gate_days"]]
        self.pair([a, b], [a, b])
        with self.assertRaisesRegex(EvidenceError, "E_YEAR_CONTIGUITY"):
            verify(self.py, self.kt, self.manifest)

    def test_wrong_source_pin_is_rejected(self):
        self.pair()
        text = self.py.read_text()
        self.py.write_text(text.replace(SOURCES["PYTHON_REF41"]["source_commit"], "1" * 40, 1))
        with self.assertRaisesRegex(EvidenceError, "E_SOURCE_PIN"):
            verify(self.py, self.kt, self.manifest)

    def test_duplicate_json_key_is_rejected(self):
        self.py.write_text('{"record_type":"header","record_type":"header"}\n')
        write_stream(self.kt, "KOTLIN_PROD_CY", [row_for(0)])
        with self.assertRaisesRegex(EvidenceError, "E_JSON"):
            verify(self.py, self.kt, self.manifest)


if __name__ == "__main__":
    unittest.main()
