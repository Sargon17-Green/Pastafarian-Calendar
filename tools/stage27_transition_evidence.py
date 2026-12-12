"""Stage27 keçidinin əvvəlki sübutlarını yoxla; Native-i təkrarlama."""
import hashlib
import json
import pathlib
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(sys.argv[1])
REPO = sys.argv[2]
ROOT.mkdir(parents=True, exist_ok=True)
BASE = "f8d48491d92d8f0fe932eba6b336ce650cd3cf80"
TEST = "ecb8071ac4603a5a0fe1c216f8a61909f0faaca2"
CANDIDATE = "54a7a467201e9acfab4a94b32c7f911c8ff0a10d"
RECORDS = [
    (48896243951, 150375384200, CANDIDATE, 16581105360, 377751,
     "19ee8ac07ae7cdb6fa76f8ea07ce6c567e3780ca959105432c52d8b81693f049",
     "rust-az-stage26-discovery13"),
    (48896894680, 150377640986, BASE, 16581265937, 387,
     "9d2826aa94cf2fcfec4403ee1f67659173dd528ac754c9cf7d368ceeecc93452",
     "rust-az-stage26-acceptance-verification"),
    (48971854399, 150624236876, TEST, 16615667578, 1579360,
     "05915d338b37ab55b5ee3fd333338d96384ff33e4031d26822e9eb7566962fe5",
     "rust-az-stage27-canonical-ring"),
]

def get(path):
    return subprocess.check_output(["gh", "api", f"/repos/{REPO}/{path}"], timeout=60)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check_run(run_id, sha, job_id=None):
    run = json.loads(get(f"actions/runs/{run_id}"))
    assert (run["id"], run["head_sha"], run["head_branch"], run["run_attempt"],
            run["status"], run["conclusion"]) == (
        run_id, sha, "Rust+Azərbaycan-dili", 1, "completed", "success")
    jobs = json.loads(get(f"actions/runs/{run_id}/attempts/1/jobs"))
    assert jobs["total_count"] == len(jobs["jobs"]) > 0
    assert all(j["status"] == "completed" and j["conclusion"] == "success" for j in jobs["jobs"])
    if job_id is not None:
        assert sum(j["id"] == job_id for j in jobs["jobs"]) == 1
    return {"run": run_id, "sha": sha, "jobs": [j["id"] for j in jobs["jobs"]]}

def check_zip(record):
    run_id, job_id, sha, aid, size, expected, name = record
    info = check_run(run_id, sha, job_id)
    meta = json.loads(get(f"actions/artifacts/{aid}"))
    assert (meta["id"], meta["name"], meta["size_in_bytes"], meta["expired"]) == (
        aid, name, size, False)
    if meta.get("digest") is not None:
        assert meta["digest"] == "sha256:" + expected
    assert meta["workflow_run"]["id"] == run_id
    assert meta["workflow_run"]["head_sha"] == sha
    data = get(f"actions/artifacts/{aid}/zip")
    assert len(data) == size and digest(data) == expected
    path = ROOT / f"{aid}.zip"
    path.write_bytes(data)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        entries = z.namelist()
        assert len(entries) == len(set(entries))
        assert all(not n.startswith("/") and ".." not in pathlib.PurePosixPath(n).parts for n in entries)
        files = {n for n in entries if not n.endswith("/")}
        payload = {n: z.read(n) for n in files}
    info.update({"artifact": aid, "bytes": size, "sha256": expected, "crc": len(entries)})
    return info, payload

def manifest(payload, count):
    lines = payload["manifest.sha256"].decode().splitlines()
    listed = {}
    for line in lines:
        h, name = line.split("  ", 1)
        name = name.removeprefix("./")
        assert name not in listed and name != "manifest.sha256"
        assert digest(payload[name]) == h
        listed[name] = h
    assert len(lines) == count and set(listed) == set(payload) - {"manifest.sha256"}

def has(payload, name, *markers):
    lines = payload[name].decode().splitlines()
    assert all(m in lines for m in markers), name

results = []
for record in RECORDS:
    info, p = check_zip(record)
    aid = record[3]
    if aid == 16581105360:
        assert info["crc"] == 26
        manifest(p, 25)
        has(p, "identity.txt", "HEAD=" + CANDIDATE, "PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI")
        has(p, "result.txt", "STAGE26_NATIVE=PASS", "STAGE26_ORACLE=PASS",
            "STAGE26_STRICT_RED=CONFIRMED_EXIT101", "STAGE26_CLOSURE=NOT_CLAIMED")
        has(p, "exit.txt", "0")
        has(p, "strict-red-exit.txt", "101")
        red = p["strict-red.txt"].decode()
        assert "DISCOVERY13_BIASED_MODULO_SELECTION" in red and "assertion" in red
        assert "FAILED" in red.splitlines()
        info["manifest"] = 25
    elif aid == 16581265937:
        assert set(p) == {"accepted-verification.txt"}
        has(p, "accepted-verification.txt", "STAGE26_ACCEPTED_HEAD=" + BASE,
            "STAGE26_CANDIDATE_HEAD=" + CANDIDATE, "STAGE26_ACCEPTANCE_GATE=PASS")
    else:
        assert info["crc"] == 12
        manifest(p, 11)
        has(p, "identity.txt", TEST, "48971854399", "1")
        has(p, "native-exit.txt", "0")
        assert p["native-stderr.txt"] == b""
        has(p, "status.txt", "CANONICAL_RING_QA_PASS_NOT_STAGE27_ACCEPTANCE")
        report = json.loads(p["report.json"])
        expected = {"status": "CANONICAL_RING_QA_PASS_NOT_STAGE27_ACCEPTANCE",
            "small_exact": 178880, "real_exact": 5974, "invalid_exact": 9,
            "literal_loop_exact": 179142, "distribution_cases": 4160,
            "offset_over_u64": 1197, "max_offset": "85070591730234615865843651857942052863",
            "n922_remainder": 221, "exact_uniformity_claimed": False,
            "production_changed": False, "wide_changed": False, "stage27_accepted": False,
            "input_sha256": "5c6e4fc70f69eeedf8880b5eb6f83d5341a0dc13114d804428837d4fc1316a9c",
            "output_sha256": "3abd9679516dec6de1f9e66652369891f8ed4e0578636e59f991a6139de6648e"}
        assert all(report[k] == v for k, v in expected.items())
        assert digest(p["input.tsv"]) == expected["input_sha256"]
        assert digest(p["output.tsv"]) == expected["output_sha256"]
        assert len(p["input.tsv"].splitlines()) == len(p["output.tsv"].splitlines()) == 184863
        toolchain = p["toolchain.txt"].decode().splitlines()
        assert any(x.startswith("rustc 1.100.1 ") for x in toolchain)
        assert any(x.startswith("cargo 1.100.1 ") for x in toolchain)
        assert "3 passed; 0 failed" in p["unit.txt"].decode()
        info["manifest"] = 11
    results.append(info)
results.append(check_run(48971854329, TEST))
(ROOT / "verified.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print("STAGE27_HISTORICAL_EVIDENCE_GATE=PASS")
