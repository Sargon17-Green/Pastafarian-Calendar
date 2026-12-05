#!/usr/bin/env python3
"""Integrated synthetic QA31CY gate receipts; not Native or operand-lineage proof."""
import copy
import gzip
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path
import qa31cy_independent_telemetry_core as core

def run_audit(rows, raw, gate_position, family, opposite, gate_value):
    old_pin, old_gate = core.PIN, core.GATE
    core.PIN = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    core.GATE = tuple(gate_position)
    try:
        with tempfile.TemporaryDirectory() as directory:
            trace = Path(directory) / "trace.jsonl.gz"
            raw_trace = b"".join(json.dumps(row, separators=(",", ":")).encode("ascii") + b"\n"
                                 for row in rows)
            trace.write_bytes(gzip.compress(raw_trace, mtime=0))
            receipt = dict(schema="qa31cy-production-telemetry-v3.1", source=core.PIN,
                           runtime=core.RUNTIME, head="synthetic-only", stage1_accepted=False,
                           family=family, opposite=opposite, gate=gate_value,
                           trace_sha256=hashlib.sha256(trace.read_bytes()).hexdigest(),
                           ticks=len(rows),
                           event_counts=dict(Counter(e[0] for row in rows for e in row[3])))
            return core.audit(raw, trace, receipt, "synthetic-only")
    finally:
        core.PIN, core.GATE = old_pin, old_gate


def owner_case(queue, opposite):
    raw = b"q|@\n @@\n @@\n" if queue else b"|@@\n@@@\n@@@\n"
    initial = [[0, 0], [1, 0], [0, 0], False, False, False]
    gate_position = [1, 0] if queue else [0, 0]
    pre = [[1, 0], [1, 0], [0, 0], False, True, False] if queue else initial
    before = [0, 9] if queue else [9, 0]
    end = 0 if queue else -1
    after = list(before)
    if opposite:
        after[end] = 0 if before[end] else 1
    delta = [0, -1] if after[end] else [0, 1]
    returned = [pre[0], delta, pre[2], False, queue, False]
    remaining = list(after); remaining.pop(end)
    target = [gate_position[0], 2] if delta[1] < 0 else [gate_position[0], 1]
    post = [target, delta, [0, 0], False, queue, False]
    gate_event = ["gate", gate_position, pre, queue, before, after]
    start = ["command", "|", pre, after, 1, None]
    finish = ["return", "|", returned, remaining, 1, None]
    if queue:
        qpost = pre
        rows = [[1, initial, ord("q"), [], qpost],
                [2, qpost, ord("|"), [gate_event, start, finish], post],
                [3, post, ord("@"), [], None]]
    else:
        rows = [[1, pre, ord("|"), [gate_event, start, finish], post],
                [2, post, ord("@"), [], None]]
    return rows, [[2 if queue else 1, before[end], after[end]]], raw, gate_position


def must_reject(rows, raw, gate_position, family, opposite, gate_value):
    try:
        run_audit(rows, raw, gate_position, family, opposite, gate_value)
    except Exception:
        return
    raise AssertionError("hostile integrated gate receipt survived")


def main():
    positive = hostile = 0
    for queue in (False, True):
        for opposite in (False, True):
            rows, gate_value, raw, gate_position = owner_case(queue, opposite)
            result = run_audit(rows, raw, gate_position, "owner", opposite, gate_value)
            assert result["conditional_frames"] == 1 and result["stage1_accepted"] is False
            positive += 1
            end = 0 if queue else -1
            gate_row = 1 if queue else 0
            variants = []
            bad = copy.deepcopy(rows); bad[gate_row][3][0][1] = [0, 1]; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][0][2][0] = [gate_position[0] + 1, 0]; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][0][3] = not queue; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][0][4][end] = 0 if bad[gate_row][3][0][4][end] else 1; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][0][5][end] += 2; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][1][3].append(99); variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3].pop(0); variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3].insert(1, copy.deepcopy(bad[gate_row][3][0])); variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][3][0], bad[gate_row][3][1] = bad[gate_row][3][1], bad[gate_row][3][0]; variants.append(bad)
            bad = copy.deepcopy(rows); bad[gate_row][2] = ord("_"); variants.append(bad)
            for bad_rows in variants:
                must_reject(bad_rows, raw, gate_position, "owner", opposite, gate_value); hostile += 1
            bad_summary = copy.deepcopy(gate_value); bad_summary[0][1] += 1
            must_reject(rows, raw, gate_position, "owner", opposite, bad_summary); hostile += 1

    rows, _, raw, gate_position = owner_case(False, False)
    rows[0][3][0][4] = [5, 0]; rows[0][3][0][5] = [5, 0]
    rows[0][3][1][3] = [5, 0]; rows[0][3][2][3] = [5]
    assert run_audit(rows, raw, gate_position, "geometry", False, [[1, 0, 0]])["conditional_frames"] == 1
    positive += 1
    no_gate = copy.deepcopy(rows); no_gate[0][3].pop(0)
    assert run_audit(no_gate, raw, gate_position, "geometry", False, [])["conditional_frames"] == 1
    positive += 1
    print("gate_receipt_integrated_regression PASS positives=%d hostile_rejected=%d" % (positive, hostile))


if __name__ == "__main__":
    main()
