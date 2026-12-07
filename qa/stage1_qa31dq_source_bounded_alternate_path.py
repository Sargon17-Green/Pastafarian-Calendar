#!/usr/bin/env python3
"""QA31DQ: bounded source-row alternate-path replay; no Native/reference execution."""
import collections
import gzip
import hashlib
import io
import json
import pathlib
import resource
import sys
import zipfile

resource.setrlimit(resource.RLIMIT_AS, (768 * 1024**2, 768 * 1024**2))
resource.setrlimit(resource.RLIMIT_CPU, (60, 65))

PINS = {
    "DH": "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e",
    "DL": "51945a615f33da7cec0bc1f00bcf84b31ce9ffcb11a644153a7e7d36b98ff239",
    "DM": "6860c879dc85d4bc63b51442e33a49242a6017189f65f00041b4b845c3a68f6d",
    "DN": "b6ae00b95abff04152a1253686378ddf68e62b4d5123dc4724188a4a65c86901",
    "DO": "4057aa1968bf286360dbb18f6ca648f871a1a1b9d50d889883072e89f03905f3",
    "DP": "37b2ffedf40a3be7e567617ab635ed2084b1590ace530d428389952332de5976",
}
SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
CASE = "invalid_big_sign"
CANDIDATE_BYTES = (9, 10, 13, 32)
TARGET_ROWS = (8, 17, 20, 23, 26)

# Exact row excerpts from the pinned GitHub source blob. Rows 5/8/17 are
# cross-checked against QA31DP/source.json; 20/23/26 were fetched from that blob.
ROWS = {
    5: "          >#v~00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++p00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*0+a*1+--!00a*0+a*0+a*0+a*6+a*1++       *j00a*0+a*0+a*2+a*1+a*5+-       00a*0+a*0+a*0+a*0+a*3++       x00a*0+a*0+a*2+a*7+a*6+-       00a*0+a*0+a*0+a*2+a*4++       x",
    8: "          >00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*4+a*7++`00a*0+a*0+a*0+a*5+a*8++00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g`*00a*0+a*0+a*0+a*6+a*1++       *j00a*0+a*0+a*2+a*3+a*6+-       00a*0+a*0+a*0+a*0+a*9++       x00a*0+a*0+a*2+a*9+a*7+-       00a*0+a*0+a*0+a*0+a*3++       x",
    17: "          >00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*0+a*9++-!00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*1+a*0++-!+00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*1+a*3++-!+00a*0+a*0+a*0+a*0+a*0++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*3+a*2++-!+!!00a*0+a*0+a*0+a*6+a*1++       *j00a*0+a*0+a*3+a*8+a*6+-       00a*0+a*0+a*0+a*2+a*7++       x00a*0+a*0+a*4+a*4+a*7+-       00a*0+a*0+a*0+a*0+a*3++       x",
    20: "          >00a*0+a*0+a*0+a*0+a*3++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*6+a*1++       *j00a*0+a*0+a*1+a*4+a*0+-       00a*0+a*0+a*0+a*1+a*5+-       x00a*0+a*0+a*2+a*0+a*1+-       00a*0+a*0+a*0+a*0+a*3++       x",
    23: "          >00a*0+a*0+a*0+a*0+a*1++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*0+a*3++`00a*0+a*0+a*0+a*6+a*1++       *j00a*0+a*0+a*1+a*6+a*4+-       00a*0+a*0+a*0+a*0+a*3++       x00a*0+a*2+a*2+a*5+-       00a*0+a*0+a*0+a*2+a*1++       x",
    26: "          >00a*0+a*0+a*0+a*0+a*2++00a*0+a*0+a*0+a*4+a*9++g00a*0+a*0+a*0+a*1+a*0++00a*0+a*0+a*0+a*0+a*1++00a*0+a*0+a*0+a*4+a*9++g+00a*0+a*0+a*0+a*4+a*9++p00a*0+a*0+a*0+a*0+a*1++00a*0+a*0+a*0+a*4+a*9++g1+00a*0+a*0+a*0+a*0+a*1++00a*0+a*0+a*0+a*4+a*9++p000a*0+a*0+a*0+a*0+a*2++00a*0+a*0+a*0+a*4+a*9++p000a*0+a*0+a*0+a*0+a*3++00a*0+a*0+a*0+a*4+a*9++p00a*0+a*0+a*3+a*9+a*5+-       00a*0+a*0+a*0+a*2+a*1+-       x",
}


