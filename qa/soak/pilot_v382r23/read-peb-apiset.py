"""Read the current process's PEB ApiSetMap without loading project targets.

Build-pinned, read-only diagnostic for Windows Server 2025 x64 build 26100.33828.
PEB offset and schema structures are private/undocumented; this is evidence capture,
not a supported production API or a loader-resolution certification.
"""
import argparse
import ctypes
import hashlib
import json
import os
import re
import struct
import sys
import traceback
import zipfile
from pathlib import Path

PEB_APISET_MAP_OFFSET_X64 = 0x68
EXPECTED_BUILD = "26100"
EXPECTED_UBR = 33828
R21_ARTIFACT_SHA256 = "3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820"
R21_ARTIFACT_ID = 16094536537

class PROCESS_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("ExitStatus", ctypes.c_long),
        ("PebBaseAddress", ctypes.c_void_p),
        ("AffinityMask", ctypes.c_size_t),
        ("BasePriority", ctypes.c_long),
        ("UniqueProcessId", ctypes.c_size_t),
        ("InheritedFromUniqueProcessId", ctypes.c_size_t),
    ]

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def win_os_info():
    import winreg
    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
    try:
        build = str(winreg.QueryValueEx(key, "CurrentBuildNumber")[0])
        ubr = int(winreg.QueryValueEx(key, "UBR")[0])
        product = str(winreg.QueryValueEx(key, "ProductName")[0])
        display = str(winreg.QueryValueEx(key, "DisplayVersion")[0])
    finally:
        winreg.CloseKey(key)
    return {
        "productName": product,
        "displayVersion": display,
        "build": build,
        "ubr": ubr,
        "architecture": os.environ.get("PROCESSOR_ARCHITECTURE", ""),
        "processBits": ctypes.sizeof(ctypes.c_void_p) * 8,
    }

def read_current_process_memory(address, length):
    if not address or length < 0 or length > 16 * 1024 * 1024:
        raise ValueError("invalid ReadProcessMemory range")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.ReadProcessMemory.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
        ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)
    ]
    kernel32.ReadProcessMemory.restype = ctypes.c_int
    process = kernel32.GetCurrentProcess()
    buffer = ctypes.create_string_buffer(length)
    received = ctypes.c_size_t(0)
    ok = kernel32.ReadProcessMemory(
        process, ctypes.c_void_p(address), ctypes.cast(buffer, ctypes.c_void_p),
        length, ctypes.byref(received)
    )
    if not ok or received.value != length:
        raise OSError(ctypes.get_last_error(), "ReadProcessMemory failed or was partial")
    return buffer.raw[:length]

def current_peb_address():
    ntdll = ctypes.WinDLL("ntdll", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.argtypes = []
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    ntdll.NtQueryInformationProcess.argtypes = [
        ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p,
        ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong)
    ]
    ntdll.NtQueryInformationProcess.restype = ctypes.c_long
    pbi = PROCESS_BASIC_INFORMATION()
    returned = ctypes.c_ulong(0)
    status = ntdll.NtQueryInformationProcess(
        kernel32.GetCurrentProcess(), 0, ctypes.byref(pbi),
        ctypes.sizeof(pbi), ctypes.byref(returned)
    )
    if status != 0:
        raise OSError("NtQueryInformationProcess NTSTATUS 0x%08X" % (status & 0xffffffff))
    if returned.value < ctypes.sizeof(pbi) or not pbi.PebBaseAddress:
        raise ValueError("invalid PROCESS_BASIC_INFORMATION result")
    return int(pbi.PebBaseAddress), status, returned.value, ctypes.sizeof(pbi)

def read_utf16(raw, offset, length):
    if length == 0:
        return ""
    if length % 2 or length > 4096 or offset < 0 or offset + length > len(raw):
        raise ValueError("invalid UTF-16 schema string bounds")
    return raw[offset:offset + length].decode("utf-16-le", errors="strict").lower()

