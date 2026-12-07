#!/usr/bin/env python3
"""Independent algebra, route, corpus, and write review for QA31DQ."""
import gzip
import hashlib
import io
import json
import pathlib
import re
import resource
import sys
import zipfile

resource.setrlimit(resource.RLIMIT_AS, (768 * 1024**2, 768 * 1024**2))
resource.setrlimit(resource.RLIMIT_CPU, (40, 45))

PINS = {
    "DH": "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e",
    "DL": "51945a615f33da7cec0bc1f00bcf84b31ce9ffcb11a644153a7e7d36b98ff239",
    "DM": "6860c879dc85d4bc63b51442e33a49242a6017189f65f00041b4b845c3a68f6d",
    "DN": "b6ae00b95abff04152a1253686378ddf68e62b4d5123dc4724188a4a65c86901",
    "DO": "4057aa1968bf286360dbb18f6ca648f871a1a1b9d50d889883072e89f03905f3",
    "DP": "37b2ffedf40a3be7e567617ab635ed2084b1590ace530d428389952332de5976",
}
SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"


def ck(ok, msg):
    if not ok:
        raise AssertionError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def checked_zip(b, expected):
    ck(sha(b) == expected, "outer SHA mismatch")
    z = zipfile.ZipFile(io.BytesIO(b))
    ck(z.testzip() is None, "ZIP CRC failure")
    seen = set()
    for line in z.read("SHA256SUMS").decode().splitlines():
        h, name = line.split(maxsplit=1)
        name = name.removeprefix("./")
        ck(name not in seen and sha(z.read(name)) == h, "member hash/duplicate failure")
        seen.add(name)
    ck(seen == set(z.namelist()) - {"SHA256SUMS"}, "manifest coverage")
    return z


def lexical(raw):
    fields = re.findall(rb"[0-9]+", raw)
    return len(fields) == 4 and re.fullmatch(rb"[0-9\x09\x0a\x0d\x20]+", raw) is not None


def postfix(code, mem, initial=()):
    """Separate straight-line RPN evaluator; returns stack and writes."""
    st = list(initial)
    writes = []
    for op in code:
        if op == " ":
            continue
        if op in "0123456789abcdef":
            st.append(int(op, 16))
        elif op == "+":
            right, left = st.pop(), st.pop()
            st.append(left + right)
        elif op == "-":
            right, left = st.pop(), st.pop()
            st.append(left - right)
        elif op == "*":
            right, left = st.pop(), st.pop()
            st.append(left * right)
        elif op == "!":
            st.append(0 if st.pop() else 1)
        elif op == "`":
            right, left = st.pop(), st.pop()
            st.append(int(left > right))
        elif op == "g":
            y, x = st.pop(), st.pop()
            st.append(mem.get((x, y), 32))
        elif op == "p":
            y, x, value = st.pop(), st.pop(), st.pop()
            before = mem.get((x, y), 32)
            mem[(x, y)] = value
            writes.append({"target": [x, y], "value": value, "before": before})
        else:
            raise AssertionError("unsupported source op in postfix review: " + op)
    return st, writes


def rpn_target(row, y, x_index, start_index):
    dxdy, _ = postfix(row[start_index:x_index], {})
    ck(len(dxdy) == 2, f"row {y}: malformed x delta")
    return [x_index + dxdy[0], y + dxdy[1]], dxdy


