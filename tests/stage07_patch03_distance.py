#!/usr/bin/env python3
"""PATCH03 paired Native proof: preserve legacy, correct only the chronological distance."""
import hashlib, json, pathlib, subprocess, sys
from stage02_reconstructed_save_four import run

ROOT = pathlib.Path(__file__).resolve().parents[1]
PATH = "src/calendar_production.wat"
PARENT_COMMIT = "43896da32756e44aaa4cbf736844420bd52cb02f"
PARENT_BLOB = "1ced0651216db0a72194e0c633aa08ba10f518da"
SOURCE_BLOB = "a3b0f1be457613f13336400279a4b701e8fbc101"
F = -15055671
M = (1 << 127) - 1
MASK = (1 << 30) - 1

PATCH03_FUNCTION = """  ;; PATCH03: conservar oldDistance como legado invocable y validar su resultado.
  ;; Se compara con |t-c|. COUNT(5) es scratch porque el sentido se escribe después.
  ;; No usar TMP7: SAVE/DIVMOD lo utiliza internamente.
  (func $patchedDistance (param $c i32) (param $t i32) (param $dst i32)
    (local $chronological i32)
    (call $oldDistance (call $count (i32.const 1)) (call $count (i32.const 2)) (local.get $dst))
    (local.set $chronological (call $w_abs_diff (local.get $t) (local.get $c)))
    (call $w_mag_to_saved (local.get $chronological) (call $count (i32.const 5)))
    (if (i32.ne (call $cmp (local.get $dst) (call $count (i32.const 5))) (i32.const 0))
      (then (call $copy_r (local.get $dst) (call $count (i32.const 5)))))
    (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1)))"""
OLD_CALL = "    (call $oldDistance (call $count (i32.const 1)) (call $count (i32.const 2)) (call $count (i32.const 3)))"
PATCH_CALL = "    (call $patchedDistance (local.get $c) (local.get $t) (call $count (i32.const 3)))"
WORK_ANCHOR = "  (func $work_counts_wide (param $c i32) (param $t i32)"


def blob(data):
    return hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def reverse_patch03(text):
    assert blob(text.encode("utf-8")) == SOURCE_BLOB
    insertion = PATCH03_FUNCTION + "\n\n" + WORK_ANCHOR
    assert text.count(insertion) == 1 and text.count(PATCH_CALL) == 1
    restored = text.replace(insertion, WORK_ANCHOR, 1).replace(PATCH_CALL, OLD_CALL, 1)
    assert blob(restored.encode("utf-8")) == PARENT_BLOB
    return restored


def tag(day):
    return 2 * abs(day - F) + int(day >= F)


def saved(value):
    return (value - 1) % M + 1


def normative(c, t):
    a, b = tag(c), tag(t)
    return [a, b, abs(t-c)+1, saved(a+b), 1 if t<c else 2 if t==c else 3]


def legacy(c, t):
    values = normative(c, t)
    values[2] = abs(tag(c)-tag(t))
    return values


def limbs(value):
    result = []
    while value:
        result.append(value & MASK)
        value >>= 30
    return result


def predicate(values):
    checks = []
    for slot, value in enumerate(values, 1):
        words = [len(limbs(value))] + limbs(value)
        for i, word in enumerate(words):
            checks.append(f"(i32.eq (i32.load offset={4*i} (call $count (i32.const {slot}))) (i32.const {word}))")
    pred = checks[0]
    for check in checks[1:]:
        pred = f"(i32.and {pred} {check})"
    return pred


def legacy_prepare(name, c, t):
    return (
        "  (func $" + name + "_legacy_prepare\n"
        "    (local $c i32) (local $t i32) (local $f i32) (local $cmpct i32)\n"
        "    (call $init_m)\n"
        f"    (local.set $c (call $w_from_i64 (i64.const {c})))\n"
        f"    (local.set $t (call $w_from_i64 (i64.const {t})))\n"
        f"    (local.set $f (call $w_from_i64 (i64.const {F})))\n"
        "    (call $day_count_wide (local.get $c) (local.get $f) (call $count (i32.const 1)))\n"
        "    (call $day_count_wide (local.get $t) (local.get $f) (call $count (i32.const 2)))\n"
        "    (call $oldDistance (call $count (i32.const 1)) (call $count (i32.const 2)) (call $count (i32.const 3)))\n"
        "    (call $r_add (call $count (i32.const 4)) (call $count (i32.const 1)) (call $count (i32.const 2)))\n"
        "    (local.set $cmpct (call $w_cmp (local.get $t) (local.get $c)))\n"
        "    (call $r_from_u64 (call $count (i32.const 5))\n"
        "      (if (result i64) (i32.lt_s (local.get $cmpct) (i32.const 0)) (then (i64.const 1)) (else (if (result i64) (i32.eqz (local.get $cmpct)) (then (i64.const 2)) (else (i64.const 3)))))))"
    )