def host_kind(host):
    if not host:
        return "empty"
    ext = host.rsplit(".", 1)[-1].lower() if "." in host else ""
    return {
        "dll": "user-mode-dll",
        "sys": "sys-driver-candidate",
        "drv": "user-mode-driver",
    }.get(ext, "other")

def parse_active_namespace(raw):
    if len(raw) < 28:
        raise ValueError("API_SET_NAMESPACE header truncated")
    version, size, flags, count, entry_offset, hash_offset, hash_factor = struct.unpack_from("<7I", raw, 0)
    if version != 6:
        raise ValueError("unexpected active API-set schema version %d" % version)
    if size != len(raw) or size < 28 or size > 16 * 1024 * 1024:
        raise ValueError("active API-set namespace size invalid")
    if count < 1 or count > 10000:
        raise ValueError("active API-set namespace count invalid")
    if entry_offset < 28 or entry_offset + 24 * count > size:
        raise ValueError("active API-set entry table bounds invalid")
    if hash_offset < 28 or hash_offset + 8 * count > size:
        raise ValueError("active API-set hash table bounds invalid")
    entries = {}
    entry_order = []
    for i in range(count):
        flags_e, name_off, name_len, hashed_len, value_off, value_count = struct.unpack_from(
            "<6I", raw, entry_offset + 24 * i
        )
        name = read_utf16(raw, name_off, name_len)
        if not name or not re.fullmatch(r"[a-z0-9_.+-]+", name):
            raise ValueError("invalid API-set namespace entry name")
        if name in entries:
            raise ValueError("duplicate API-set namespace entry")
        if hashed_len % 2 or hashed_len > name_len or value_count > 256:
            raise ValueError("invalid API-set entry lengths")
        if value_count and (value_off < 28 or value_off + 20 * value_count > size):
            raise ValueError("API-set value table bounds invalid")
        values = []
        for j in range(value_count):
            value_flags, alias_off, alias_len, host_off, host_len = struct.unpack_from(
                "<5I", raw, value_off + 20 * j
            )
            alias = read_utf16(raw, alias_off, alias_len)
            host = read_utf16(raw, host_off, host_len)
            values.append({
                "flags": value_flags,
                "alias": alias,
                "host": host,
                "hostKind": host_kind(host),
            })
        entries[name] = {
            "flags": flags_e,
            "hashedLength": hashed_len,
            "values": values,
        }
        entry_order.append(name)
    hash_entries = []
    hash_by_index = {}
    for i in range(count):
        hash_value, index = struct.unpack_from("<II", raw, hash_offset + 8 * i)
        if index >= count or index in hash_by_index:
            raise ValueError("API-set hash index coverage invalid")
        hash_entries.append({"hash": hash_value, "index": index})
        hash_by_index[index] = hash_value
    if len(hash_by_index) != count:
        raise ValueError("API-set hash index coverage incomplete")
    return {
        "version": version,
        "size": size,
        "flags": flags,
        "count": count,
        "entryOffset": entry_offset,
        "hashOffset": hash_offset,
        "hashFactor": hash_factor,
        "hashTableSorted": all(
            hash_entries[i]["hash"] <= hash_entries[i + 1]["hash"]
            for i in range(len(hash_entries) - 1)
        ),
        "hashIndexCoverage": len(hash_by_index),
        "entries": entries,
        "_hashByIndex": hash_by_index,
        "_entryOrder": entry_order,
    }

def hash_name(text, factor):
    value = 0
    for char in text:
        value = ((value * factor) + ord(char)) & 0xffffffff
    return value

