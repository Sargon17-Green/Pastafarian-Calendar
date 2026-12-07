#!/usr/bin/env python3
# R23 dispatch marker: this bounded script replays the v6 hash lookup only; it does not invoke the Windows loader.
import argparse
import collections
import hashlib
import json
import os
import struct
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pilot_v382r21"))
import api_schema as api

R21_ZIP_SHA256 = "3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820"
R21_ZIP_BYTES = 55093
R21_RUN = "47897031732"
R21_COMMIT = "03c99ba678991431543f6cb89687c73fab2ba4a3"
R22_ZIP_SHA256 = "7fb2632ac49b38b63a3cf10fba90cab7d684c0dd7e9c4eabe6303246d2e9c9e0"
R22_ZIP_BYTES = 33213
R22_RUN = "47899326843"
R22_COMMIT = "89be83b8ccbaeddd0aafebe80478db94f72e3870"
R22_ACTIVE_RAW_SHA256 = "5ba5041e11691e4228294e4c9c438ab5c8c4a6cb0b8b534bc0e9bd24e1acfbf7"
R21_DISK_FILE_SHA256 = "e4e111f07f5f2fb357ef9dba5acc17872a58161876b24c3548aa30de3082c8fd"
EXPECTED_BUILD = 26100
EXPECTED_UBR = 33828
MAX_SCHEMA_BYTES = 16 * 1024 * 1024
ALGORITHM_SOURCE = "https://github.com/hfiref0x/WinObjEx64/blob/da737fe22736917446869138deb2809d85834d91/Source/Shared/ntos/ntldr.c"


