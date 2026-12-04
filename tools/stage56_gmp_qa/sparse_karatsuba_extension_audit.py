#!/usr/bin/env python3
"""Independent second-pass Python-int audit for the exact-runtime sparse Karatsuba extension."""
import hashlib
import json
import pathlib
import sys

SOURCE_GIT_BLOB_SHA1 = "3ec9a816ed2c704998018abab36efa5a8e98d20c"
CANDIDATE_SHA256 = "db465b10a1c3e1177a049caed9532a7128f107a2c76bbd52c6be590b0fc883b0"
EXPECTED_VECTOR_ROWS = 880
EXPECTED_ORIGINAL_BAD_ROWS = 450


def need(condition, message):
    if not condition:
        raise SystemExit("INDEPENDENT_AUDIT_FAIL: " + message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"INDEPENDENT_AUDIT_FAIL: invalid JSON {path.name}: {exc}")


def read_jsonl(path):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]
    except Exception as exc:
        raise SystemExit(f"INDEPENDENT_AUDIT_FAIL: invalid JSONL {path.name}: {exc}")


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: sparse_karatsuba_extension_audit.py WORK_DIR PINNED_SOURCE OUTPUT_JSON")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(30000)

    work = pathlib.Path(sys.argv[1]).resolve()
    source = pathlib.Path(sys.argv[2]).resolve()
    report_path = pathlib.Path(sys.argv[3]).resolve()

    source_bytes = source.read_bytes()
    original_bytes = (work / "original.php").read_bytes()
    need(source_bytes == original_bytes, "runner original.php differs from separately pinned production source")
    source_git_blob = hashlib.sha1(
        b"blob " + str(len(source_bytes)).encode("ascii") + b"\0" + source_bytes
    ).hexdigest()
    need(source_git_blob == SOURCE_GIT_BLOB_SHA1, "pinned production BigInt.php Git blob mismatch")

    candidate_path = work / "candidate.php"
    candidate_sha256 = sha256(candidate_path)
    need(candidate_sha256 == CANDIDATE_SHA256, "temporary one-line candidate SHA256 mismatch")

    vectors = read_json(work / "vectors.json")
    need(isinstance(vectors, list) and len(vectors) == EXPECTED_VECTOR_ROWS,
         f"expected {EXPECTED_VECTOR_ROWS} input rows, got {len(vectors) if isinstance(vectors, list) else type(vectors).__name__}")

    expected = []
    for index, vector in enumerate(vectors):
        need(isinstance(vector, list) and len(vector) == 3, f"malformed input vector at row {index}")
        a_text, b_text, c_text = vector
        need(all(isinstance(x, str) for x in vector), f"non-string input at row {index}")
        a, b, c = int(a_text), int(b_text), int(c_text)
        need(str(a) == a_text and str(b) == b_text and str(c) == c_text,
             f"non-canonical integer encoding at row {index}")
        product = a * b
        expected.append([str(product), str(c + product), str(c - product)])

    runner_oracle = read_json(work / "oracle.json")
    need(runner_oracle == expected, "runner oracle.json differs from independent Python-int recomputation")

    original = read_jsonl(work / "original.jsonl")
    candidate = read_jsonl(work / "candidate.jsonl")
    for name, rows in (("original", original), ("candidate", candidate)):
        need(len(rows) == EXPECTED_VECTOR_ROWS,
             f"{name} output row count mismatch: {len(rows)}")
        for index, row in enumerate(rows):
            need(isinstance(row, list) and len(row) == 3 and all(isinstance(x, str) for x in row),
                 f"malformed {name} output at row {index}")

    original_bad = [i for i, (actual, wanted) in enumerate(zip(original, expected)) if actual != wanted]
    candidate_bad = [i for i, (actual, wanted) in enumerate(zip(candidate, expected)) if actual != wanted]
    original_stderr = work / "original.stderr"
    candidate_stderr = work / "candidate.stderr"
    original_stderr_bytes = original_stderr.stat().st_size
    candidate_stderr_bytes = candidate_stderr.stat().st_size

    summary = read_json(work / "summary.json")
    need(summary.get("php") == "8.3.37", f"runner PHP version is {summary.get('php')!r}, not 8.3.37")
    for name, bad_count, stderr_bytes in (
        ("original", len(original_bad), original_stderr_bytes),
        ("candidate", len(candidate_bad), candidate_stderr_bytes),
    ):
        record = summary.get(name, {})
        need(record.get("exit") == 0, f"{name} PHP process did not exit 0")
        need(record.get("rows") == EXPECTED_VECTOR_ROWS, f"{name} summary row count mismatch")
        need(record.get("bad_count") == bad_count, f"{name} summary disagrees with independent mismatch count")
        need(record.get("stderr_bytes") == stderr_bytes, f"{name} summary disagrees with stderr byte count")

    need(len(original_bad) == EXPECTED_ORIGINAL_BAD_ROWS,
         f"expected original observed RED of {EXPECTED_ORIGINAL_BAD_ROWS} rows, got {len(original_bad)}")
    need(original_stderr_bytes > 0, "original expected-RED run produced no stderr warnings")
    need(len(candidate_bad) == 0, f"candidate is not exact; {len(candidate_bad)} mismatching rows")
    need(candidate_stderr_bytes == 0, f"candidate stderr is not empty ({candidate_stderr_bytes} bytes)")

    report = {
        "status": "PASS",
        "runtime": "PHP 8.3.37",
        "oracle": "independent second-pass Python arbitrary-precision int recomputation",
        "source_git_blob_sha1": source_git_blob,
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "candidate_sha256": candidate_sha256,
        "vector_rows": EXPECTED_VECTOR_ROWS,
        "scalar_outputs": EXPECTED_VECTOR_ROWS * 3,
        "original": {
            "exit": summary["original"]["exit"],
            "rows": len(original),
            "bad_rows": len(original_bad),
            "first_bad_indices": original_bad[:24],
            "stderr_bytes": original_stderr_bytes,
            "stdout_sha256": sha256(work / "original.jsonl"),
            "stderr_sha256": sha256(original_stderr),
        },
        "candidate": {
            "exit": summary["candidate"]["exit"],
            "rows": len(candidate),
            "bad_rows": len(candidate_bad),
            "stderr_bytes": candidate_stderr_bytes,
            "stdout_sha256": sha256(work / "candidate.jsonl"),
            "stderr_sha256": sha256(candidate_stderr),
        },
        "vectors_sha256": sha256(work / "vectors.json"),
        "oracle_sha256": sha256(work / "oracle.json"),
        "provider_run": False,
        "production_modified": False,
        "stage56_accepted": False,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