def extract_disk_apiset_section(path):
    image = Path(path).read_bytes()
    if image[:2] != b"MZ":
        raise ValueError("apisetschema.dll DOS signature invalid")
    pe_offset = struct.unpack_from("<I", image, 60)[0]
    if image[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise ValueError("apisetschema.dll PE signature invalid")
    machine, section_count, _, _, _, optional_size, _ = struct.unpack_from("<HHIIIHH", image, pe_offset + 4)
    if machine != 0x8664 or not 0 < section_count <= 96:
        raise ValueError("apisetschema.dll architecture/section count invalid")
    table = pe_offset + 24 + optional_size
    found = []
    for i in range(section_count):
        off = table + 40 * i
        name = image[off:off + 8].rstrip(b"\0")
        _, _, raw_size, raw_ptr = struct.unpack_from("<IIII", image, off + 8)
        if name == b".apiset":
            if raw_size <= 0 or raw_ptr + raw_size > len(image):
                raise ValueError(".apiset section raw bounds invalid")
            found.append(image[raw_ptr:raw_ptr + raw_size])
    if len(found) != 1:
        raise ValueError("expected exactly one .apiset section")
    return image, found[0]

def normalize_static_entries(entries):
    normalized = {}
    for name, entry in entries.items():
        normalized[name] = {
            "flags": int(entry["flags"]),
            "hashedLength": int(entry["hashedLength"]),
            "values": [
                {
                    "flags": int(v["flags"]),
                    "alias": str(v["alias"]).lower(),
                    "host": str(v["host"]).lower(),
                    "hostKind": str(v.get("hostKind", host_kind(str(v["host"]).lower()))),
                }
                for v in entry["values"]
            ],
        }
    return normalized

def resolve_static_prefix_candidates(contract, static_entries):
    candidates = []
    for name, entry in static_entries.items():
        chars = int(entry["hashedLength"]) // 2
        if chars > 0 and len(contract) >= chars and contract[:chars] == name[:chars]:
            candidates.append({"entryName": name, "values": entry["values"]})
    return candidates

def canonical_values(values):
    return sorted((
        int(v.get("flags", 0)),
        str(v.get("alias", "")).lower(),
        str(v.get("host", "")).lower(),
        str(v.get("hostKind", host_kind(str(v.get("host", "")).lower()))),
    ) for v in values)

def resolve_contract_candidates(contract, parsed):
    entries = parsed["entries"]
    exact = entries.get(contract)
    candidates = []
    for index, name in enumerate(parsed["_entryOrder"]):
        entry = entries[name]
        chars = entry["hashedLength"] // 2
        if chars <= 0 or len(contract) < chars:
            continue
        prefix = name[:chars]
        query_prefix = contract[:chars]
        if query_prefix != prefix:
            continue
        calculated = hash_name(query_prefix, parsed["hashFactor"])
        stored = parsed["_hashByIndex"][index]
        candidates.append({
            "entryName": name,
            "hashedPrefix": prefix,
            "hashedLengthBytes": entry["hashedLength"],
            "hashCalculated": "0x%08X" % calculated,
            "hashStored": "0x%08X" % stored,
            "hashVerified": calculated == stored,
            "values": entry["values"],
        })
    verified = [c for c in candidates if c["hashVerified"]]
    if exact is not None:
        kind = "EXACT_NAMESPACE_ENTRY"
        selected = exact["values"]
    elif len(verified) == 1:
        kind = "UNIQUE_HASH_VERIFIED_PREFIX"
        selected = verified[0]["values"]
    elif len(verified) > 1:
        kind = "AMBIGUOUS_HASH_VERIFIED_PREFIX"
        selected = []
    elif len(candidates) == 1:
        kind = "UNIQUE_PREFIX_ONLY_CANDIDATE"
        selected = candidates[0]["values"]
    elif len(candidates) > 1:
        kind = "AMBIGUOUS_PREFIX_ONLY_CANDIDATE"
        selected = []
    else:
        kind = "NO_ACTIVE_NAMESPACE_MATCH"
        selected = []
    return {
        "queryContract": contract,
        "resolutionEvidence": kind,
        "exactEntry": exact is not None,
        "hashVerifiedCandidateCount": len(verified),
        "prefixCandidateCount": len(candidates),
        "candidates": candidates,
        "selectedValuesForEvidenceOnly": selected,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prior-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": "V382R23_ACTIVE_PEB_APISET/1",
        "status": "NOT_ACCEPTED",
        "source": {
            "r21ArtifactId": R21_ARTIFACT_ID,
            "r21ArtifactSha256": R21_ARTIFACT_SHA256,
        },
        "method": {
            "kind": "READ_ONLY_CURRENT_PROCESS_PEB_APISETMAP",
            "pebApiSetMapOffsetX64": "0x68",
            "schemaVersionExpected": 6,
            "supportedProductionApi": False,
            "targetModulesLoaded": [],
            "targetExecutions": 0,
            "nativeDateCalls": 0,
            "wholeYearCredit": 0,
            "independentEngineCredit": 0,
            "historicalRevocationVerified": False,
            "trustAdmitted": False,
            "systemImagesQualified": False,
            "admittedEngines": 0,
            "STOP_NEW_NATIVE_SOAK_DISPATCH": True,
        },
    }
    try:
        os_info = win_os_info()
        result["operatingSystem"] = os_info
        if os_info["processBits"] != 64 or os_info["architecture"].upper() not in ("AMD64", "X64"):
            result["status"] = "BLOCKED_NON_X64_PROCESS"
            raise RuntimeError("This observer is pinned to a 64-bit process")
        if os_info["build"] != EXPECTED_BUILD or os_info["ubr"] != EXPECTED_UBR:
            result["status"] = "BLOCKED_OS_IMAGE_MISMATCH"
            raise RuntimeError("Expected Windows build %s UBR %d" % (EXPECTED_BUILD, EXPECTED_UBR))

        peb, ntstatus, returned_len, pbi_size = current_peb_address()
        map_ptr_bytes = read_current_process_memory(peb + PEB_APISET_MAP_OFFSET_X64, 8)
        api_set_map = struct.unpack("<Q", map_ptr_bytes)[0]
        if api_set_map == 0 or api_set_map % 8:
            raise ValueError("PEB ApiSetMap pointer is null or misaligned")
        header = read_current_process_memory(api_set_map, 28)
        version, size, flags, count, entry_offset, hash_offset, hash_factor = struct.unpack("<7I", header)
        if version != 6 or size < 28 or size > 16 * 1024 * 1024:
            raise ValueError("PEB ApiSetMap header is not a bounded V6 namespace")
        active_raw = read_current_process_memory(api_set_map, size)
        parsed = parse_active_namespace(active_raw)
        result["pebRead"] = {
            "NtQueryInformationProcessClass": 0,
            "NtQueryInformationProcessNtStatus": "0x%08X" % (ntstatus & 0xffffffff),
            "processBasicInformationBytes": returned_len,
            "processBasicInformationStructBytes": pbi_size,
            "pebApiSetMapOffset": "0x%X" % PEB_APISET_MAP_OFFSET_X64,
            "apiSetMapPointerNonNull": True,
            "readProcessMemoryHeaderBytes": len(header),
            "readProcessMemoryNamespaceBytes": len(active_raw),
            "apiSetMapPointerValueOmitted": True,
        }
        active_sha = sha256(active_raw)
        result["activeNamespace"] = {
            "version": parsed["version"],
            "size": parsed["size"],
            "flags": parsed["flags"],
            "count": parsed["count"],
            "entryOffset": parsed["entryOffset"],
            "hashOffset": parsed["hashOffset"],
            "hashFactor": parsed["hashFactor"],
            "sha256": active_sha,
            "hashTableSorted": parsed["hashTableSorted"],
            "hashIndexCoverage": parsed["hashIndexCoverage"],
        }

        prior = Path(args.prior_dir)
        static_namespace = json.loads((prior / "namespace.json").read_text(encoding="utf-8"))
        static_contracts = json.loads((prior / "contract-mappings.json").read_text(encoding="utf-8"))
        static_entries = normalize_static_entries(static_namespace["entries"])
        active_entries = normalize_static_entries(parsed["entries"])
        static_names = set(static_entries)
        active_names = set(active_entries)
        shared_names = sorted(static_names & active_names)
        changed_shared = [name for name in shared_names if static_entries[name] != active_entries[name]]
        active_only = sorted(active_names - static_names)
        static_only = sorted(static_names - active_names)
        result["staticComparison"] = {
            "staticVersion": int(static_namespace["version"]),
            "activeVersion": parsed["version"],
            "staticSize": int(static_namespace["size"]),
            "activeSize": parsed["size"],
            "staticCount": int(static_namespace["count"]),
            "activeCount": parsed["count"],
            "sharedEntryCount": len(shared_names),
            "changedSharedEntryCount": len(changed_shared),
            "activeOnlyCount": len(active_only),
            "staticOnlyCount": len(static_only),
            "activeOnlyNames": active_only[:100],
            "staticOnlyNames": static_only[:100],
            "changedSharedNames": changed_shared[:100],
            "allSharedEntriesEqual": len(changed_shared) == 0,
        }

        disk_path = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "apisetschema.dll"
        disk_image, disk_section = extract_disk_apiset_section(disk_path)
        disk_size = struct.unpack_from("<I", disk_section, 4)[0]
        if disk_size < 28 or disk_size > len(disk_section):
            raise ValueError("on-disk .apiset namespace size invalid")
        disk_namespace_raw = disk_section[:disk_size]
        disk_parsed = parse_active_namespace(disk_namespace_raw)
        disk_entries = normalize_static_entries(disk_parsed["entries"])
        disk_active_names = set(disk_entries)
        disk_shared_names = sorted(set(active_entries) & disk_active_names)
        disk_changed_shared = [name for name in disk_shared_names if active_entries[name] != disk_entries[name]]
        disk_sha = sha256(disk_namespace_raw)
        byte_equal = (disk_namespace_raw == active_raw)
        result["diskComparison"] = {
            "path": str(disk_path),
            "fileBytes": len(disk_image),
            "fileSha256": sha256(disk_image),
            "sectionRawBytes": len(disk_section),
            "sectionNamespaceBytes": disk_size,
            "sectionNamespaceCount": disk_parsed["count"],
            "sectionNamespaceSha256": disk_sha,
            "activeNamespaceSha256": active_sha,
            "activeBytesEqualOnDiskSection": byte_equal,
            "activeDiskSharedEntryCount": len(disk_shared_names),
            "activeDiskChangedSharedEntryCount": len(disk_changed_shared),
            "activeDiskOnlyCount": len(set(active_entries) - disk_active_names),
            "diskOnlyCount": len(disk_active_names - set(active_entries)),
            "activeDiskChangedSharedNames": disk_changed_shared[:100],
            "r21StaticNamespaceSha256": sha256(json.dumps(static_namespace, sort_keys=True, separators=(",", ":")).encode("utf-8")),
            "contractMappingsSha256": sha256((prior / "contract-mappings.json").read_bytes()),
        }

        contract_results = []
        for source in static_contracts:
            original = str(source["contract"]).lower()
            contract = re.sub(r"\.dll$", "", original, flags=re.IGNORECASE)
            observed = resolve_contract_candidates(contract, parsed)
            static_prefix_candidates = resolve_static_prefix_candidates(contract, static_entries)
            active_hash_candidates = [c for c in observed["candidates"] if c["hashVerified"]]
            static_candidate_names = [c["entryName"] for c in static_prefix_candidates]
            active_candidate_names = [c["entryName"] for c in active_hash_candidates]
            static_prefix_values_match = None
            if source.get("status") != "EXACT_NAMESPACE_ENTRY":
                static_prefix_values_match = (
                    static_candidate_names == active_candidate_names
                    and len(static_prefix_candidates) == len(active_hash_candidates)
                    and all(
                        canonical_values(static_prefix_candidates[i]["values"]) == canonical_values(active_hash_candidates[i]["values"])
                        for i in range(len(static_prefix_candidates))
                    )
                )
            static_values = source.get("values", [])
            static_default = sorted({str(v.get("host", "")).lower() for v in static_values if not v.get("alias") and v.get("host")})
            active_values = observed["selectedValuesForEvidenceOnly"]
            active_default = sorted({str(v.get("host", "")).lower() for v in active_values if not v.get("alias") and v.get("host")})
            if source.get("status") == "EXACT_NAMESPACE_ENTRY" and observed["exactEntry"]:
                exact_host_match = (static_default == active_default)
            else:
                exact_host_match = None
            contract_results.append({
                "sourceContract": original,
                "queryContract": contract,
                "r21StaticStatus": source.get("status"),
                "r21StaticDefaultHosts": static_default,
                "r21StaticPrefixCandidates": static_prefix_candidates,
                "r21StaticPrefixCandidatesMatchActive": static_prefix_values_match,
                "activeDefaultHostsForEvidenceOnly": active_default,
                "activeDefaultHostsEqualR21ExactEntry": exact_host_match,
                **observed,
            })
        result["contracts"] = contract_results
        result["contractCounts"] = {
            "sourceContracts": len(contract_results),
            "exactActiveEntries": sum(x["resolutionEvidence"] == "EXACT_NAMESPACE_ENTRY" for x in contract_results),
            "uniqueHashVerifiedPrefixes": sum(x["resolutionEvidence"] == "UNIQUE_HASH_VERIFIED_PREFIX" for x in contract_results),
            "uniquePrefixOnlyCandidates": sum(x["resolutionEvidence"] == "UNIQUE_PREFIX_ONLY_CANDIDATE" for x in contract_results),
            "ambiguous": sum("AMBIGUOUS" in x["resolutionEvidence"] for x in contract_results),
            "noMatch": sum(x["resolutionEvidence"] == "NO_ACTIVE_NAMESPACE_MATCH" for x in contract_results),
            "r21ExactDefaultHostMatches": sum(x["activeDefaultHostsEqualR21ExactEntry"] is True for x in contract_results),
            "r21ExactDefaultHostComparisons": sum(x["activeDefaultHostsEqualR21ExactEntry"] is not None for x in contract_results),
            "r21StaticPrefixComparisons": sum(x["r21StaticPrefixCandidatesMatchActive"] is not None for x in contract_results),
            "r21StaticPrefixMatches": sum(x["r21StaticPrefixCandidatesMatchActive"] is True for x in contract_results),
        }
        result["status"] = "ACTIVE_PEB_APISET_CAPTURED_NOT_ADMITTED"
        (out / "active-namespace.json").write_text(
            json.dumps({
                "schema": "API_SET_NAMESPACE_V6/READ_ONLY_PEB",
                "header": result["activeNamespace"],
                "entries": parsed["entries"],
                "hashTableSorted": parsed["hashTableSorted"],
                "hashIndexCoverage": parsed["hashIndexCoverage"],
            }, indent=2, sort_keys=True) + "\n",
            encoding="utf-8"
        )
    except Exception as exc:
        if result.get("status") == "NOT_ACCEPTED":
            result["status"] = "NOT_ACCEPTED"
        result["failure"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(limit=8),
        }
    finally:
        result_path = out / "peb-apiset.json"
        result_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("V382R23_STATUS=" + str(result["status"]))
    if "contractCounts" in result:
        print("V382R23_CONTRACT_COUNTS=" + json.dumps(result["contractCounts"], sort_keys=True))
    if "diskComparison" in result:
        print("V382R23_ACTIVE_BYTES_EQUAL_DISK=" + str(result["diskComparison"]["activeBytesEqualOnDiskSection"]))
    if "staticComparison" in result:
        print("V382R23_ALL_SHARED_ENTRIES_EQUAL=" + str(result["staticComparison"]["allSharedEntriesEqual"]))
        print("V382R23_ACTIVE_ONLY_COUNT=" + str(result["staticComparison"]["activeOnlyCount"]))
        print("V382R23_CHANGED_SHARED_COUNT=" + str(result["staticComparison"]["changedSharedEntryCount"]))
    print("V382R23_OUTPUT=" + str(out / "peb-apiset.json"))
    return 0 if result["status"] == "ACTIVE_PEB_APISET_CAPTURED_NOT_ADMITTED" else 1

if __name__ == "__main__":
    sys.exit(main())
