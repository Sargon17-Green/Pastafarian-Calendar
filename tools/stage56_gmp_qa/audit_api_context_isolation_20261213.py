#!/usr/bin/env python3
"""Auditor bebas untuk bukti pengasingan konteks API PHP."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from zipfile import ZipFile
from itertools import accumulate
from bisect import bisect_left
from pathlib import Path


BASE_SHA = "af817e83cd79336e3bdc349c166e01118000b4be"
BRANCH = "qa/php-malay-stage56-production-candidate-20261210"
API_SHA = "a5a5ff7c5224b736d11e4046a516c017f9dd7805"
SOURCE_SHAS = {
    "src/Patches/Stage56OptInDateTupleApi56.php": API_SHA,
    "src/Patches/Stage56YearStructureValidator56.php": "38e1e804c8ee54ac01487490193ee56b9a088ae3",
    "src/Patches/CanonicalJdnBoundary56.php": "10104e21335e04f59255e779e0963e22e6c38a4d",
    "src/Patches/ContextualYear5000Anchor56.php": "6c0169b5705f1a4b06f96001e1b48210e057d9b1",
    "src/Patches/DateTuplePatch23.php": "b64cba16043238edb9ea4df243506a0607899305",
    "src/Patches/YearStructureProvider56.php": "8d4afe6838a31f76a8a94f5196c8f6c9e30fe73d",
    "tests/bootstrap.php": "19d5cacaf7ef01f8e3f4265c03462eb66b952d19",
    "tests/fixtures/stage56_opt_in_api_20261211.json": "5c005bb7dd3d1b28c12be51c25f75f081e2e871e",
    "src/BootstrapKernel.php": "c3941d94374369d0fa188346a894aa553b10ee2c",
    "src/SourceLanguageCatalog.php": "e01ddb69525e866bad46b943189c3f5050750a03",
    "src/BigInt.php": "049bdf73242b24a51357da1ab832df6c92c69d83",
    "src/BootstrapInfrastructure.php": "98f03ac02dcabd3668e7f1de1c168d901ecd39df",
}


def need(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("AUDIT_FAIL:" + message)


def parse_kv(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            result[key] = value
    return result


def parse_source_shas(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2:
            result[parts[0]] = parts[1]
    return result


def semak_saksi(asas, fixture):
    p = asas / "qa/bukti/sampul_20261212/sampul.zip"
    cap = fixture["provenance"]
    need(hashlib.sha256(p.read_bytes()).hexdigest() == cap["artifact_zip_sha256"], "cap-arkib")
    with ZipFile(p) as z:
        need(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())) == 18, "crc")
        data = {k: z.read(k) for k in z.namelist()}
    need(sorted(data.pop("SHA256SUMS").decode().splitlines()) ==
         sorted(f"{hashlib.sha256(v).hexdigest()}  ./{k}" for k, v in data.items()), "manifes")
    need(hashlib.sha256(data["saksi.json"]).hexdigest() == cap["saksi_json_sha256"], "cap-saksi")
    peta = fixture["gate_positions"]
    asal = json.loads((asas / "tests/fixtures/stage56_opt_in_api_20261211.json").read_bytes())
    need(asal["gate_positions"] == peta and len(peta) == 27, "peta-asal")
    pilihan = fixture["contexts"] + [fixture["out_of_range_context"]]
    for i, (a, b) in enumerate(zip(pilihan, json.loads(data["saksi.json"])[3:], strict=True)):
        need(b["calculation_jdn"] == a["calculation_jdn"] and a["years"] == b["years"]
             and b["source_commit"] == fixture["source_scroll_commit"], "saksi-tahun")
        g = b["gate_positions"]
        need(all(g[k] == peta[k] for k in g.keys() & peta.keys()), "peta-saksi")
        if i < 2:
            need(a["saksi_gate_positions"] == g and not g.keys() - peta.keys(), "julat-saksi")
        else:
            need(g.keys() - peta.keys() == {"-14", "-13"}, "julat-negatif")


def rujukan(asas, fixture, i, sasaran):
    """Cari sempadan terkumpul secara terus bagi struktur sintetik sahaja."""
    src = (asas / "src/SourceLanguageCatalog.php").read_text(encoding="utf-8")
    def katalog(nama, bil):
        blok = src.split("private const " + nama + " = [", 1)[1].split("];", 1)[0]
        hasil = {int(k): v for k, v in re.findall(r"(\d+) => '([^']*)'", blok)}
        need(set(hasil) == set(range(1, bil+1)), "katalog-" + nama)
        return hasil

    potongan, bulan = katalog("CUTLETS", 17), katalog("MONTHS", 47)
    def hujung(n, k):
        q, r = divmod(n, k)
        return list(accumulate(q + (j < r if i == 0 else j >= k-r) for j in range(k)))

    peta = fixture["gate_positions"]
    hasil = []
    for t in sasaran:
        y, = (y for y in fixture["contexts"][i]["years"].values()
              if y["openGateDay"] < t <= y["closeGateDay"])
        a, b = y["openGateIndex"], y["closeGateIndex"]
        batas = [peta[str(a+j)] for j in [0] + hujung(b-a, 6)]
        j = bisect_left(batas, t) - 1
        n = y["closeGateDay"] - y["openGateDay"]
        m = max(3, (n + 122) // 123)
        akhir = [0] + hujung(n, m)
        d = t - y["openGateDay"]
        k = bisect_left(akhir, d) - 1
        hasil.append([y["number"], potongan[(j+i) % 6 + 1], t - batas[j],
                      bulan[(k+i) % m + 1], d - akhir[k]])
    return hasil


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--php-json", required=True, type=Path)
    parser.add_argument("--php-stderr", required=True, type=Path)
    parser.add_argument("--php-exit", required=True, type=Path)
    parser.add_argument("--time", required=True, type=Path)
    parser.add_argument("--branch", required=True, type=Path)
    parser.add_argument("--source-shas", required=True, type=Path)
    parser.add_argument("--diff", required=True, type=Path)
    args = parser.parse_args()

    fixture_raw = args.fixture.read_bytes()
    fixture = json.loads(fixture_raw)
    need(hashlib.sha256(fixture_raw).hexdigest() ==
         "b83a4e4381fd039641c1c458525e35d54054264e561d7c8d3dcc15b2ea632033", "cap-fixtur")
    asas = Path(__file__).resolve().parents[2]
    pin = (args.source_shas.parent / "bigint.txt").read_text().splitlines()
    need(pin == [SOURCE_SHAS["src/BigInt.php"]] * 2 + ["3ec9a816ed2c704998018abab36efa5a8e98d20c"], "cap-dua-sumber")
    semak_saksi(asas, fixture)
    data = json.loads(args.php_json.read_text(encoding="utf-8"))
    need(args.php_stderr.read_bytes() == b"", "stderr-not-empty")
    need(args.php_exit.read_text(encoding="utf-8").strip() == "0", "php-exit-not-zero")

    branch = parse_kv(args.branch)
    need(branch.get("branch") == BRANCH, "wrong-branch")
    need(branch.get("base") == BASE_SHA, "wrong-verified-base")
    need(bool(re.fullmatch(r"[0-9a-f]{40}", branch.get("head", ""))), "invalid-head-sha")

    source_shas = parse_source_shas(args.source_shas)
    need(source_shas == SOURCE_SHAS, "source-blob-sha-mismatch")
    changed = [line.strip() for line in args.diff.read_text(encoding="utf-8").splitlines() if line.strip()]
    need(bool(changed), "empty-qa-diff")
    need(all(not path.startswith("src/") for path in changed), "source-file-changed")

    fixture_sha = hashlib.sha256(fixture_raw).hexdigest()
    need(data["fixture_sha256"] == fixture_sha, "fixture-sha-mismatch")
    need(data["project_id"] == "PC-BRANCH-PHP-MALAY", "project-id")
    need(data["status"] == "PASS_API_CONTEXT_ISOLATION_ONLY_NOT_STAGE56_ACCEPTANCE", "result-status")
    need(data["stage56_accepted"] is False, "stage56-must-remain-not-accepted")
    need(data["source_scroll_commit"] == fixture["source_scroll_commit"], "scroll-source")
    need(data["source_php_commit"] == fixture["source_php_commit"], "php-source")
    need(data["api_blob_sha1"] == API_SHA, "api-blob")
    need(data["structure_origin"] == "SYNTHETIC_VALIDATOR_ONLY", "synthetic-fixture-label")
    need(data["provider_class_replaced"] is True and data["real_provider_loaded"] is False, "provider-replacement")
    need(data["provider_class_file"].endswith("api_context_isolation_20261213.php"), "provider-file")

    need(data["php_version"] == "8.3.37", "php-version")
    need(data["php_int_size"] == 8, "php-not-64-bit")
    need(data["memory_limit"] == "512M", "php-memory-limit")
    need(data["peak_memory_bytes"] <= 512 * 1024 * 1024, "php-peak-memory")
    need(data["elapsed_seconds"] < 180, "php-time-limit")

    contexts = {entry["calculation_jdn"]: entry for entry in fixture["contexts"]}
    need(data["contexts"] == [-13333902, -13333901], "context-order")
    need(data["target_count"] == 9 and len(data["targets"]) == 9, "target-count")
    year_counts = {4999: 0, 5000: 0, 5001: 0}
    for target in data["targets"]:
        matching = []
        for context_id in data["contexts"]:
            years = contexts[context_id]["years"]
            year = next(
                (record for record in years.values()
                 if target > record["openGateDay"] and target <= record["closeGateDay"]),
                None,
            )
            need(year is not None, f"target-outside-context:{target}:{context_id}")
            matching.append(year["number"])
        need(matching[0] == matching[1], f"target-year-disagrees:{target}")
        year_counts[matching[0]] += 1
    need(year_counts == {4999: 3, 5000: 3, 5001: 3}, "three-targets-per-year")

    need(data["batches_successful"] == 6, "successful-batch-count")
    need(len(set(data["targets"])) == 9, "sasaran-berulang")
    a, b = [rujukan(asas, fixture, i, data["targets"]) for i in (0, 1)]
    need(all(x != y for x, y in zip(a, b, strict=True)), "rujukan-sama")
    need(json.dumps(data["tuple_sebenar"]) == json.dumps([a, b, b, a, a, a]), "tuple-sebenar")
    need(data["tuple_count"] == 54, "tuple-count")
    need(data["component_count"] == 270, "component-count")
    need(data["same_target_distinct"] == 9, "context-tuples-not-distinct")
    need(data["order_checks"] == {"A_THEN_B": True, "B_THEN_A": True}, "order-checks")

    for name in [
        "A_THEN_B_A", "A_THEN_B_B", "B_THEN_A_B", "B_THEN_A_A",
        "CROSS_STRUCTURE_RECOVERY_A", "PARTIAL_FAILURE_RECOVERY_A",
    ]:
        calls = data["provider_calls_per_batch"][name]
        need(calls == {"4999": 1, "5000": 1, "5001": 1}, f"cache-call-count:{name}")

    need(data["cross_context_witness_rejected"] == "STAGE56_API_TRUSTED_MAP_CONTEXT", "cross-witness")
    need(data["cross_context_structure_rejected"] == "STAGE56_API_CUTLET_GATE_OR_NAME_MISMATCH", "cross-structure")
    need(data["cross_structure_recovery"] is True, "cross-structure-recovery")
    need(data["partial_failure_rejected"] == "API_TEST_PROVIDER_FAIL_ONCE", "partial-failure")
    need(data["partial_calls_before_failure"] == {"4999": 1, "5000": 1}, "partial-call-order")
    need(data["partial_failure_recovery"] is True, "partial-failure-recovery")
    need(data["batch_limit_rejected"] == "STAGE56_API_TARGET_BATCH", "batch-limit")
    need(data["batch_limit_no_provider_calls"] is True, "batch-limit-provider-side-effect")
    need(data["out_of_range_context_rejected"] == "STAGE56_API_GATE_MISSING_OR_TYPE", "range-must-not-expand")

    properties = set(data["api_properties"])
    need(properties == {
        "kernel", "calculationJdn", "sourceCommit", "anchorCandidate", "trustedAnchor",
        "proposedYears", "canonicalYears", "trustedYears", "gateDays", "maxSteps",
    }, "api-instance-property-set")
    need(len(data["structure_hashes"]) == 2, "structure-context-count")
    for context_id, year_hashes in data["structure_hashes"].items():
        need(set(year_hashes) == {"4999", "5000", "5001"}, f"structure-years:{context_id}")
        need(all(re.fullmatch(r"[0-9a-f]{64}", value) for value in year_hashes.values()), "structure-hash-format")

    time_text = args.time.read_text(encoding="utf-8", errors="replace")
    rss = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", time_text)
    need(rss is not None, "missing-rss")
    rss_kib = int(rss.group(1))
    need(rss_kib <= 524288, "rss-limit")

    print(json.dumps({
        "status": "PASS_API_CONTEXT_ISOLATION_ONLY_NOT_STAGE56_ACCEPTANCE",
        "fixture_sha256": fixture_sha,
        "targets": data["targets"],
        "successful_batches": data["batches_successful"],
        "tuples": data["tuple_count"],
        "components": data["component_count"],
        "rss_kib": rss_kib,
        "elapsed_seconds": data["elapsed_seconds"],
        "stage56_accepted": False,
    }, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
