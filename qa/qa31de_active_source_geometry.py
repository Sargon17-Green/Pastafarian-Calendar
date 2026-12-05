#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""QA31DE: nine fresh active-source inputs with bounded Native step traces."""
from __future__ import print_function
import argparse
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

PRIOR_ACTIVE = set([
    "0 0 0 0",
    "1 15055671 1 15055671",
    "1 15055672 1 15055670",
    "0 123456789 1 987654321",
    "1 987654321 0 123456789",
    "0 0 1 15055671",
    "1 15055671 0 0",
    "0 1 0 2",
    "0 2 0 1",
    "0 %d 1 %d" % (10**50 + 987654321, 10**51 + 123456789),
    "1 %d 0 %d" % (10**77 + 987654321, 10**78 + 123456789),
    "1 0 0 0", "0 0 1 0", "2 10 0 10", "0 10 2 10"
])

def raw_for(fields):
    return ("%d %d %d %d\n" % fields)

def verify_case_manifest():
    labels = [case[0] for case in CASES]
    need = base.need
    need(len(labels) == 9 and len(set(labels)) == 9,
         "QA31DE case labels must be unique")
    raws = [raw_for(fields) for label, fields, valid in CASES]
    need(len(set(raws)) == 9, "QA31DE raw inputs must be unique")
    for label, fields, valid in CASES:
        raw = raw_for(fields)
        need(raw.rstrip("\n") not in PRIOR_ACTIVE,
             "QA31DE input duplicates prior active-source regression: " + label)
        need(raw not in [item[1] for item in base.INPUTS],
             "QA31DE input duplicates QA31DD: " + label)
        need((base.parse_valid_fields(raw) is not None) == valid,
             "QA31DE independent grammar classification: " + label)
    need(sum(1 for _, _, valid in CASES if valid) == 8,
         "QA31DE valid-case count")
    need(sum(1 for _, _, valid in CASES if not valid) == 1,
         "QA31DE invalid-case count")

def selftest():
    base.selftest()
    verify_case_manifest()
    print("QA31DE_SELFTEST_PASS 9 fresh active-source inputs; 8 valid, 1 invalid")

def collect(outdir, runtime):
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    refs_dir = os.path.join(outdir, "references")
    if not os.path.isdir(refs_dir):
        os.makedirs(refs_dir)

    limits = base.resource_limits()
    source = base.verify_all_pins(runtime)
    static = base.static_contract(source)
    verify_case_manifest()

    manifest_cases = []
    reference_count = 0
    for label, fields, valid in CASES:
        raw = raw_for(fields)
        receipt = base.run_child(label, raw, outdir, runtime)
        refs = []
        if valid:
            sign_c, magnitude_c, sign_t, magnitude_t = fields
            ref_specs = [
                ("counts", base.REF_COUNTS, raw, base.COUNT_BLOB),
                ("save_c", base.REF_SAVE,
                 "%d %d\n" % (sign_c, magnitude_c), base.SAVE_BLOB),
                ("save_t", base.REF_SAVE,
                 "%d %d\n" % (sign_t, magnitude_t), base.SAVE_BLOB)
            ]
            expected = []
            for suffix, path, ref_raw, blob in ref_specs:
                ref_label = label + "_" + suffix
                ref = base.native_reference(path, ref_raw, ref_label,
                                            refs_dir, blob)
                base.need(ref["exit_code"] == 0,
                          "QA31DE Native reference exit: " + ref_label)
                expected.extend(ref["output"])
                refs.append({
                    "label": ref_label, "reference_blob": blob,
                    "raw_hex": base.hex_text(ref_raw),
                    "output": ref["output"], "exit_code": ref["exit_code"]
                })
                reference_count += 1
            base.need(len(expected) == 7,
                      "QA31DE seven-field reference shape: " + label)
        else:
            expected = list(base.ERROR_OUTPUT)

        base.need(receipt["output"] == expected,
                  "QA31DE candidate/reference mismatch: " + label)
        manifest_cases.append({
            "case": label, "fields": list(fields), "valid": valid,
            "raw_hex": base.hex_text(raw), "candidate_output": receipt["output"],
            "expected_output": expected, "ticks": receipt["ticks"],
            "elapsed_seconds": receipt["elapsed_seconds"],
            "trace_sha256": receipt["trace_sha256"],
            "reference_receipts": refs
        })
        print("QA31DE_CASE_PASS", label, "ticks", receipt["ticks"],
              "references", len(refs))
        sys.stdout.flush()

    manifest = {
        "schema": "qa31de-active-source-geometry-v1",
        "project_id": PROJECT, "branch": BRANCH,
        "head": os.environ.get("QA_HEAD_SHA"),
        "workflow_sha": os.environ.get("QA_WORKFLOW_SHA"),
        "source_git_blob": base.SOURCE_BLOB,
        "source_sha256": base.SOURCE_SHA256,
        "count_reference_blob": base.COUNT_BLOB,
        "save_reference_blob": base.SAVE_BLOB,
        "runtime_sha256": base.RUNTIME_SHA256,
        "resource_limits": limits, "static_decode": static,
        "candidate_native_runs": len(manifest_cases),
        "reference_invocations": reference_count,
        "cases": manifest_cases,
        "stage1_accepted": False, "status": "PASS"
    }
    base.write_json(os.path.join(outdir, "manifest.json"), manifest)
    summary = {
        "schema": "qa31de-run-summary-v1",
        "project_id": PROJECT, "branch": BRANCH,
        "head": manifest["head"], "status": "PASS",
        "candidate_native_runs": len(manifest_cases),
        "reference_invocations": reference_count,
        "valid_cases": 8, "invalid_cases": 1,
        "stage1_accepted": False
    }
    base.write_json(os.path.join(outdir, "run_summary.json"), summary)
    print("QA31DE_ACTIVE_SOURCE_CAPTURE_PASS candidates=9 references=24")
    sys.stdout.flush()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--outdir", default="/out")
    parser.add_argument("--runtime", default=base.RUNTIME_PATH)
    args = parser.parse_args()
    if args.selftest:
        selftest()
    elif args.collect:
        collect(args.outdir, args.runtime)
    else:
        parser.error("select --selftest or --collect")

if __name__ == "__main__":
    main()
