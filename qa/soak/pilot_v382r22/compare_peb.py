#!/usr/bin/env python3
import argparse
import collections
import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pilot_v382r21"))
import api_schema as api

R21_ARTIFACT_SHA256 = "3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820"
R21_ARTIFACT_BYTES = 55093
R21_RUN = "47897031732"
R21_COMMIT = "03c99ba678991431543f6cb89687c73fab2ba4a3"
R21_SCHEMA_FILE_SHA256 = "e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd"
EXPECTED_BUILD = 26100
EXPECTED_UBR = 33828
MAX_ACTIVE_BYTES = 16 * 1024 * 1024


def ck(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def load_r21_artifact(path):
    raw = path.read_bytes()
    ck(len(raw) == R21_ARTIFACT_BYTES, "R21 artifact byte-size pin")
    ck(sha(raw) == R21_ARTIFACT_SHA256, "R21 artifact SHA-256 pin")
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        required = {"result.json", "namespace.json", "contract-mappings.json"}
        ck(required <= names, "R21 artifact required members missing")
        result = json.loads(z.read("result.json"))
        namespace = json.loads(z.read("namespace.json"))
        mappings = json.loads(z.read("contract-mappings.json"))
    ck(result["runId"] == R21_RUN, "R21 run ID pin")
    ck(result["githubSha"] == R21_COMMIT, "R21 commit pin")
    ck(result["status"] == "STATIC_NAMESPACE_AND_ONE_HOP_CAPTURED_NOT_ADMITTED", "R21 status pin")
    ck(result["schemaFile"]["sha256"] == R21_SCHEMA_FILE_SHA256, "R21 on-disk schema file hash pin")
    ck(result["priorOs"]["build"] == str(EXPECTED_BUILD), "R21 build pin")
    ck(int(result["priorOs"]["ubr"]) == EXPECTED_UBR, "R21 UBR pin")
    ck(len(mappings) == 43, "R21 contract count pin")
    return raw, result, namespace, mappings


def host_kind_counts(namespace):
    counts = collections.Counter()
    hosts = collections.defaultdict(set)
    for entry in namespace["entries"].values():
        for value in entry["values"]:
            kind = value.get("hostKind", "missing-kind")
            counts[kind] += 1
            if value.get("host"):
                hosts[kind].add(value["host"])
    return {
        "valueCounts": dict(sorted(counts.items())),
        "uniqueHostCounts": {k: len(v) for k, v in sorted(hosts.items())},
        "uniqueHosts": {k: sorted(v) for k, v in sorted(hosts.items())},
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--r21", required=True, type=Path)
    p.add_argument("--peb", required=True, type=Path)
    p.add_argument("--capture", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    result = {
        "schema": "V382R22_ACTIVE_PEB_API_SET_COMPARISON/1",
        "status": "NOT_ACCEPTED",
        "r21Run": R21_RUN,
        "r21Commit": R21_COMMIT,
        "historical_revocation_verified": False,
        "trust_admitted": False,
        "system_images_qualified": False,
        "admitted_engines": 0,
        "native_date_calls": 0,
        "whole_year_credit": 0,
        "independent_engine_credit": 0,
        "loader_resolution_calls": 0,
        "target_executions": 0,
        "process_memory_writes": 0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
    }
    try:
        r21_zip, r21_result, disk_r21, mappings = load_r21_artifact(args.r21)
        capture = json.loads(args.capture.read_text(encoding="utf-8-sig"))
        peb_raw = args.peb.read_bytes()
        ck(0 < len(peb_raw) <= MAX_ACTIVE_BYTES, "active PEB byte cap")
        peb_hash = sha(peb_raw)
        ck(capture["schema"] == "V382R22_ACTIVE_PEB_API_SET_CAPTURE/1", "capture schema")
        ck(capture["readOnly"] is True, "capture not marked read-only")
        ck(capture["processMemoryWrites"] == 0, "capture reports process memory writes")
        ck(capture["targetExecutions"] == 0, "capture reports target executions")
        ck(capture["nativeDateCalls"] == 0, "capture reports Native date calls")
        ck(capture["loaderResolutionCalls"] == 0, "capture reports loader calls")
        ck(capture["architecture"] == "x64", "active capture architecture")
        ck(capture["build"] == EXPECTED_BUILD and capture["ubr"] == EXPECTED_UBR, "active capture OS build/UBR")
        ck(capture["onDiskApiSetSchemaDllSha256"] == R21_SCHEMA_FILE_SHA256, "capture on-disk schema file pin")
        ck(capture["activeNamespaceSha256"] == peb_hash, "active PEB file SHA-256")
        ck(capture["bytesRead"] == len(peb_raw), "active PEB byte count")
        ck(capture["apiSetSchemaVersion"] == 6, "active PEB schema version")
        ck(capture["pebApiSetMapOffset"] == "0x68", "active PEB field offset")

        header = {
            "version": int.from_bytes(peb_raw[0:4], "little"),
            "size": int.from_bytes(peb_raw[4:8], "little"),
            "flags": int.from_bytes(peb_raw[8:12], "little"),
            "count": int.from_bytes(peb_raw[12:16], "little"),
            "entryOffset": int.from_bytes(peb_raw[16:20], "little"),
            "hashOffset": int.from_bytes(peb_raw[20:24], "little"),
            "hashFactor": int.from_bytes(peb_raw[24:28], "little"),
        }
        ck(header["version"] == 6, "active PEB header version")
        ck(header["size"] == len(peb_raw), "active PEB header size")
        ck(header["count"] == capture["apiSetSchemaCount"], "active PEB header count")
        ck(header["size"] == capture["apiSetSchemaSize"], "active PEB header size/capture mismatch")

        active = api.schema(peb_raw)
        ck(active["version"] == 6, "active namespace parser version")
        ck(active["count"] == header["count"], "active namespace parser count")

        system32 = Path(os.environ["SystemRoot"]) / "System32"
        schema_path = system32 / "apisetschema.dll"
        disk_file = api.file_read(schema_path)
        disk_file_hash = sha(disk_file)
        ck(disk_file_hash == R21_SCHEMA_FILE_SHA256, "current on-disk apisetschema.dll hash drift")
        disk_section = api.section(disk_file)
        disk_section_hash = sha(disk_section)
        disk_now = api.schema(disk_section)
        ck(disk_now == disk_r21, "current on-disk namespace differs from pinned R21 namespace")

        contracts = sorted({m["contract"] for m in mappings})
        ck(len(contracts) == 43, "unique contract count")
        contract_rows = []
        active_only = []
        disk_only = []
        missing_both = []
        values_changed = []
        for contract in contracts:
            key = contract[:-4] if contract.lower().endswith(".dll") else contract
            d = disk_now["entries"].get(key)
            a = active["entries"].get(key)
            if d is not None and a is not None:
                status = "EXACT_BOTH_SAME_VALUES" if d == a else "EXACT_BOTH_DIFFERENT_VALUES"
                if d != a:
                    values_changed.append(contract)
            elif d is None and a is not None:
                status = "ACTIVE_PEB_ONLY"
                active_only.append(contract)
            elif d is not None and a is None:
                status = "ON_DISK_ONLY"
                disk_only.append(contract)
            else:
                status = "MISSING_BOTH"
                missing_both.append(contract)
            contract_rows.append({
                "contract": contract,
                "status": status,
                "onDiskEntry": d,
                "activePebEntry": a,
            })

        disk_names = set(disk_now["entries"])
        active_names = set(active["entries"])
        shared_names = disk_names & active_names
        active_only_names = sorted(active_names - disk_names)
        disk_only_names = sorted(disk_names - active_names)
        changed_entry_names = sorted(
            name for name in shared_names if disk_now["entries"][name] != active["entries"][name]
        )

        physical_checks = []
        for contract in contracts:
            if not contract.lower().endswith(".dll") or Path(contract).name != contract:
                physical_checks.append({"contract": contract, "status": "INVALID_CONTRACT_FILENAME"})
                continue
            candidate = system32 / contract
            if not candidate.is_file():
                physical_checks.append({"contract": contract, "status": "NOT_PRESENT_IN_SYSTEM32"})
                continue
            try:
                data = api.file_read(candidate)
                parsed = api.pe.parse_pe(data)
                physical_checks.append({
                    "contract": contract,
                    "status": "PRESENT_AND_STATIC_PE_PARSED",
                    "path": str(candidate),
                    "bytes": len(data),
                    "sha256": sha(data),
                    "machine": parsed.get("machine"),
                    "dll": parsed.get("dll"),
                    "normalImportCount": len(parsed.get("normalImports", [])),
                    "delayImportCount": len(parsed.get("delayImports", [])),
                    "forwardedExportCount": len(parsed.get("forwardedExports", [])),
                })
            except Exception as exc:
                physical_checks.append({
                    "contract": contract,
                    "status": "PRESENT_BUT_PARSE_ERROR",
                    "path": str(candidate),
                    "error": "{}: {}".format(type(exc).__name__, str(exc)[:500]),
                })

        result.update({
            "status": "ACTIVE_PEB_NAMESPACE_CAPTURED_AND_COMPARED_NOT_ADMITTED",
            "capture": capture,
            "activePebNamespace": {
                "version": active["version"],
                "size": active["size"],
                "flags": active["flags"],
                "count": active["count"],
                "hashFactor": active["hashFactor"],
                "sha256": peb_hash,
                "hostKinds": host_kind_counts(active),
            },
            "onDiskNamespace": {
                "version": disk_now["version"],
                "size": disk_now["size"],
                "flags": disk_now["flags"],
                "count": disk_now["count"],
                "hashFactor": disk_now["hashFactor"],
                "sectionSha256": disk_section_hash,
                "fullDllSha256": disk_file_hash,
                "hostKinds": host_kind_counts(disk_now),
            },
            "activeMapBytesIdenticalToOnDiskSection": peb_raw == disk_section,
            "namespaceDiff": {
                "sharedEntryNames": len(shared_names),
                "activeOnlyEntryNames": active_only_names,
                "onDiskOnlyEntryNames": disk_only_names,
                "sharedNamesWithDifferentValues": changed_entry_names,
            },
            "contractComparison": {
                "contractCount": len(contracts),
                "onDiskExact": sum(c["status"] in ("EXACT_BOTH_SAME_VALUES", "EXACT_BOTH_DIFFERENT_VALUES", "ON_DISK_ONLY") for c in contract_rows),
                "activePebExact": sum(c["status"] in ("EXACT_BOTH_SAME_VALUES", "EXACT_BOTH_DIFFERENT_VALUES", "ACTIVE_PEB_ONLY") for c in contract_rows),
                "activePebOnly": active_only,
                "onDiskOnly": disk_only,
                "missingInBoth": missing_both,
                "valuesChanged": values_changed,
                "rows": contract_rows,
            },
            "physicalContractFileCheck": {
                "scope": "exact System32\\<contract>.dll paths only; no recursive, WinSxS, KnownDLL, or loader search",
                "presentAndParsed": sum(x["status"] == "PRESENT_AND_STATIC_PE_PARSED" for x in physical_checks),
                "notPresent": sum(x["status"] == "NOT_PRESENT_IN_SYSTEM32" for x in physical_checks),
                "parseErrors": sum(x["status"] == "PRESENT_BUT_PARSE_ERROR" for x in physical_checks),
                "rows": physical_checks,
            },
            "parserSelftest": api.selftest(),
            "qualification": False,
        })
        write_json(args.out / "active-peb-vs-disk.json", {
            "activeMapBytesIdenticalToOnDiskSection": peb_raw == disk_section,
            "namespaceDiff": result["namespaceDiff"],
            "contractComparison": result["contractComparison"],
        })
        write_json(args.out / "contract-physical-file-check.json", result["physicalContractFileCheck"])
    except Exception as exc:
        result["failure"] = {
            "type": type(exc).__name__,
            "message": str(exc)[:2000],
        }
        write_json(args.out / "result.json", result)
        raise
    finally:
        write_json(args.out / "result.json", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
