"""Static PE census of the seven R24 changed API-set host files.

Uses the exact pinned R20 parser. No image mapping, loading or execution.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import subprocess
import traceback
from pathlib import Path

R20_PARSER_GIT_BLOB_SHA1 = "42fd3215ff40f55aa7efce028cecf8625855bd56"
R21_ARTIFACT_ID = 16094536537
R21_ARTIFACT_SHA256 = "3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820"
R24_RUN_ID = 47913993530
R23_RUN_ID = 47912416639
R23_ARTIFACT_ID = 16101817249
R23_ARTIFACT_SHA256 = "be5c19b8e75cb3d2957707ed7f9cc7357143fd22c4d415bf5a4800180435d1e2"
R24_ARTIFACT_ID = 16102895764
R24_ARTIFACT_SHA256 = "2d0712c1b5d696e003257676286e7d12e98e6970c5156f3a18988f37a68afb5d"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def load_pinned_parser(path):
    repo_path = str(path).replace("\\", "/")
    canonical = subprocess.run(
        ["git", "cat-file", "blob", "HEAD:" + repo_path],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ).stdout
    digest = hashlib.sha1(b"blob " + str(len(canonical)).encode("ascii") + bytes([0]) + canonical).hexdigest()
    if digest != R20_PARSER_GIT_BLOB_SHA1:
        raise ValueError("pinned R20 parser Git blob SHA-1 mismatch: " + digest)
    working = Path(path).read_bytes()
    if working.replace(bytes([13, 10]), bytes([10])) != canonical.replace(bytes([13, 10]), bytes([10])):
        raise ValueError("checked-out parser differs from canonical Git blob beyond line endings")
    spec = importlib.util.spec_from_file_location("pinned_r20_static_pe", str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned R20 parser module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, "parse_pe", None)):
        raise RuntimeError("pinned parser parse_pe missing")
    return module, digest

def classify_dependency(name, prior_names):
    n = name.lower()
    if n in prior_names:
        return "PRESENT_IN_R21_41_IMAGE_INVENTORY"
    if n.startswith("api-ms-win-") or n.startswith("ext-ms-win-"):
        return "API_SET_CONTRACT_NOT_RESOLVED"
    return "NOT_IN_R21_IMAGE_INVENTORY"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host-observation", required=True)
    ap.add_argument("--prior-dir", required=True)
    ap.add_argument("--parser", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": "V382R25_CHANGED_HOST_STATIC_PE_CENSUS/1",
        "status": "NOT_ACCEPTED",
        "sources": {
            "r21ArtifactId": R21_ARTIFACT_ID,
            "r21ArtifactSha256": R21_ARTIFACT_SHA256,
            "r24RunId": R24_RUN_ID,
            "r24ArtifactId": R24_ARTIFACT_ID,
            "r24ArtifactSha256": R24_ARTIFACT_SHA256,
        },
        "method": {
            "parser": "qa/soak/pilot_v382r20/static_pe.py",
            "parserGitBlobSha1Expected": R20_PARSER_GIT_BLOB_SHA1,
            "parserGitBlobSha1Actual": None,
            "staticOnly": True,
            "imageMapping": False,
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
        obs = json.loads(Path(args.host_observation).read_text(encoding="utf-8"))
        if obs.get("status") != "CHANGED_HOST_FILES_OBSERVED_NOT_ADMITTED":
            raise ValueError("R24 host observation status not accepted for analysis")
        if obs.get("sources", {}).get("r23ArtifactId") != R23_ARTIFACT_ID or obs.get("sources", {}).get("r23Run") != R23_RUN_ID:
            raise ValueError("R23 source artifact identity mismatch")
        if obs.get("sources", {}).get("r23ArtifactSha256") != R23_ARTIFACT_SHA256:
            raise ValueError("R23 source artifact metadata mismatch")
        if obs.get("sources", {}).get("r21ArtifactSha256") != R21_ARTIFACT_SHA256:
            raise ValueError("R21 source artifact metadata mismatch")
        if obs.get("totals", {}).get("authenticodeValid") != 7:
            raise ValueError("R24 must contain seven current Valid signature observations")
        if obs.get("totals", {}).get("stableHashes") != 7:
            raise ValueError("R24 must contain seven stable file hashes")

        prior = Path(args.prior_dir)
        system_images = json.loads((prior / "system-images.json").read_text(encoding="utf-8"))
        prior_names = {str(x["name"]).lower() for x in system_images}
        if len(system_images) != 41:
            raise ValueError("R21 system-image inventory count changed")

        parser, parser_sha = load_pinned_parser(args.parser)
        result["method"]["parserGitBlobSha1Actual"] = parser_sha
        records = []
        edges = []
        errors = []
        seen_paths = set()
        for host in obs.get("observations", []):
            for file_obs in host.get("files", []):
                if file_obs.get("exists") is not True:
                    continue
                path = Path(file_obs["path"])
                full = path.resolve(strict=True)
                parent = str(full.parent).lower()
                allowed = {
                    str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32").lower(),
                    str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "drivers").lower(),
                }
                if parent not in allowed:
                    raise ValueError("host file escaped exact System32/Drivers scope: " + str(full))
                if str(full).lower() in seen_paths:
                    continue
                seen_paths.add(str(full).lower())
                raw = full.read_bytes()
                if len(raw) != int(file_obs["bytes"]):
                    raise ValueError("host file size changed since R24: " + str(full))
                digest = sha256(raw)
                if digest != str(file_obs["sha256Before"]).lower() or digest != str(file_obs["sha256After"]).lower():
                    raise ValueError("host file SHA-256 changed since R24: " + str(full))
                try:
                    info = parser.parse_pe(raw)
                    if info is None:
                        raise ValueError("pinned parser did not identify a PE image")
                    if info.get("machine") != "0x8664" or info.get("pe32Plus") is not True:
                        raise ValueError("host image is not x64 PE32+: " + str(full))
                    expected_dll = full.suffix.lower() in (".dll", ".drv")
                    if bool(info.get("dll")) != expected_dll:
                        raise ValueError("IMAGE_FILE_DLL characteristic disagrees with host extension: " + str(full))
                    normal = list(info.get("normal", []))
                    delay = list(info.get("delay", []))
                    forwarders = list(info.get("forwarders", []))
                    records.append({
                        "path": str(full),
                        "name": full.name.lower(),
                        "bytes": len(raw),
                        "sha256": digest,
                        "machine": info["machine"],
                        "pe32Plus": info["pe32Plus"],
                        "dll": info["dll"],
                        "normalImports": normal,
                        "delayImports": delay,
                        "exportForwarders": forwarders,
                        "normalImportCount": len(normal),
                        "delayImportCount": len(delay),
                        "forwarderCount": len(forwarders),
                        "r24AuthenticodeStatus": file_obs.get("authenticodeStatus"),
                        "r24Signer": file_obs.get("signer"),
                        "r24TimestampSigner": file_obs.get("timestampSigner"),
                    })
                    for name in normal:
                        edges.append({"source": full.name.lower(), "relation": "normal-import", "module": name.lower(), "classification": classify_dependency(name, prior_names)})
                    for name in delay:
                        edges.append({"source": full.name.lower(), "relation": "delay-import", "module": name.lower(), "classification": classify_dependency(name, prior_names)})
                    for forwarder in forwarders:
                        name = str(forwarder["module"]).lower()
                        edges.append({"source": full.name.lower(), "relation": "export-forwarder", "module": name, "target": forwarder.get("target"), "classification": classify_dependency(name, prior_names)})
                except Exception as exc:
                    errors.append({"path": str(full), "type": type(exc).__name__, "message": str(exc)})

        if len(records) != 7:
            raise ValueError("expected seven unique host PE files, parsed " + str(len(records)))
        unique_edges = {(e["source"], e["relation"], e["module"], e.get("target")): e for e in edges}
        unique = list(unique_edges.values())
        by_class = {}
        for e in unique:
            by_class[e["classification"]] = by_class.get(e["classification"], 0) + 1
        result["hostImages"] = records
        result["oneHopDependencies"] = unique
        result["counts"] = {
            "hostImagesParsed": len(records),
            "parseErrors": len(errors),
            "normalImportEdges": sum(e["relation"] == "normal-import" for e in unique),
            "delayImportEdges": sum(e["relation"] == "delay-import" for e in unique),
            "exportForwarderEdges": sum(e["relation"] == "export-forwarder" for e in unique),
            "uniqueOneHopEdges": len(unique),
            "dependencyClassCounts": by_class,
        }
        result["errors"] = errors
        if errors:
            raise ValueError("one or more host images failed static PE parsing")
        (out / "one-hop-dependencies.json").write_text(json.dumps({
            "schema": "V382R25_ONE_HOP_STATIC_PE_DEPENDENCIES/1",
            "priorInventoryCount": len(prior_names),
            "edges": unique,
            "dependencyClassCounts": by_class,
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        result["status"] = "STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED"
    except Exception as exc:
        result["failure"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(limit=8),
        }
    finally:
        (out / "changed-host-pe-census.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n",
            encoding="utf-8"
        )
    print("V382R25_STATUS=" + str(result["status"]))
    if "counts" in result:
        print("V382R25_COUNTS=" + json.dumps(result["counts"], sort_keys=True))
    print("V382R25_OUTPUT=" + str(out / "changed-host-pe-census.json"))
    return 0 if result["status"] == "STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED" else 1

if __name__ == "__main__":
    sys.exit(main())