def ck(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def read_zip(path, expected_bytes, expected_sha, required):
    raw = path.read_bytes()
    ck(len(raw) == expected_bytes, "{} artifact byte-size pin".format(path.name))
    ck(sha(raw) == expected_sha, "{} artifact SHA-256 pin".format(path.name))
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        ck(set(required) <= names, "{} required members missing".format(path.name))
        return raw, z


def read_utf16(raw, offset, length, label):
    ck(length % 2 == 0, label + " odd UTF-16 byte length")
    ck(0 <= offset <= len(raw) and 0 <= length <= len(raw) - offset, label + " string bounds")
    return raw[offset:offset + length].decode("utf-16le")


def parse_raw_namespace(raw, label):
    ck(0 < len(raw) <= MAX_SCHEMA_BYTES, label + " schema size cap")
    parsed = api.schema(raw)
    version, size, flags, count, entry_offset, hash_offset, hash_factor = struct.unpack_from("<7I", raw, 0)
    ck(version == 6 and size == len(raw), label + " v6 header")
    ck(1 <= count <= 4096, label + " namespace count")
    ck(entry_offset >= 28 and entry_offset + count * 24 <= size, label + " entry table bounds")
    ck(hash_offset >= 28 and hash_offset + count * 8 <= size, label + " hash table bounds")
    hashes = [struct.unpack_from("<II", raw, hash_offset + i * 8) for i in range(count)]
    ck(all(hashes[i][0] <= hashes[i + 1][0] for i in range(count - 1)), label + " hash table not sorted")
    entries = []
    for index in range(count):
        eflags, name_offset, name_length, hashed_length, value_offset, value_count = struct.unpack_from(
            "<6I", raw, entry_offset + index * 24
        )
        name = read_utf16(raw, name_offset, name_length, label + " entry name")
        ck(value_count <= 256, label + " value count cap")
        ck(value_offset <= size and value_count * 20 <= size - value_offset, label + " value table bounds")
        values = []
        for j in range(value_count):
            vflags, alias_offset, alias_length, host_offset, host_length = struct.unpack_from(
                "<5I", raw, value_offset + j * 20
            )
            alias = read_utf16(raw, alias_offset, alias_length, label + " alias")
            host = read_utf16(raw, host_offset, host_length, label + " host")
            values.append({"flags": vflags, "alias": alias, "host": host})
        entries.append({
            "index": index,
            "flags": eflags,
            "name": name,
            "nameLength": name_length,
            "hashNameLength": hashed_length,
            "valueCount": value_count,
            "values": values,
        })
    ck(parsed["count"] == count and parsed["size"] == size, label + " independent parser disagreement")
    return {
        "version": version,
        "size": size,
        "flags": flags,
        "count": count,
        "entryOffset": entry_offset,
        "hashOffset": hash_offset,
        "hashFactor": hash_factor,
        "hashes": hashes,
        "entries": entries,
    }


def loader_request_prefix(contract):
    name = contract.lower()
    ck(name.endswith(".dll"), "contract extension: " + contract)
    base = name[:-4]
    ck("-" in base, "contract lacks minor-version delimiter: " + contract)
    prefix, minor = base.rsplit("-", 1)
    ck(minor.isdigit() and prefix, "contract minor-version component: " + contract)
    return prefix, minor


def hash_name(prefix, factor):
    value = 0
    for char in prefix:
        value = (value * factor + ord(char.lower())) & 0xFFFFFFFF
    return value


def lookup_contract(ns, contract, label):
    prefix, requested_minor = loader_request_prefix(contract)
    lookup_hash = hash_name(prefix, ns["hashFactor"])
    matches = [(pos, idx) for pos, (value, idx) in enumerate(ns["hashes"]) if value == lookup_hash]
    ck(len(matches) == 1, "{} {} hash collision/miss: {}".format(label, contract, len(matches)))
    low, high = 0, len(ns["hashes"]) - 1
    binary_position = None
    binary_entry_index = None
    while low <= high:
        middle = (low + high) // 2
        value, index = ns["hashes"][middle]
        if lookup_hash < value:
            high = middle - 1
        elif lookup_hash > value:
            low = middle + 1
        else:
            binary_position = middle
            binary_entry_index = index
            break
    ck(binary_position is not None, label + " binary hash search missed " + contract)
    hash_position, entry_index = matches[0]
    ck(binary_position == hash_position and binary_entry_index == entry_index,
       label + " binary hash search disagrees with unique hash entry")
    ck(0 <= entry_index < ns["count"], label + " hash entry index out of range")
    entry = ns["entries"][entry_index]
    hashed_chars = entry["hashNameLength"] // 2
    ck(entry["hashNameLength"] % 2 == 0, label + " odd HashNameLength")
    ck(hashed_chars == len(prefix), label + " HashNameLength mismatch for " + contract)
    ck(entry["name"][:hashed_chars].lower() == prefix, label + " hash-prefix comparison failed for " + contract)
    ck(entry["nameLength"] >= entry["hashNameLength"], label + " NameLength shorter than HashNameLength")
    return {
        "contract": contract,
        "requestPrefix": prefix,
        "requestedMinor": requested_minor,
        "lookupHash": lookup_hash,
        "hashTablePosition": hash_position,
        "namespaceEntryIndex": entry_index,
        "selectedEntryName": entry["name"],
        "fullNameExact": entry["name"] == contract[:-4],
        "hashNameLengthBytes": entry["hashNameLength"],
        "values": entry["values"],
    }


def image_references(system_images, contracts):
    result = {c: [] for c in contracts}
    for image in system_images:
        parent = image["name"].lower()
        for relation, key in (("normal", "normal"), ("delay", "delay")):
            for module in image.get(key, []):
                if module in result:
                    result[module].append({"from": parent, "relation": relation})
        for item in image.get("forwarders", []):
            module = item["module"]
            if module in result:
                result[module].append({
                    "from": parent,
                    "relation": "forwarder",
                    "symbol": item.get("symbol"),
                })
    return result


def select_value_candidates(values, references):
    ck(bool(values) and values[0]["alias"] == "", "missing default API-set value")
    aliases = values[1:]
    alias_rows = []
    ref_rows = []
    for ref in references:
        parent = ref["from"].lower()
        matches = [v for v in aliases if v["alias"].lower() == parent]
        ck(len(matches) <= 1, "duplicate parent alias: " + parent)
        selected = matches[0] if matches else values[0]
        row = {
            **ref,
            "selection": "parent-alias-override" if matches else "default-value-entry",
            "candidateHost": selected["host"],
        }
        ref_rows.append(row)
        if matches:
            alias_rows.append(row)
    return {
        "defaultHost": values[0]["host"],
        "parentAliases": aliases,
        "referenceCount": len(references),
        "referenceRows": ref_rows,
        "parentAliasMatches": alias_rows,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--r21", required=True, type=Path)
    p.add_argument("--r22", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": "V382R23_API_SET_V6_HASH_PREFIX_REPLAY/1",
        "status": "NOT_ACCEPTED",
        "algorithmSource": ALGORITHM_SOURCE,
        "algorithmDescription": "Remove .dll and the final minor-version component; hash the remaining UTF-16 name prefix using HashFactor; binary-search the sorted v6 hash table; compare the prefix using API_SET_NAMESPACE_ENTRY.HashNameLength.",
        "historical_revocation_verified": False,
        "trust_admitted": False,
        "system_images_qualified": False,
        "admitted_engines": 0,
        "native_date_calls": 0,
        "whole_year_credit": 0,
        "independent_engine_credit": 0,
        "loader_calls": 0,
        "target_executions": 0,
        "process_memory_writes": 0,
        "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
    }
    try:
        _, z21 = read_zip(args.r21, R21_ZIP_BYTES, R21_ZIP_SHA256,
                          ["result.json", "namespace.json", "contract-mappings.json", "system-images.json"])
        r21_result = json.loads(z21.read("result.json"))
        r21_disk_json = json.loads(z21.read("namespace.json"))
        mappings = json.loads(z21.read("contract-mappings.json"))
        system_images = json.loads(z21.read("system-images.json"))
        ck(r21_result["runId"] == R21_RUN and r21_result["githubSha"] == R21_COMMIT, "R21 identity pin")
        ck(r21_result["status"] == "STATIC_NAMESPACE_AND_ONE_HOP_CAPTURED_NOT_ADMITTED", "R21 status")
        ck(r21_result["schemaFile"]["sha256"] == R21_DISK_FILE_SHA256, "R21 disk file pin")
        ck(len(mappings) == 43 and len(system_images) == 41, "R21 evidence cardinality")

        _, z22 = read_zip(args.r22, R22_ZIP_BYTES, R22_ZIP_SHA256,
                          ["result.json", "active-peb-capture.json", "active-peb-namespace.bin"])
        r22_result = json.loads(z22.read("result.json"))
        capture = json.loads(z22.read("active-peb-capture.json"))
        active_raw = z22.read("active-peb-namespace.bin")
        ck(r22_result["r21Run"] == R21_RUN, "R22 predecessor run")
        ck(r22_result["status"] == "ACTIVE_PEB_NAMESPACE_CAPTURED_AND_COMPARED_NOT_ADMITTED", "R22 status")
        ck(r22_result["activePebNamespace"]["sha256"] == R22_ACTIVE_RAW_SHA256, "R22 active raw pin")
        ck(sha(active_raw) == R22_ACTIVE_RAW_SHA256, "R22 active raw SHA-256")
        ck(capture["readOnly"] is True and capture["processMemoryWrites"] == 0, "R22 read-only capture")
        ck(capture["loaderResolutionCalls"] == 0 and capture["targetExecutions"] == 0, "R22 no loader/target execution")
        ck(capture["architecture"] == "x64" and capture["pebApiSetMapOffset"] == "0x68", "R22 PEB layout")
        ck(capture["build"] == EXPECTED_BUILD and capture["ubr"] == EXPECTED_UBR, "R22 OS build")
        ck(capture["onDiskApiSetSchemaDllSha256"] == R21_DISK_FILE_SHA256, "R22 disk schema file pin")

        system_root = Path(os.environ["SystemRoot"])
        disk_file = api.file_read(system_root / "System32" / "apisetschema.dll")
        ck(sha(disk_file) == R21_DISK_FILE_SHA256, "current disk apisetschema.dll drift")
        disk_raw = api.section(disk_file)
        disk_ns = parse_raw_namespace(disk_raw, "on-disk")
        active_ns = parse_raw_namespace(active_raw, "active PEB")
        ck(disk_ns["version"] == 6 and active_ns["version"] == 6, "schema version")
        ck(disk_ns["hashFactor"] == 31 and active_ns["hashFactor"] == 31, "HashFactor")
        ck(disk_ns["count"] == 981 and active_ns["count"] == 982, "R21/R22 namespace counts")
        ck(disk_ns["size"] == 127008 and active_ns["size"] == 127672, "R21/R22 namespace sizes")

        disk_parsed = api.schema(disk_raw)
        active_parsed = api.schema(active_raw)
        ck(disk_parsed == r21_disk_json, "current on-disk parser differs from pinned R21 namespace")
        ck(active_parsed["count"] == r22_result["activePebNamespace"]["count"], "active parser/R22 count")
        ck(active_parsed["size"] == r22_result["activePebNamespace"]["size"], "active parser/R22 size")

        contracts = sorted({m["contract"] for m in mappings})
        ck(len(contracts) == 43, "unique R21 contract count")
        refs = image_references(system_images, set(contracts))
        disk_rows = []
        active_rows = []
        combined_rows = []
        selected_names = set()
        request_hashes = set()
        for contract in contracts:
            d = lookup_contract(disk_ns, contract, "disk")
            a = lookup_contract(active_ns, contract, "active")
            ck(d["selectedEntryName"] == a["selectedEntryName"], "disk/active selected entry name drift: " + contract)
            ck(d["values"] == a["values"], "disk/active host value drift: " + contract)
            ck(d["lookupHash"] == a["lookupHash"], "disk/active request hash drift: " + contract)
            ck(d["requestPrefix"] == a["requestPrefix"], "disk/active request prefix drift: " + contract)
            selected_names.add(d["selectedEntryName"])
            request_hashes.add(d["lookupHash"])
            reference_selection = select_value_candidates(d["values"], refs[contract])
            combined_rows.append({
                "contract": contract,
                "r21ExactFullNameStatus": next(m["status"] for m in mappings if m["contract"] == contract),
                "diskLookup": d,
                "activePebLookup": a,
                "diskAndActiveValuesIdentical": True,
                "systemImageReferences": reference_selection,
            })
            disk_rows.append(d)
            active_rows.append(a)

        host_names = sorted({
            value["host"]
            for row in disk_rows
            for value in row["values"]
            if value["host"]
        })
        image_by_name = {r["name"].lower(): r for r in system_images}
        host_images = []
        for host in host_names:
            image = image_by_name.get(host.lower())
            host_images.append({
                "host": host,
                "presentInR21SystemImageSet": image is not None,
                "path": image.get("path") if image else None,
                "bytes": image.get("bytes") if image else None,
                "sha256": image.get("sha256") if image else None,
                "dll": image.get("dll") if image else None,
            })

        all_refs = [ref for contract in contracts for ref in refs[contract]]
        relation_counts = dict(collections.Counter(r["relation"] for r in all_refs))
        alias_match_count = sum(len(row["systemImageReferences"]["parentAliasMatches"]) for row in combined_rows)
        exact_count = sum(row["r21ExactFullNameStatus"] == "EXACT_NAMESPACE_ENTRY" for row in combined_rows)
        prefix_only_count = len(combined_rows) - exact_count
        unique_hash_count = len(request_hashes)

        result.update({
            "status": "V6_HASH_TABLE_LOOKUP_REPLAYED_NOT_RUNTIME_ADMITTED",
            "runner": {"build": EXPECTED_BUILD, "ubr": EXPECTED_UBR},
            "onDiskNamespace": {
                "version": disk_ns["version"],
                "size": disk_ns["size"],
                "count": disk_ns["count"],
                "hashFactor": disk_ns["hashFactor"],
                "rawSectionSha256": sha(disk_raw),
            },
            "activePebNamespace": {
                "version": active_ns["version"],
                "size": active_ns["size"],
                "count": active_ns["count"],
                "hashFactor": active_ns["hashFactor"],
                "rawNamespaceSha256": sha(active_raw),
            },
            "lookupSummary": {
                "contractRequests": len(combined_rows),
                "fullNameExactBeforePrefixReplay": exact_count,
                "minorSuffixPrefixMatches": prefix_only_count,
                "hashTableLookupsPassedOnDisk": len(disk_rows),
                "hashTableLookupsPassedInActivePeb": len(active_rows),
                "uniqueRequestHashes": unique_hash_count,
                "uniqueSelectedNamespaceEntries": len(selected_names),
                "hashCollisionsForRequestedContracts": 0,
                "diskAndActiveSelectedNamesAndValuesIdentical": True,
            },
            "referenceSummary": {
                "systemImageCount": len(system_images),
                "contractReferenceCount": len(all_refs),
                "relationCounts": relation_counts,
                "parentAliasMatchCount": alias_match_count,
                "contractsWithoutReferenceInCurrentR21SystemImageSet": [c for c in contracts if not refs[c]],
            },
            "hostImageCandidates": host_images,
            "contracts": combined_rows,
            "sourceLimit": "Static replay of reverse-engineered ntdll v6 lookup behavior; no Windows loader function invoked and no actual module load observed.",
            "qualification": False,
        })
        write_json(args.out / "hash-prefix-contracts.json", {
            "algorithmSource": ALGORITHM_SOURCE,
            "lookupSummary": result["lookupSummary"],
            "contracts": combined_rows,
        })
        write_json(args.out / "system-image-host-candidates.json", {
            "referenceSummary": result["referenceSummary"],
            "hostImageCandidates": host_images,
        })
    except Exception as exc:
        result["failure"] = {"type": type(exc).__name__, "message": str(exc)[:2000]}
        write_json(args.out / "result.json", result)
        raise
    finally:
        write_json(args.out / "result.json", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
