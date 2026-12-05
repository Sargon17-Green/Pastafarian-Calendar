#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent Python 3 audit of QA31DE active-source Native traces and geometry."""
import argparse
import collections
import hashlib
import json
import os
import sys

import qa31dd_eof_dispatch as base

PROJECT = base.PROJECT
BRANCH = base.BRANCH
CASES = [
    ("mixed_small", (1, 1, 0, 1), True),
    ("large_127_edge", (0, 170141183460469231731687303715884105728,
                        1, 170141183460469231731687303715884105727), True),
    ("epoch_forward_one", (0, 0, 0, 1), True),
    ("epoch_reverse_one", (0, 1, 0, 0), True),
    ("recent_anchor_equal", (0, 2461319, 0, 2461319), True),
    ("recent_anchor_next", (0, 2461319, 0, 2461320), True),
    ("foundation_neighbor_forward", (1, 15055671, 1, 15055670), True),
    ("foundation_neighbor_reverse", (1, 15055670, 1, 15055671), True),
    ("invalid_sign_3", (3, 7, 0, 8), False)
]
REQUIRED_EXECUTED = set("><^v[]rwx_|jk")
STACK_STACK = set("{}u")
CONCURRENCY = set("t")
FINGERPRINTS = set("()")
COMPASS = set([(1,0),(-1,0),(0,1),(0,-1)])

def need(ok, why):
    if not ok:
        raise AssertionError(why)

def raw_for(fields):
    return ("%d %d %d %d\n" % fields).encode("ascii")

def source_char(lines, point):
    x, y = point
    if y < 0 or y >= len(lines) or x < 0 or x >= len(lines[y]):
        return 32
    return ord(lines[y][x])

def geometry_metrics(rows, lines):
    coords = set()
    edges = set()
    directions = set()
    opcodes = collections.Counter()
    p_targets = set()
    g_targets = set()
    last_write = {}
    read_after_write = 0
    p_count = 0
    g_count = 0
    dynamic_x = 0
    changed_code_writes = []
    for index, row in enumerate(rows):
        pre = row["pre"]
        pos = tuple(pre["pos"])
        coords.add(pos)
        directions.add(tuple(pre["delta"]))
        post = row["post"]
        if post is not None:
            edges.add((pos, tuple(post["pos"])))
        if pre["string"]:
            continue
        opcode = chr(int(row["raw"]))
        opcodes[opcode] += 1
        if opcode == "x" and len(row["stack"]) >= 2:
            vector = (row["stack"][-2], row["stack"][-1])
            if vector not in COMPASS:
                dynamic_x += 1
        pg = row["pg"]
        if pg is None:
            continue
        target = tuple(pg["xy"])
        if opcode == "p":
            p_count += 1
            p_targets.add(target)
            original = source_char(lines, target)
            if pg["value"] != original:
                later = any(tuple(r["pre"]["pos"]) == target for r in rows[index + 1:])
                changed_code_writes.append({
                    "tick": row["tick"], "target": list(target),
                    "old": original, "new": pg["value"],
                    "later_executed": later
                })
            last_write[target] = {"tick": row["tick"], "value": pg["value"]}
        elif opcode == "g":
            g_count += 1
            g_targets.add(target)
            if target in last_write:
                read_after_write += 1
    indegree = collections.Counter(v for u, v in edges)
    outdegree = collections.Counter(u for u, v in edges)
    return {
        "steps": len(rows), "unique_coordinates": len(coords),
        "revisits": len(rows) - len(coords),
        "unique_directed_edges": len(edges),
        "unique_directions": len(directions),
        "dynamic_x_noncompass": dynamic_x,
        "p_count": p_count, "g_count": g_count,
        "unique_p_targets": len(p_targets),
        "unique_g_targets": len(g_targets),
        "same_cell_read_after_write": read_after_write,
        "changed_code_writes": changed_code_writes,
        "fork_nodes": sum(1 for n in outdegree.values() if n > 1),
        "join_nodes": sum(1 for n in indegree.values() if n > 1),
        "edges": [[list(a), list(b)] for a, b in sorted(edges)],
        "coordinates": [list(p) for p in sorted(coords)],
        "directions": [list(d) for d in sorted(directions)],
        "opcode_counts": dict(sorted(opcodes.items()))
    }

