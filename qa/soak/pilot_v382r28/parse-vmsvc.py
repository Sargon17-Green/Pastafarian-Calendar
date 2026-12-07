"""Static PE census of the exact vmsvc.dll host found by R27."""
import argparse
import ctypes
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

R20_PARSER_GIT_BLOB_SHA1 = "42fd3215ff40f55aa7efce028cecf8625855bd56"
R21_ARTIFACT_ID = 16094536537
R21_ARTIFACT_SHA256 = "3f5ffcc7dc803a302ee38c7ba24c517466968c33350e5c2e3412cd59367e9820"
R25_ARTIFACT_ID = 16102462475
R25_ARTIFACT_SHA256 = "6b5db0c54256987d92bb1c4416879ddab77c74568c84b06682381a1c2752824b"
R27_RUN_ID = 47917317896
R27_ARTIFACT_ID = 16103627706
R27_ARTIFACT_SHA256 = "dd6629ef386432a8a5fd83e47b4712e4e7f50eff2717ab6ae0f917a87038cb7f"
EXPECTED_FILE_SHA256 = "d41a939ed0331fbcabcdfe0d87020a5e71ee1eefc50cb5f23baf60f3b60d5416"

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
    tempdir = tempfile.TemporaryDirectory(prefix="r20-static-pe-")
    canonical_path = Path(tempdir.name) / "static_pe.py"
    canonical_path.write_bytes(canonical)
    spec = importlib.util.spec_from_file_location("pinned_r20_static_pe", str(canonical_path))
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned R20 parser module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module._canonical_source_tempdir = tempdir
    if not callable(getattr(module, "parse_pe", None)):
        raise RuntimeError("pinned parser parse_pe missing")
    return module, digest