def ck(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_zip(data, expected_sha=None, check_manifest=True):
    if expected_sha:
        ck(sha(data) == expected_sha, "outer SHA mismatch")
    z = zipfile.ZipFile(io.BytesIO(data))
    ck(z.testzip() is None, "ZIP CRC failure")
    if check_manifest:
        manifest = z.read("SHA256SUMS").decode("utf-8").splitlines()
        seen = set()
        for line in manifest:
            h, name = line.split(maxsplit=1)
            name = name.removeprefix("./")
            ck(name not in seen, "duplicate manifest member")
            ck(sha(z.read(name)) == h, "member SHA mismatch: " + name)
            seen.add(name)
        ck(seen == set(z.namelist()) - {"SHA256SUMS"}, "manifest coverage mismatch")
    return z


def canonical_memory(mem):
    return [[x, y, value] for (x, y), value in sorted(mem.items())]


def state_digest(state):
    payload = json.dumps(state, sort_keys=True, separators=(",", ":")).encode()
    return sha(payload)


class Machine:
    def __init__(self, raw, cursor, memory, pos, delta):
        self.raw = raw
        self.cursor = cursor
        self.memory = dict(memory)
        self.stack = []
        self.pos = list(pos)
        self.delta = list(delta)
        self.rows = []
        self.reads = []
        self.writes = []
        self.jumps = []

    def mem_get(self, x, y):
        return self.memory.get((x, y), 32)  # Funge space default

    def run_row_to_x(self, y, expected_target, label):
        ck(self.pos[1] == y, f"{label}: wrong row entry {self.pos}")
        start = self.pos.copy()
        start_delta = self.delta.copy()
        steps = 0
        while steps < 1000:
            steps += 1
            x, yy = self.pos
            row = ROWS[yy]
            op = row[x] if 0 <= x < len(row) else " "
            before_stack = self.stack.copy()
            before_pos = self.pos.copy()
            before_delta = self.delta.copy()
            if op in "0123456789abcdef":
                self.stack.append(int(op, 16))
            elif op == " ":
                pass
            elif op == ">":
                self.delta = [1, 0]
            elif op == "#":
                self.pos = [x + 2 * self.delta[0], yy + 2 * self.delta[1]]
                continue
            elif op == "~":
                ck(self.cursor < len(self.raw), f"{label}: unexpected EOF")
                b = self.raw[self.cursor]
                self.reads.append({"site": before_pos, "cursor_before": self.cursor, "byte": b})
                self.cursor += 1
                self.stack.append(b)
            elif op == "+":
                b, a = self.stack.pop(), self.stack.pop()
                self.stack.append(a + b)
            elif op == "-":
                b, a = self.stack.pop(), self.stack.pop()
                self.stack.append(a - b)
            elif op == "*":
                b, a = self.stack.pop(), self.stack.pop()
                self.stack.append(a * b)
            elif op == "!":
                self.stack.append(int(not self.stack.pop()))
            elif op == "`":
                b, a = self.stack.pop(), self.stack.pop()
                self.stack.append(int(a > b))
            elif op == "g":
                gy, gx = self.stack.pop(), self.stack.pop()
                value = self.mem_get(gx, gy)
                self.reads.append({"site": before_pos, "memory": [gx, gy], "value": value})
                self.stack.append(value)
            elif op == "p":
                py, px, value = self.stack.pop(), self.stack.pop(), self.stack.pop()
                before = self.mem_get(px, py)
                event = {
                    "site": before_pos,
                    "delta": before_delta,
                    "stack_before": before_stack,
                    "target": [px, py],
                    "value": value,
                    "before": before,
                    "after": value,
                    "cursor": self.cursor,
                    "memory_before": canonical_memory(self.memory),
                }
                self.memory[(px, py)] = value
                event["memory_after"] = canonical_memory(self.memory)
                self.writes.append(event)
            elif op == "j":
                n = self.stack.pop()
                self.jumps.append({"site": before_pos, "operand": n, "cursor": self.cursor, "stack_after_pop": self.stack.copy()})
                self.pos = [x + self.delta[0] * (n + 1), yy + self.delta[1] * (n + 1)]
                continue
            elif op == "x":
                dy, dx = self.stack.pop(), self.stack.pop()
                self.delta = [dx, dy]
                self.pos = [x + dx, yy + dy]
                ck(self.pos == expected_target, f"{label}: unexpected x target {self.pos}, expected {expected_target}")
                ck(self.stack == [], f"{label}: stack not empty at transfer {self.stack}")
                self.rows.append({"row": y, "entry": start, "entry_delta": start_delta, "exit_site": before_pos, "exit_target": self.pos.copy(), "exit_delta": self.delta.copy(), "steps": steps})
                return
            else:
                raise AssertionError(f"{label}: unsupported opcode {op!r} at {before_pos}")
            self.pos = [x + self.delta[0], yy + self.delta[1]]
        raise AssertionError(f"{label}: row did not transfer within 1000 steps")

    def snapshot(self):
        return {
            "pos": self.pos.copy(),
            "delta": self.delta.copy(),
            "stack": self.stack.copy(),
            "cursor": self.cursor,
            "memory": canonical_memory(self.memory),
        }


def baseline_snapshots(trace, raw, offsets):
    mem = {}
    cursor = 0
    found = {}
    p_events = []
    for line in trace:
        d = json.loads(line)
        op = chr(d["raw"])
        if op == "~" and cursor < len(raw):
            if cursor in offsets:
                ck(d["pre"]["pos"] == [13, 5] and d["stack"] == [], "unexpected source read ingress")
                found[cursor] = {
                    "tick": d["tick"],
                    "pre": d["pre"],
                    "stack": d["stack"],
                    "cursor": cursor,
                    "raw_byte": raw[cursor],
                    "memory": dict(mem),
                }
            cursor += 1
        if op == "p" and d.get("pg"):
            pg = d["pg"]
            if d["pre"]["pos"] == [152, 26]:
                p_events.append({"tick": d["tick"], "target": pg["xy"], "value": pg["value"], "before": pg["before"], "after": pg["after"], "pre": d["pre"], "stack": d["stack"], "cursor": cursor, "memory": dict(mem)})
            mem[tuple(pg["xy"])] = pg["after"]
        if len(found) == len(offsets) and len(p_events) >= 4:
            # Continue through the fourth row-26 p so both offset-specific
            # baseline write comparators are available.
            pass
    ck(set(found) == set(offsets), "missing baseline byte-read snapshots")
    return found, p_events


def run_candidate(base, offset, replacement):
    raw = base["raw"][:offset] + bytes([replacement]) + base["raw"][offset + 1 :]
    m = Machine(raw, base["cursor"], base["memory"], [13, 5], [1, 0])
    m.run_row_to_x(5, [10, 8], "row5")
    m.run_row_to_x(8, [10, 17], "row8")
    m.run_row_to_x(17, [10, 20], "row17")
    state_at_20 = m.snapshot()
    m.run_row_to_x(20, [10, 23], "row20")
    m.run_row_to_x(23, [10, 26], "row23")
    state_at_26 = m.snapshot()
    m.run_row_to_x(26, [10, 5], "row26")
    special = next(w for w in m.writes if w["site"] == [152, 26])
    after_row26 = m.snapshot()
    return {
        "raw_hex": raw.hex(),
        "raw_sha256": sha(raw),
        "lexical_four_fields": lexical_four_fields(raw),
        "same_length": len(raw) == len(base["raw"]),
        "offset": offset,
        "replacement": replacement,
        "path": m.rows,
        "reads": m.reads,
        "jumps": m.jumps,
        "state_at_20": state_at_20,
        "state_at_26": state_at_26,
        "special_write": special,
        "all_row26_writes": [w for w in m.writes if w["site"][1] == 26],
        "after_row26": after_row26,
    }


def lexical_four_fields(raw):
    parts = []
    current = bytearray()
    for b in raw:
        if b in (9, 10, 13, 32):
            if current:
                parts.append(bytes(current))
                current.clear()
        else:
            current.append(b)
    if current:
        parts.append(bytes(current))
    return len(parts) == 4 and all(p and all(48 <= b <= 57 for b in p) for p in parts)


def main(folder, out_path):
    folder = pathlib.Path(folder)
    dh = checked_zip((folder / "QA31DH_20261205_OFFLINE_UNION.zip").read_bytes(), PINS["DH"])
    dl = checked_zip((folder / "QA31DL_20261207_CROSS_MEMORY_ANCESTRY.zip").read_bytes(), PINS["DL"])
    dm = checked_zip((folder / "QA31DM_20261207_EXACT_ROOT_VALUE_REPLAY.zip").read_bytes(), PINS["DM"])
    dn = checked_zip((folder / "QA31DN_20261207_LIVE_GENERATED_OPCODE_FRONTIER.zip").read_bytes(), PINS["DN"])
    do = checked_zip((folder / "QA31DO_20261207_FIRST_GUARD_ALTERNATE_INGRESS.zip").read_bytes(), PINS["DO"])
    dp = checked_zip((folder / "QA31DP_20261207_RAW_BYTE_AND_VERTICAL_SELECTOR.zip").read_bytes(), PINS["DP"])

    dp_source = json.loads(dp.read("source.json"))
    ck(dp_source["blob"] == SOURCE_BLOB, "QA31DP source blob pin")
    for y in (5, 8, 17):
        ck(dp_source["rows"][str(y)] == ROWS[y], f"source row {y} mismatch against prior source projection")

    do_result = json.loads(do.read("result.json"))
    dm_result = json.loads(dm.read("result.json"))
    dn_result = json.loads(dn.read("result.json"))
    ck(do_result["pins"]["DH"] == PINS["DH"] and do_result["pins"]["DL"] == PINS["DL"] and do_result["pins"]["DM"] == PINS["DM"] and do_result["pins"]["DN"] == PINS["DN"], "QA31DO parent pin chain")
    ck(dm_result["pins"]["DH"] == PINS["DH"] and dm_result["pins"]["DL"] == PINS["DL"], "QA31DM parent pin chain")

    nested_archives = {
        name: checked_zip(dh.read(name))
        for name in dh.namelist() if name.endswith(".zip")
    }
    nested = nested_archives["github-actions-artifact-15929599297.zip"]
    raw = nested.read(CASE + "/input.txt")
    receipt = json.loads(nested.read(CASE + "/candidate_receipt.json"))
    trace_gz = nested.read(CASE + "/trace.jsonl.gz")
    ck(raw.hex() == receipt["raw_hex"], "raw input receipt mismatch")
    ck(receipt["source_git_blob"] == SOURCE_BLOB, "signed source blob mismatch")
    ck(sha(trace_gz) == receipt["trace_sha256"], "trace receipt SHA mismatch")
    trace = gzip.decompress(trace_gz).splitlines()

    # Reconstruct exact pre-read memory snapshots at the two edited input offsets.
    baselines, baseline_p_events = baseline_snapshots(trace, raw, {3, 8})
    for off in (3, 8):
        ck(baselines[off]["raw_byte"] == 48, "expected baseline ASCII '0'")
        ck(baselines[off]["pre"]["pos"] == [13, 5], "pre-read IP mismatch")
        ck(baselines[off]["memory"].get((1, 49), 32) in (1, 3), "unexpected field index")

    # The exact 20 signed raw inputs in QA31DH/QA31DN are the frozen corpus.
    corpus = {}
    for archive_name, archive in nested_archives.items():
        for member in archive.namelist():
            if member.endswith("/input.txt"):
                name = member.split("/")[0]
                ck(name not in corpus, "duplicate case name across frozen raw archives")
                corpus[name] = archive.read(member)
    ck(len(corpus) == 20, "frozen raw corpus count")
    ck(set(dn_result["input_roster"]) == set(corpus), "QA31DN input roster differs from signed raw corpus")

    candidates = []
    for off in (3, 8):
        base = {"raw": raw, "cursor": baselines[off]["cursor"], "memory": baselines[off]["memory"]}
        for replacement in CANDIDATE_BYTES:
            item = run_candidate(base, off, replacement)
            dup = [name for name, old_raw in corpus.items() if old_raw == bytes.fromhex(item["raw_hex"])]
            item["duplicates_in_frozen_20"] = dup
            item["unique_vs_frozen_20"] = not dup
            item["same_as_other_candidate"] = [x["raw_sha256"] for x in candidates if x["raw_sha256"] == item["raw_sha256"]]
            # The source-derived special write is p(152,26): value=mem[2,49],
            # target=(10+mem[1,49],49). Validate this relation from the captured
            # pre-write memory, not from a copied expected result.
            pre_mem = {(x, y): v for x, y, v in item["special_write"]["memory_before"]}
            ck(item["special_write"]["target"] == [10 + pre_mem.get((1, 49), 32), 49], "special-write address equation")
            ck(item["special_write"]["value"] == pre_mem.get((2, 49), 32), "special-write value equation")
            ck(item["special_write"]["site"] == [152, 26], "special-write site")
            # Match the baseline p at the same target cell after the original byte read.
            target = item["special_write"]["target"]
            baseline_read_tick = baselines[off]["tick"]
            match = next((p for p in baseline_p_events if p["tick"] > baseline_read_tick and p["target"] == target), None)
            ck(match is not None, "no baseline same-target special write")
            item["baseline_special_write"] = {
                **{k: v for k, v in match.items() if k != "memory"},
                "memory": canonical_memory(match["memory"]),
            }
            item["special_write_same_address"] = item["special_write"]["target"] == match["target"]
            item["special_write_same_value"] = item["special_write"]["value"] == match["value"]
            item["special_write_same_before"] = item["special_write"]["before"] == match["before"]
            item["special_write_preserved"] = item["special_write_same_address"] and item["special_write_same_value"] and item["special_write_same_before"]
            # Full state at p includes IP, vector, operand stack, input cursor,
            # and all dynamic memory cells. Compare against the same-target baseline p.
            base_state = {
                "pos": match["pre"]["pos"],
                "delta": match["pre"]["delta"],
                "stack": match["stack"],
                "cursor": match["cursor"],
                "memory": canonical_memory(match["memory"]),
            }
            cand_state = {
                "pos": item["special_write"]["site"],
                "delta": item["special_write"]["delta"],
                "stack": item["special_write"]["stack_before"],
                "cursor": item["special_write"]["cursor"],
                "memory": item["special_write"]["memory_before"],
            }
            item["candidate_full_state_sha256"] = state_digest(cand_state)
            item["baseline_full_state_sha256"] = state_digest(base_state)
            item["full_state_equal"] = cand_state == base_state
            cm = {(x, y): v for x, y, v in cand_state["memory"]}
            bm = {(x, y): v for x, y, v in base_state["memory"]}
            diff_keys = sorted(cm.keys() | bm.keys())
            item["memory_differences_at_special_write"] = [
                {"xy": [x, y], "candidate": cm.get((x, y), 32), "baseline": bm.get((x, y), 32)}
                for x, y in diff_keys if cm.get((x, y), 32) != bm.get((x, y), 32)
            ]
            item["cursor_gap_vs_baseline"] = match["cursor"] - item["special_write"]["cursor"]
            item["native_eligible"] = item["lexical_four_fields"] and item["unique_vs_frozen_20"] and item["full_state_equal"] and item["special_write_preserved"]
            candidates.append(item)

    ck(len(candidates) == 8, "candidate count")
    ck(len({c["raw_sha256"] for c in candidates}) == 8, "candidate uniqueness")
    ck(all(c["lexical_four_fields"] and c["unique_vs_frozen_20"] for c in candidates), "candidate grammar/dedup roster")
    ck(all(c["path"][-1]["exit_target"] == [10, 5] for c in candidates), "row26 return route")
    ck(all(c["special_write"]["value"] == 1 for c in candidates), "unexpected candidate special-write value")
    ck(all(c["special_write_preserved"] is False for c in candidates), "unexpected preserved special write")
    ck(all(c["full_state_equal"] is False for c in candidates), "unexpected full-state equality")
    ck(all(c["cursor_gap_vs_baseline"] == 1 for c in candidates), "unexpected cursor gap")

    report = {
        "project_id": "PC-BRANCH-BEFUNGE98-KYRGYZ",
        "stage": "QA31DQ",
        "scope": "source-bounded rows 5,8,17,20,23,26 from exact source blob; candidate input byte substitutions only; no full-program, Native, or reference execution",
        "source_blob": SOURCE_BLOB,
        "parent_pins": PINS,
        "parent_checks": {"DH": "SHA/CRC/manifest PASS", "DL": "SHA/CRC/manifest PASS", "DM": "SHA/CRC/manifest PASS", "DN": "SHA/CRC/manifest PASS", "DO": "SHA/CRC/manifest PASS", "DP": "SHA/CRC/manifest PASS"},
        "baseline_case": CASE,
        "baseline_raw_hex": raw.hex(),
        "baseline_trace_sha256": receipt["trace_sha256"],
        "baseline_input_read_snapshots": {
            str(k): {"tick": v["tick"], "cursor": v["cursor"], "raw_byte": v["raw_byte"], "pre": v["pre"], "memory": canonical_memory(v["memory"])}
            for k, v in baselines.items()
        },
        "frozen_raw_corpus_count": len(corpus),
        "frozen_raw_corpus_case_names": sorted(corpus),
        "candidate_count": len(candidates),
        "candidate_count_unique_vs_frozen_corpus": sum(c["unique_vs_frozen_20"] for c in candidates),
        "candidate_count_preserving_special_write": sum(c["special_write_preserved"] for c in candidates),
        "candidate_count_full_state_equal": sum(c["full_state_equal"] for c in candidates),
        "candidate_count_native_eligible": sum(c["native_eligible"] for c in candidates),
        "special_write_contract": {
            "site": [152, 26],
            "target_formula": "(10 + mem[1,49], 49)",
            "value_formula": "mem[2,49]",
            "baseline_write_events": [
                {"tick": p["tick"], "target": p["target"], "value": p["value"], "before": p["before"], "cursor": p["cursor"]}
                for p in baseline_p_events
            ],
        },
        "candidates": candidates,
        "native_runs": 0,
        "reference_runs": 0,
        "ci_runs": 0,
        "stage1_accepted": False,
        "next": "Do not launch Native: all eight candidates reach p(152,26) but change its value and fail full-state equality. Continue source-only investigation for a distinct input path that preserves the write and full state; no Stage2/main/merge.",
    }
    pathlib.Path(out_path).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "candidate_count": len(candidates),
        "unique_vs_frozen_20": report["candidate_count_unique_vs_frozen_corpus"],
        "preserved_special_write": report["candidate_count_preserving_special_write"],
        "full_state_equal": report["candidate_count_full_state_equal"],
        "native_eligible": report["candidate_count_native_eligible"],
        "special_writes": [{"offset":c["offset"],"byte":c["replacement"],"target":c["special_write"]["target"],"value":c["special_write"]["value"],"baseline_value":c["baseline_special_write"]["value"],"cursor":c["special_write"]["cursor"],"baseline_cursor":c["baseline_special_write"]["cursor"]} for c in candidates],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: alternate_path.py <folder-with-pinned-archives> <result.json>")
    main(sys.argv[1], sys.argv[2])