def main(folder, result_path, out_path):
    folder = pathlib.Path(folder)
    dh = checked_zip((folder / "QA31DH_20261205_OFFLINE_UNION.zip").read_bytes(), PINS["DH"])
    dl = checked_zip((folder / "QA31DL_20261207_CROSS_MEMORY_ANCESTRY.zip").read_bytes(), PINS["DL"])
    dm = checked_zip((folder / "QA31DM_20261207_EXACT_ROOT_VALUE_REPLAY.zip").read_bytes(), PINS["DM"])
    dn = checked_zip((folder / "QA31DN_20261207_LIVE_GENERATED_OPCODE_FRONTIER.zip").read_bytes(), PINS["DN"])
    do = checked_zip((folder / "QA31DO_20261207_FIRST_GUARD_ALTERNATE_INGRESS.zip").read_bytes(), PINS["DO"])
    dp = checked_zip((folder / "QA31DP_20261207_RAW_BYTE_AND_VERTICAL_SELECTOR.zip").read_bytes(), PINS["DP"])

    rows_doc = json.loads((folder / "source_rows.json").read_text())
    source_dp = json.loads(dp.read("source.json"))
    ck(rows_doc["source_blob"] == SOURCE_BLOB and source_dp["blob"] == SOURCE_BLOB, "source blob receipt")
    rows = {int(k): v for k, v in rows_doc["rows"].items()}
    for y in (5, 8, 17):
        ck(rows[y] == source_dp["rows"][str(y)], "source projection mismatch")

    dp_review = json.loads(dp.read("review.json"))
    ck(dp.read("exit.txt").decode().strip() == "0" and dp.read("review.exit").decode().strip() == "0", "prior QA31DP exits")
    dp_candidate_hashes = {x["sha256"] for x in dp_review["lexical_candidates"]}
    dn_result = json.loads(dn.read("result.json"))

    # Reassemble the 20-input frozen corpus from both original, signed artifacts.
    nested = {name: zipfile.ZipFile(io.BytesIO(dh.read(name))) for name in dh.namelist() if name.endswith(".zip")}
    corpus = {}
    for archive in nested.values():
        for member in archive.namelist():
            if member.endswith("/input.txt"):
                name = member.split("/")[0]
                ck(name not in corpus, "duplicate case in frozen corpus")
                corpus[name] = archive.read(member)
    ck(len(corpus) == 20 and set(corpus) == set(dn_result["input_roster"]), "frozen corpus roster")

    trace_zip = nested["github-actions-artifact-15929599297.zip"]
    raw = trace_zip.read("invalid_big_sign/input.txt")
    receipt = json.loads(trace_zip.read("invalid_big_sign/candidate_receipt.json"))
    trace_gz = trace_zip.read("invalid_big_sign/trace.jsonl.gz")
    ck(raw.hex() == receipt["raw_hex"] and sha(trace_gz) == receipt["trace_sha256"], "baseline trace receipt")
    ck(receipt["source_git_blob"] == SOURCE_BLOB, "baseline source blob")

    # Independently reconstruct input-time memory and same-target baseline writes.
    mem, cursor, snapshots, baseline_writes = {}, 0, {}, []
    for line in gzip.decompress(trace_gz).splitlines():
        d = json.loads(line)
        op = chr(d["raw"])
        if op == "~" and cursor < len(raw):
            if cursor in (3, 8):
                snapshots[cursor] = {"tick": d["tick"], "memory": dict(mem), "cursor": cursor, "raw_byte": raw[cursor], "pre": d["pre"], "stack": d["stack"]}
            cursor += 1
        if op == "p" and d.get("pg") and d["pre"]["pos"] == [152, 26]:
            baseline_writes.append({"tick": d["tick"], "target": d["pg"]["xy"], "value": d["pg"]["value"], "before": d["pg"]["before"], "cursor": cursor, "stack": d["stack"], "pre": d["pre"], "memory": dict(mem)})
            mem[tuple(d["pg"]["xy"])] = d["pg"]["after"]
        elif op == "p" and d.get("pg"):
            mem[tuple(d["pg"]["xy"])] = d["pg"]["after"]
    ck(set(snapshots) == {3, 8}, "missing input snapshots")
    for off in (3, 8):
        ck(snapshots[off]["pre"]["pos"] == [13, 5] and snapshots[off]["stack"] == [] and snapshots[off]["raw_byte"] == 48, "input ingress state")

    result = json.loads(pathlib.Path(result_path).read_text())
    ck(result["stage"] == "QA31DQ" and result["source_blob"] == SOURCE_BLOB, "result identity")
    ck(len(result["candidates"]) == 8, "candidate count")
    expected_path = [[10, 8], [10, 17], [10, 20], [10, 23], [10, 26], [10, 5]]
    expected_j = [0, 0, 61, 61, 0]
    checked = []
    for offset in (3, 8):
        for b in (9, 10, 13, 32):
            candidate_raw = raw[:offset] + bytes([b]) + raw[offset + 1 :]
            item = next(c for c in result["candidates"] if c["offset"] == offset and c["replacement"] == b)
            ck(item["raw_hex"] == candidate_raw.hex() and item["raw_sha256"] == sha(candidate_raw), "candidate raw binding")
            ck(lexical(candidate_raw) and item["lexical_four_fields"], "four-field lexical grammar")
            duplicates = [name for name, prior in corpus.items() if prior == candidate_raw]
            ck(not duplicates and item["duplicates_in_frozen_20"] == [], "candidate duplicates frozen corpus")
            ck(item["unique_vs_frozen_20"] and not item["same_as_other_candidate"], "candidate uniqueness")
            ck(item["raw_sha256"] in dp_candidate_hashes, "prior independent lexical roster")

            # Independent row-by-row arithmetic from source text.
            m = dict(snapshots[offset]["memory"])
            st, w = postfix(rows[5][14:rows[5].index("j")], m, [b])
            ck(st == [0] and m[(0, 49)] == b, "row5 source arithmetic")
            st, _ = postfix(rows[8][11:rows[8].index("j")], m)
            ck(st == [0], "row8 zero selector")
            st, _ = postfix(rows[17][11:rows[17].index("j")], m)
            ck(st == [61], "row17 whitespace selector")
            st, _ = postfix(rows[20][11:rows[20].index("j")], m)
            ck(st == [61], "row20 selector from mem[3,49]")
            st, _ = postfix(rows[23][11:rows[23].index("j")], m)
            ck(st == [0], "row23 selector from mem[1,49]")

            path = item["path"]
            ck([p["exit_target"] for p in path] == expected_path, "source route targets")
            ck([j["operand"] for j in item["jumps"]] == expected_j, "source jump operands")
            for y, operand, observed_target in zip((5, 8, 17, 20, 23), expected_j, expected_path):
                row = rows[y]
                jpos = row.index("j")
                xs = [i for i, op in enumerate(row) if op == "x"]
                which = 0 if operand == 0 else 1
                xsite = xs[which]
                start = jpos + 1 if which == 0 else xs[0] + 1
                delta, _ = postfix(row[start:xsite], {})
                ck(len(delta) == 2 and [xsite + delta[0], y + delta[1]] == observed_target, f"row {y} selected x route")
            row26 = rows[26]
            xsite26 = row26.index("x")
            route_stack, route_writes = postfix(row26[11:xsite26], dict(snapshots[offset]["memory"]))
            ck(route_stack == [-395, -21] and [xsite26 + route_stack[0], 26 + route_stack[1]] == [10, 5], "row26 return route")
            ck(item["jumps"][2]["site"] == [335, 17] and item["jumps"][3]["site"] == [89, 20] and item["jumps"][4]["site"] == [113, 23], "jump sites")

            # Independently evaluate row26 up to p(152,26).
            m26 = dict(snapshots[offset]["memory"])
            m26[(0, 49)] = b
            st, _ = postfix(rows[26][11:152], m26)
            target = [10 + m26[(1, 49)], 49]
            value = m26[(2, 49)]
            ck(st == [value, target[0], target[1]], "row26 pre-write stack")
            sw = item["special_write"]
            ck(sw["site"] == [152, 26] and sw["stack_before"] == st, "captured write stack")
            ck(sw["target"] == target and sw["value"] == value == 1, "special write arithmetic")

            baseline_read_tick = snapshots[offset]["tick"]
            baseline = next(x for x in baseline_writes if x["tick"] > baseline_read_tick and x["target"] == target)
            ck(item["baseline_special_write"]["tick"] == baseline["tick"], "baseline write selection")
            ck(baseline["value"] == 10 and baseline["before"] == 32, "baseline special write value")
            ck(sw["value"] != baseline["value"] and sw["before"] == baseline["before"], "special write not preserved")
            ck(sw["cursor"] == offset + 1 and baseline["cursor"] == offset + 2, "one-byte cursor divergence")
            ck(sw["stack_before"] != baseline["stack"], "full state stack difference")
            ck(item["full_state_equal"] is False and item["special_write_preserved"] is False and item["native_eligible"] is False, "candidate gate classification")
            diff = {(d["xy"][0], d["xy"][1]): (d["candidate"], d["baseline"]) for d in item["memory_differences_at_special_write"]}
            ck(diff.get((2, 49)) == (1, 10), "full-state memory difference at [2,49]")
            checked.append({"offset": offset, "byte": b, "sha256": sha(candidate_raw), "target": target, "value": value, "baseline_value": baseline["value"], "cursor": sw["cursor"], "baseline_cursor": baseline["cursor"], "full_state_equal": False, "special_write_preserved": False})

    summary = {
        "stage": "QA31DQ",
        "independent_scope": "separate postfix evaluator, trace reconstruction, raw corpus comparison, and direct state/write assertions; not a second full-program execution",
        "source_blob": SOURCE_BLOB,
        "frozen_raw_inputs": len(corpus),
        "candidate_count": len(checked),
        "unique_nonduplicate": len(checked),
        "lexical_four_field": len(checked),
        "source_paths_verified": 8,
        "same_special_write_value": 0,
        "full_state_equal": 0,
        "native_eligible": 0,
        "native_reference_ci_runs": 0,
        "candidates": checked,
        "stage1_accepted": False,
    }
    pathlib.Path(out_path).write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "candidates"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: independent_review.py <folder> <alternate_result.json> <review.json>")
    main(sys.argv[1], sys.argv[2], sys.argv[3])