def patched_prepare(name, c, t):
    return (
        "  (func $" + name + "_patched_prepare\n"
        "    (call $init_m)\n"
        f"    (call $work_counts_wide (call $w_from_i64 (i64.const {c})) (call $w_from_i64 (i64.const {t}))))"
    )


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    raw = (ROOT / PATH).read_bytes()
    text = raw.decode("utf-8")
    assert blob(raw) == SOURCE_BLOB
    subprocess.run(["git", "merge-base", "--is-ancestor", PARENT_COMMIT, "HEAD"], cwd=ROOT, check=True)
    parent = subprocess.check_output(["git", "show", PARENT_COMMIT + ":" + PATH], cwd=ROOT)
    assert blob(parent) == PARENT_BLOB
    assert reverse_patch03(text).encode("utf-8") == parent
    parent_commit = PARENT_COMMIT
    assert text.count("(func $oldDistance ") == 1
    assert text.count("(func $patchedDistance ") == 1
    assert text.count("(call $oldDistance ") == 1
    assert text.count(PATCH_CALL) == 1

    cases = [
        ("before_adj", F-2, F-1), ("before_rev", F-1, F-2),
        ("after_adj", F+1, F+2), ("equal", F, F),
        ("before_gap", F-3, F-1), ("after_gap", F+1, F+4),
        ("cross", F-1, F+1), ("cross_rev", F+1, F-1),
        ("extreme", -(1<<63), (1<<63)-1), ("min_before", -(1<<63), F-1),
    ]
    probes, expected = [], {}
    for name, c, t in cases:
        norm, old = normative(c,t), legacy(c,t)
        same = int(norm == old)
        expected[name] = {"c":str(c),"t":str(t),"normative":list(map(str,norm)),
                          "legacy":list(map(str,old)),"same":same}
        probes.append(legacy_prepare(name,c,t))
        probes.append('  (func (export "'+name+'_legacy_normative") (result i32) (call $'+name+'_legacy_prepare) '+predicate(norm)+')')
        probes.append('  (func (export "'+name+'_legacy_exact") (result i32) (call $'+name+'_legacy_prepare) '+predicate(old)+')')
        probes.append(patched_prepare(name,c,t))
        probes.append('  (func (export "'+name+'_patched_normative") (result i32) (call $'+name+'_patched_prepare) '+predicate(norm)+')')
        probes.append('  (func (export "'+name+'_patched_legacy") (result i32) (call $'+name+'_patched_prepare) '+predicate(old)+')')

    extra = "\n" + "\n".join(probes) + "\n"
    trimmed = text.rstrip()
    assert trimmed.endswith(")")
    overlay = trimmed[:-1] + extra + ")" + text[len(trimmed):]
    assert overlay.replace(extra + ")", ")", 1) == text

    (out/"source.wat").write_bytes(raw)
    (out/"parent.wat").write_bytes(parent)
    (out/"probe.wat").write_text(overlay, encoding="utf-8")
    (out/"expected.json").write_text(json.dumps(expected,indent=2)+"\n",encoding="utf-8")
    wasm = out/"probe.wasm"
    run(["wat2wasm",str(out/"probe.wat"),"-o",str(wasm)],out,"compile")
    run(["wasm-validate",str(wasm)],out,"validate")

    observed={}
    for name,row in expected.items():
        observed[name]={}
        for suffix,want in (("legacy_normative",row["same"]),("legacy_exact",1),
                            ("patched_normative",1),("patched_legacy",row["same"])):
            observed[name][suffix]=run(["wasmkit","run",str(wasm),name+"_"+suffix],out,name+"-"+suffix,want)

    case_rows=[json.loads(line) for line in (out/"cases.jsonl").read_text().splitlines()]
    assert len(case_rows)==42 and all(x["passed"] and x["rc"]==0 for x in case_rows)
    assert all(not p.read_bytes() for p in out.glob("*.stderr"))
    assert (ROOT/PATH).read_bytes()==raw

    legacy_red=sum(x["legacy_normative"]==0 for x in observed.values())
    control_green=sum(x["legacy_normative"]==1 for x in observed.values())
    legacy_exact=sum(x["legacy_exact"]==1 for x in observed.values())
    patched_green=sum(x["patched_normative"]==1 for x in observed.values())
    patched_legacy_delta=sum(x["patched_legacy"]==0 for x in observed.values())
    other_four_exact=sum(x["legacy_exact"]==1 and x["patched_normative"]==1 for x in observed.values())
    assert (legacy_red,control_green,legacy_exact,patched_green,patched_legacy_delta,other_four_exact)==(7,3,10,10,7,10)

    summary={"classification":"PATCH03_PAIRED_NATIVE","stage07_accepted":False,
             "reverse_diff_exact":True,"overlay_removal_exact":True,"parent_commit":parent_commit,
             "parent_blob":blob(parent),"parent_sha256":sha(parent),"source_blob":blob(raw),
             "source_sha256":sha(raw),"probe_sha256":sha(wasm.read_bytes()),"case_count":len(case_rows),
             "legacy_red":legacy_red,"control_green":control_green,"legacy_exact":legacy_exact,
             "patched_green":patched_green,"patched_legacy_delta":patched_legacy_delta,
             "other_four_counts_exact":other_four_exact,"observed":observed}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("PATCH03_PAIRED_NATIVE_GATE_PASS")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