def selftest():
    rows = [
        {"tick":1,"pre":{"pos":[0,0],"delta":[1,0],"string":False},
         "raw":ord(">"),"stack":[],"pg":None,"post":{"pos":[1,0]}},
        {"tick":2,"pre":{"pos":[1,0],"delta":[1,0],"string":False},
         "raw":ord("x"),"stack":[2,0],"pg":None,"post":{"pos":[3,0]}},
        {"tick":3,"pre":{"pos":[3,0],"delta":[2,0],"string":False},
         "raw":ord("@"),"stack":[],"pg":None,"post":None}
    ]
    m = geometry_metrics(rows, ["    ", "    "])
    need(m["steps"] == 3 and m["unique_coordinates"] == 3 and
         m["unique_directed_edges"] == 2 and m["dynamic_x_noncompass"] == 1,
         "QA31DE geometry self-test")
    print("QA31DE_AUDITOR_SELFTEST_PASS")

def audit(run_dir, source_path, runtime_path, head):
    source = base.read(source_path)
    base.verify_source_pins(source)
    need(base.sha_file(runtime_path) == base.RUNTIME_SHA256,
         "QA31DE runtime pin")
    lines = source.decode("latin1").splitlines()
    manifest = base.load_json(os.path.join(run_dir, "manifest.json"))
    summary = base.load_json(os.path.join(run_dir, "run_summary.json"))
    need(manifest["schema"] == "qa31de-active-source-geometry-v1" and
         manifest["project_id"] == PROJECT and manifest["branch"] == BRANCH and
         manifest["head"] == head and manifest["status"] == "PASS",
         "QA31DE manifest identity/status")
    need(summary["status"] == "PASS" and summary["head"] == head and
         summary["candidate_native_runs"] == 9 and
         summary["reference_invocations"] == 24 and
         summary["stage1_accepted"] is False,
         "QA31DE summary boundary")
    need(manifest["candidate_native_runs"] == 9 and
         manifest["reference_invocations"] == 24 and
         manifest["stage1_accepted"] is False,
         "QA31DE manifest invocation boundary")
    need(manifest["source_git_blob"] == base.SOURCE_BLOB and
         manifest["source_sha256"] == base.SOURCE_SHA256 and
         manifest["runtime_sha256"] == base.RUNTIME_SHA256,
         "QA31DE source/runtime pins")

    expected_cases = [(label, list(fields), valid) for label, fields, valid in CASES]
    actual_cases = [(c["case"], c["fields"], c["valid"]) for c in manifest["cases"]]
    need(actual_cases == expected_cases, "QA31DE independent case manifest")
    need(len(set(c["raw_hex"] for c in manifest["cases"])) == 9,
         "QA31DE raw input uniqueness")

    aggregate_edges = set()
    aggregate_coords = set()
    aggregate_directions = set()
    successors = collections.defaultdict(set)
    predecessors = collections.defaultdict(set)
    aggregate_opcodes = collections.Counter()
    fingerprints = set()
    per_case = []
    total_steps = 0
    total_refs = 0
    all_changed_code_writes = []

    for label, fields, valid in CASES:
        raw = raw_for(fields)
        case_dir = os.path.join(run_dir, label)
        receipt = base.load_json(os.path.join(case_dir, "candidate_receipt.json"))
        need(base.read(os.path.join(case_dir, "input.txt")) == raw and
             receipt["raw_hex"] == base.hex_text(raw),
             label + ": exact input bytes")
        need(receipt["head"] == head and
             receipt["source_git_blob"] == base.SOURCE_BLOB and
             receipt["source_sha256"] == base.SOURCE_SHA256 and
             receipt["runtime_sha256"] == base.RUNTIME_SHA256,
             label + ": candidate source/runtime receipt")
        trace_path = os.path.join(case_dir, "trace.jsonl.gz")
        trace_audit = base.audit_trace(source, trace_path, receipt, label)
        rows = base.read_trace_rows(trace_path)
        metrics = geometry_metrics(rows, lines)
        need(metrics["steps"] == receipt["ticks"],
             label + ": geometry/receipt step count")
        total_steps += metrics["steps"]
        aggregate_coords.update(tuple(p) for p in metrics["coordinates"])
        aggregate_directions.update(tuple(d) for d in metrics["directions"])
        for edge in metrics["edges"]:
            a, b = tuple(edge[0]), tuple(edge[1])
            aggregate_edges.add((a,b))
            successors[a].add(b)
            predecessors[b].add(a)
        aggregate_opcodes.update(metrics["opcode_counts"])
        fingerprint = hashlib.sha256(json.dumps(
            [(r["pre"]["pos"],r["raw"],r["pre"]["delta"],
              None if r["post"] is None else r["post"]["pos"])
             for r in rows], separators=(",",":")).encode("utf-8")).hexdigest()
        fingerprints.add(fingerprint)
        all_changed_code_writes.extend(
            [{"case":label} | item for item in metrics["changed_code_writes"]]
        )

        refs = manifest["cases"][[x[0] for x in CASES].index(label)]["reference_receipts"]
        if valid:
            sign_c, magnitude_c, sign_t, magnitude_t = fields
            ref_specs = [
                (label+"_counts", base.COUNT_BLOB, raw),
                (label+"_save_c", base.SAVE_BLOB,
                 ("%d %d\n" % (sign_c,magnitude_c)).encode("ascii")),
                (label+"_save_t", base.SAVE_BLOB,
                 ("%d %d\n" % (sign_t,magnitude_t)).encode("ascii"))
            ]
            need(len(refs) == 3, label + ": reference receipt count")
            expected_output = []
            for ref_label, blob, ref_raw in ref_specs:
                ref = base.load_json(os.path.join(run_dir,"references",ref_label+".receipt.json"))
                need(ref["role"] == ref_label and ref["exit_code"] == 0 and
                     ref["reference_blob"] == blob and
                     ref["raw_hex"] == base.hex_text(ref_raw),
                     label + ": reference receipt identity " + ref_label)
                expected_output.extend(ref["output"])
                total_refs += 1
            need(len(expected_output) == 7 and
                 receipt["output"] == expected_output and
                 manifest["cases"][[x[0] for x in CASES].index(label)]["expected_output"] == expected_output,
                 label + ": independent Native reference output")
        else:
            need(len(refs) == 0 and base.parse_valid_fields(raw) is None,
                 label + ": invalid grammar classification")
            expected_output = list(base.ERROR_OUTPUT)
            need(receipt["output"] == expected_output,
                 label + ": invalid output")
        need(manifest["cases"][[x[0] for x in CASES].index(label)]["candidate_output"] == receipt["output"],
             label + ": manifest/candidate output")
        per_case.append({
            "case": label, "valid": valid, "steps": metrics["steps"],
            "trace_sha256": receipt["trace_sha256"],
            "geometry": dict((k,v) for k,v in metrics.items()
                             if k not in ("edges","coordinates","directions")),
            "trace_audit": trace_audit
        })

    need(total_refs == 24, "QA31DE reference invocation total")
    forks = [list(p) for p, targets in successors.items() if len(targets) > 1]
    joins = [list(p) for p, sources in predecessors.items() if len(sources) > 1]
    executed = set(aggregate_opcodes)
    frontier = {
        "required_executed": sorted(REQUIRED_EXECUTED),
        "required_seen": sorted(REQUIRED_EXECUTED & executed),
        "required_missing": sorted(REQUIRED_EXECUTED - executed),
        "stack_stack_required": sorted(STACK_STACK),
        "stack_stack_seen": sorted(STACK_STACK & executed),
        "concurrency_required": sorted(CONCURRENCY),
        "concurrency_seen": sorted(CONCURRENCY & executed),
        "fingerprint_required": sorted(FINGERPRINTS),
        "fingerprint_seen": sorted(FINGERPRINTS & executed)
    }
    report = {
        "schema": "qa31de-active-source-independent-audit-v1",
        "project_id": PROJECT, "branch": BRANCH, "head": head,
        "status": "PASS",
        "finite_active_source_geometry_evidence_pass": True,
        "stage1_accepted": False,
        "full_functional_qa_pass": False,
        "geometric_spaghetti_qa_pass": False,
        "candidate_native_runs": 9, "reference_invocations": 24,
        "valid_cases": 8, "invalid_cases": 1,
        "total_native_steps": total_steps,
        "aggregate_unique_coordinates": len(aggregate_coords),
        "aggregate_unique_directed_edges": len(aggregate_edges),
        "aggregate_unique_directions": len(aggregate_directions),
        "cross_input_fork_nodes": len(forks),
        "cross_input_join_nodes": len(joins),
        "cross_input_dual_nodes": len(set(tuple(x) for x in forks) &
                                       set(tuple(x) for x in joins)),
        "unique_route_fingerprints": len(fingerprints),
        "aggregate_opcode_counts": dict(sorted(aggregate_opcodes.items())),
        "opcode_frontier": frontier,
        "changed_code_writes": all_changed_code_writes,
        "cases": per_case,
        "interpretation": (
            "Finite active-source trace corpus only. It does not close the full "
            "functional or geometric-spaghetti acceptance gates."
        )
    }
    base.write_json(os.path.join(run_dir,"active_source_geometry_audit.json"),report)
    print(json.dumps(report,sort_keys=True))
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--audit",action="store_true")
    parser.add_argument("--run-dir",default="/out")
    parser.add_argument("--source",default="src/work_counts.b98")
    parser.add_argument("--runtime",default="/tmp/pyfunge-0.5rc2.tar.gz")
    parser.add_argument("--head",default="")
    args=parser.parse_args()
    if args.selftest:
        selftest()
    elif args.audit:
        audit(args.run_dir,args.source,args.runtime,args.head)
    else:
        parser.error("select --selftest or --audit")

if __name__=="__main__":
    main()
