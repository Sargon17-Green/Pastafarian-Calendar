#!/usr/bin/env python3
"""Adapt the locked Option B primitive in a generated QA module only."""
import json
import pathlib
import sys
import run_stage02_b03_callsite_qa as qa

CANDIDATE = pathlib.Path("candidates/option-b/alias_safe_residue.wat")
BLOB = "acbbd15e24c2f7eec8f8cabe49df10292f9a880e"

def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("unexpected anchored fragment: " + old)
    return text.replace(old, new, 1)

def adapt(source, primitive):
    items = qa.top_items(qa.strip_line_comments(primitive).strip())
    if len(items) != 5 or items[0] != "module" or qa.norm(items[1]) != '(memory (export "memory") 1 1)':
        raise RuntimeError("candidate module shape drift")
    pointer, overlap, body = items[2:]
    if not pointer.startswith("(func $cell_pointer_is_valid") or not overlap.startswith("(func $cells_overlap"):
        raise RuntimeError("candidate helper identity drift")
    # Legacy cells are 64-byte aligned and confined to original 64 MiB.
    pointer = once(pointer, "(i32.const 3)", "(i32.const 63)")
    pointer = once(pointer, "(i32.const 65512)", "(i32.const 67108800)")
    body = once(body, '(func (export "residue_add_u32")', '(func $option_b_residue_add_u32')
    # Legacy inactive limbs may be stale: mask only in locals, never in source.
    load = "(local.set $a4 (i32.load offset=20 (local.get $src)))"
    masks = "\n".join(
        "    (if (i32.lt_u (local.get $len) (i32.const %d)) (then (local.set $a%d (i32.const 0))))" % (i + 1, i)
        for i in range(1, 5)
    )
    body = once(body, load, load + "\n" + masks)
    old = qa.function_body(source, "$r_add_small")
    if "(global.get $TMP8)" not in old or "(call $r_add " not in old:
        raise RuntimeError("baseline QA helper drift")
    wrapper = """(func $r_add_small (param $dst i32) (param $a i32) (param $x i32)
    (if (i32.ne (call $option_b_residue_add_u32 (local.get $dst) (local.get $a) (local.get $x)) (i32.const 0))
      (then unreachable)))"""
    for name in ("$cell_pointer_is_valid", "$cells_overlap", "$option_b_residue_add_u32"):
        if name in source:
            raise RuntimeError("candidate symbol collision: " + name)
    source = once(source, old, "\n  ".join((pointer, overlap, body, wrapper)))
    source = once(source, "  ;; QA-only scratch cell in the reserved gap.\n  (global $TMP8 i32 (i32.const 4672))\n", "")
    if "$TMP8" in source or "(global.get" in body or "(global.set" in body or "(memory.grow" in body:
        raise RuntimeError("candidate shared scratch dependency")
    if source.count("(call $qa_r_add_small (i32.const ") != 16:
        raise RuntimeError("instrumented callsite count drift")
    return source

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_stage02_option_b_callsite.py EVIDENCE_DIR")
    out = pathlib.Path(sys.argv[1])
    primitive = CANDIDATE.read_bytes()
    if qa.git_blob_sha(primitive) != BLOB:
        raise RuntimeError("candidate blob drift")
    path = out / "qa_callsite.wat"
    baseline = path.read_bytes()
    changed = adapt(baseline.decode("utf-8"), primitive.decode("utf-8")).encode("utf-8")
    (out / "qa_callsite_tmp8_baseline.wat").write_bytes(baseline)
    path.write_bytes(changed)
    audit_path = out / "callsite-audit.json"
    audit = json.loads(audit_path.read_text())
    audit["residue_implementation"] = "OPTION_B_LOCAL_LIMBS_LEGACY_CELL_ADAPTER"
    audit["candidate_git_blob"] = BLOB
    audit["baseline_qa_only_repair"] = audit["root_cause"]["qa_only_repair"]
    audit["root_cause"]["qa_only_repair"] = "candidate local limbs; no TMP8"
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n")
    receipt_path = out / "callsite-instrumentation-receipt.json"
    receipt = json.loads(receipt_path.read_text())
    receipt.update({
        "scope": "TEMPORARY_OPTION_B_CALLCHAIN_QA_ONLY",
        "helper_scratch_change": "remove TMP8; use candidate arithmetic with local limbs",
        "candidate_git_blob": BLOB,
        "candidate_sha256": qa.sha256(primitive),
        "baseline_instrumented_wat_sha256": qa.sha256(baseline),
        "instrumented_wat_sha256": qa.sha256(changed),
        "adapter_contract": "64-byte alignment; original 64 MiB; inactive legacy limbs masked in locals; first 24 bytes committed; bytes 24..63 untouched",
        "stage02_accepted": False,
    })
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False))

if __name__ == "__main__":
    main()