def classify(name, prior_names, r25_names):
    n = name.lower()
    if n in prior_names:
        return "PRESENT_IN_R21_41_IMAGE_INVENTORY"
    if n in r25_names:
        return "PRESENT_IN_R25_CHANGED_HOST_ONE_HOP_GRAPH"
    if n.startswith("api-ms-win-") or n.startswith("ext-ms-win-"):
        return "API_SET_CONTRACT_NOT_RESOLVED"
    return "NOT_IN_PRIOR_GRAPH_INVENTORIES"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r27-observation", required=True)
    ap.add_argument("--prior-dir", required=True)
    ap.add_argument("--r25-dir", required=True)
    ap.add_argument("--parser", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": "V382R28_VMSVC_STATIC_PE_CENSUS/1",
        "status": "NOT_ACCEPTED",
        "sources": {
            "r21ArtifactId": R21_ARTIFACT_ID,
            "r21ArtifactSha256": R21_ARTIFACT_SHA256,
            "r25ArtifactId": R25_ARTIFACT_ID,
            "r25ArtifactSha256": R25_ARTIFACT_SHA256,
            "r27RunId": R27_RUN_ID,
            "r27ArtifactId": R27_ARTIFACT_ID,
            "r27ArtifactSha256": R27_ARTIFACT_SHA256,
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
        obs = json.loads(Path(args.r27_observation).read_text(encoding="utf-8"))
        if obs.get("schema") != "V382R27_VMSVC_IMPORT_PATH_PROBE/1":
            raise ValueError("R27 schema mismatch")
        if obs.get("source", {}).get("r26ArtifactId") != 16103830676:
            raise ValueError("R27 source artifact identity mismatch")
        if obs.get("status") != "VMSVC_IMPORT_PATH_PROBE_CAPTURED_NOT_ADMITTED":
            raise ValueError("R27 probe status not accepted for static analysis")
        found = [
            x for x in obs.get("candidateFiles", [])
            if x.get("exists") is True and x.get("path", "").lower().endswith(r"\system32\drivers\vmsvc.dll")
        ]
        if len(found) != 1:
            raise ValueError("expected exactly one vmsvc.dll at System32\\drivers")
        file_obs = found[0]
        os_info = obs.get("operatingSystem", {})
        if os_info.get("build") != "26100" or int(os_info.get("ubr", -1)) != 33828:
            raise ValueError("R27 OS build/UBR mismatch")
        path = Path(file_obs["path"]).resolve(strict=True)
        expected_parent = str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "drivers").lower()
        if str(path.parent).lower() != expected_parent or path.name.lower() != "vmsvc.dll":
            raise ValueError("vmsvc.dll path escaped exact System32\\drivers scope")
        raw = path.read_bytes()
        digest = sha256(raw)
        if len(raw) != int(file_obs["bytes"]):
            raise ValueError("vmsvc.dll size changed since R27")
        if digest != EXPECTED_FILE_SHA256 or digest != str(file_obs["sha256Before"]).lower() or digest != str(file_obs["sha256After"]).lower():
            raise ValueError("vmsvc.dll SHA-256 changed since R27")
        if file_obs.get("authenticodeStatus") != "Valid" or file_obs.get("hashStableDuringObservation") is not True:
            raise ValueError("R27 vmsvc.dll signature/hash gate not met")

        prior = Path(args.prior_dir)
        r25 = Path(args.r25_dir)
        system_images = json.loads((prior / "system-images.json").read_text(encoding="utf-8"))
        graph = json.loads((r25 / "one-hop-dependencies.json").read_text(encoding="utf-8"))
        if graph.get("schema") != "V382R25_ONE_HOP_STATIC_PE_DEPENDENCIES/1":
            raise ValueError("R25 graph schema mismatch")
        prior_names = {str(x["name"]).lower() for x in system_images}
        r25_names = {str(x["module"]).lower() for x in graph.get("edges", [])}

        parser, parser_sha = load_pinned_parser(args.parser)
        result["method"]["parserGitBlobSha1Actual"] = parser_sha
        info = parser.parse_pe(raw)
        if info is None:
            raise ValueError("pinned parser did not identify vmsvc.dll as PE")
        if info.get("machine") != "0x8664" or info.get("pe32Plus") is not True or info.get("dll") is not True:
            raise ValueError("vmsvc.dll is not an x64 PE32+ DLL")
        normal = list(info.get("normal", []))
        delay = list(info.get("delay", []))
        forwarders = list(info.get("forwarders", []))
        edges = []
        for name in normal:
            edges.append({"source": "vmsvc.dll", "relation": "normal-import", "module": name.lower(), "classification": classify(name, prior_names, r25_names)})
        for name in delay:
            edges.append({"source": "vmsvc.dll", "relation": "delay-import", "module": name.lower(), "classification": classify(name, prior_names, r25_names)})
        for forwarder in forwarders:
            name = str(forwarder["module"]).lower()
            edges.append({"source": "vmsvc.dll", "relation": "export-forwarder", "module": name, "target": forwarder.get("target"), "classification": classify(name, prior_names, r25_names)})
        result["image"] = {
            "path": str(path),
            "name": "vmsvc.dll",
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
            "r27AuthenticodeStatus": file_obs.get("authenticodeStatus"),
            "r27Signer": file_obs.get("signer"),
            "r27TimestampSigner": file_obs.get("timestampSigner"),
        }
        result["oneHopDependencies"] = edges
        counts = {}
        for edge in edges:
            counts[edge["classification"]] = counts.get(edge["classification"], 0) + 1
        result["counts"] = {
            "normalImportEdges": len(normal),
            "delayImportEdges": len(delay),
            "exportForwarderEdges": len(forwarders),
            "totalOneHopEdges": len(edges),
            "dependencyClassCounts": counts,
        }
        (out / "vmsvc-one-hop.json").write_text(json.dumps({
            "schema": "V382R28_VMSVC_ONE_HOP_DEPENDENCIES/1",
            "edges": edges,
            "dependencyClassCounts": counts,
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        result["status"] = "VMSVC_STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED"
    except Exception as exc:
        result["failure"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(limit=8),
        }
    finally:
        (out / "vmsvc-pe-census.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("V382R28_STATUS=" + str(result["status"]))
    if "counts" in result:
        print("V382R28_COUNTS=" + json.dumps(result["counts"], sort_keys=True))
    print("V382R28_OUTPUT=" + str(out / "vmsvc-pe-census.json"))
    return 0 if result["status"] == "VMSVC_STATIC_PE_CENSUS_CAPTURED_NOT_ADMITTED" else 1

if __name__ == "__main__":
    sys.exit(main())
