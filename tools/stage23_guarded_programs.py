#!/usr/bin/env python3
"""توليد نسختي التداخل المحروس دون تشغيل المفسر، على القفل الجديد حصراً."""
import argparse
from hashlib import sha1
import json
from pathlib import Path
import re
import subprocess

import stage23_retained_recheck as keep
from stage23_retained_recheck import sha

TREE = "fe70890b73d2f2e6a868413b1dc54b8bdadbeade"
OLD = "1e8de1147ba46cd0eb75a47f24673bbd9783946f"
BIG = "46b57a6257ee5e38b2b47707b11894ca7db616a5"
BOOT = "f3e51dabc3c4afc95ad75ea79c572f5024f75a38"
OVERLAY = "qa/stage23_guarded_overlay.js"
CANDIDATE = "qa/stage23_save_fold_candidate.js"
PINS = {
    "src/bigint.false": BIG, "src/monster_bootstrap.false": BOOT,
    OVERLAY: "21df70bf36ccafd0af1ae74dee1bb21dc8f7a50f",
    CANDIDATE: "2c6c927ad5170422675186a6745aa3091632e7de",
    "tools/stage23_guarded_full_interleave.py": "459cf8677466d06c71ac8de71638b2e1a2a6fdf2",
}
MANIFEST = "31df8a42497f05dc0b53ad46c4a3f217d250a7a64515b034aa7b3fffe9ae27f9"
GUARDED = "b1e155c47cb4079b473a27339e546539959783fa7e0675dd26631ae58793792e"
RETAINED = "8fd48e9c270a65059f3ea47ab9f5261bd27e6448c86e313b299aaa1d905adadd"
PREP = Path("prepared/stage23_replay_mutant_prepare")
DEPTH = '§z;=~["S23_KEEP_PHYSICAL_DEPTH"0 0/]?\n'.encode()
DRAIN = b"[z;0>][%z;1-z:]#\n"
EMIT = b'z;r:"S23_HEAP_BITS_LSB="'
SPLIT = b"z;m:720a;!\n"


def locked():
    ids = subprocess.check_output(["git", "rev-parse", "HEAD", "HEAD^{tree}",
                                   *("HEAD:" + f for f in PINS)], timeout=20).decode().splitlines()
    assert ids == [keep.LOCK, TREE, *PINS.values()]
    files = {p: Path(p).read_bytes() for p in PINS}
    for name, raw in files.items():
        assert sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == PINS[name]
    assert sha(Path(keep.__file__).read_bytes()) == "f255f132298a9573d7be7d246518aa864642fe0c36d213519651268ded0b8b8f"
    return files


def overlay(out, files):
    """لا يكتب مولّد جافاسكريبت المعدل على القرص. يُعكس تغيير الثابت حرفياً."""
    script = files[OVERLAY]
    old = f'const SOURCE_BLOB = "{OLD}";'.encode()
    new = f'const SOURCE_BLOB = "{BIG}";'.encode()
    assert script.count(old) == 1 and new not in script
    bound = script.replace(old, new)
    assert bound.replace(new, old) == script
    generated = subprocess.check_output(
        ["node", "-", "src/bigint.false", "src/monster_bootstrap.false", str(out)],
        input=bound, timeout=30)
    assert json.loads(generated)["tests"] == 11
    raw = (out / "manifest.json").read_bytes()
    assert sha(raw) == MANIFEST
    m = json.loads(raw)
    assert m["source_blob"] == BIG and m["bootstrap_blob"] == BOOT
    assert m["runtime_pin"] == keep.RUNTIME and m["candidate_generator_blob"] == PINS[CANDIDATE]
    assert m["reverse_diff_exact"] and m["redirected_static_save_sites"] == 19
    assert m["guard_overhead_cells"] == 24 and m["fold_cell_limit"] == 160
    assert m["total_cell_limit_per_call"] == 184 and len(m["tests"]) == 11
    for case in m["tests"]:
        assert sha((out / "programs" / case["file"]).read_bytes()) == case["sha256"]
    boot = files["src/monster_bootstrap.false"]
    patched = (out / "overlay_monster_bootstrap.false").read_bytes()
    assert sha(patched) == m["overlay_sha256"] == GUARDED
    assert patched[:len(boot)].replace(b"41h", b"25h") == boot
    assert patched.count(b"41h") == 19 and patched.count(b"25h") == 2 and patched.count(b"42h") == 1
    assert files == locked()
    return patched, sha(bound)


def guard(expr, tag):
    return expr + '["S23_KEEP_' + tag + '"0 0/]?'


def double_block(row):
    # تحفظ m نهاية النداء الكامل الأول. لا تتشارك النتيجتان أي نطاق مادي:
    # كل نطاق في الأولى داخل [y,m)، وكل نطاق في الثانية داخل [m,z).
    checks = keep.checks(row)
    assert checks[8].startswith('o;y;<') and checks[13].startswith('v;y;<')
    first = checks[:4] + [checks[5]] + checks[8:]
    rename = str.maketrans("ovuym", "psimz")
    second = [x.translate(rename).replace("S23_KEEP_", "S23_KEEP_NEW_")
              for x in checks[8:11] + checks[13:] if "S23_KEEP_INPUT_" not in x]
    assert sum("_OVERLAP_" in x for x in first) == sum("_OVERLAP_" in x for x in second) == 36
    assert second[0].startswith("p;m;<") and second[1].startswith("p;3+z;>")
    post = [guard(expr, name) for expr, name in (
        ("m;n;-0=~", "BASE_LOST"), ("o;r;-0=~", "ROOT_LOST"),
        ("d;s;-0=~", "SMALL_LOST"), ("e;i;-0=~", "RANK_LOST"),
        ("z;m;-m;y;--0=~", "DELTA"), ("p;o;=", "ROOT_ALIAS"),
        ("e;g;!1-0=~", "RANK"))]
    post += [guard(f"d;{i}+g;!{v}-0=~", f"SMALL_{i}") for i, v in enumerate([6,1,2,3,4,5,6])]
    # تحفظ النسخ الاحتياطية في سجلات عادية. لا يغيّر الفحص سجل الثوابت أو دوال المكتبة.
    start = ["z;m:m;n:o;r:d;s:e;i:", "b;40h;!!p:"]
    return start, post, first, second


def synthetic(row, post, first, second):
    """مراقبة حراس النتيجتين على كومة اصطناعية مع تغيير كل خلية على حدة."""
    bowls, inputs = keep.table(row)
    regs = dict(x=74, y=95, b=93, d=66, e=43, k=-1, w=-1, l=-1,
                m=500, n=500, z=905, o=496, r=496, u=120, v=410, p=901, s=66, i=43)
    heap = {43: 1}
    handles = {497,498, *range(411,417)}
    handles |= {x+405 for x in handles}
    def store(start, values):
        for j, value in enumerate(values):
            assert start+j not in heap
            heap[start+j] = value
    store(66, [6,1,2,3,4,5,6])
    store(74, inputs+[74,84])
    for delta in (0,405):
        refs = [150 + 30*i + delta for i in range(6)]
        store(496+delta, [2,410+delta,120+delta])
        store(120+delta, [6]+row["returnOrder"])
        store(410+delta, [6]+refs)
        for base, values in zip(refs, bowls):
            store(base, values)
    head = "\n".join(post + first + second[:3]).encode()
    rest = "\n".join(second[3:]).encode()

    def run(h, r=regs):
        error = keep.simulate(head, r, h)
        if error:
            return error
        return keep.simulate(rest, dict(r, s=h[r["p"]+1], i=h[r["p"]+2]), h)

    assert len(heap) == 259 and run(heap) is None
    for address, val in heap.items():
        replacement = 905 if address in handles else val ^ 1
        assert run({**heap, address: replacement})
    for address in sorted(handles):
        wrong = heap[address] + (405 if address < 500 else -405)
        assert run({**heap, address: wrong})
    for r in ("m","n","r","s","i","p","o","z"):
        assert run(heap, {**regs, r: regs[r]+1})
    return dict(positive=1, cell_mutants=len(heap), cross_graph_mutants=len(handles), register_mutants=8)


def programs(files, patched, original, expected):
    retained, block = keep.build(original, expected)
    assert sha(retained) == RETAINED
    row = json.loads(expected)
    prefix = files["src/bigint.false"] + b"\n" + files["src/monster_bootstrap.false"] + b"\n"
    assert retained.startswith(prefix)
    body = retained[len(prefix):]
    assert body.count(EMIT) == body.count(SPLIT) == 1
    left, tail = body.split(EMIT)
    common, small = left.split(SPLIT)
    assert common.count(b"b;40h;!!o:") == 1 and small.endswith(block)
    new_prefix = files["src/bigint.false"] + b"\n" + patched + b"\n"
    pre = b'z;43-0=~["S23_KEEP_BASE"0 0/]?\n'
    delta = b'x;74-0=~["S23_KEEP_PRE"0 0/]?\ny;95-0=~["S23_KEEP_ARGS"0 0/]?\n'
    end = DEPTH + EMIT + tail
    head = new_prefix + pre + common + delta
    cost = b'z;m;-31-0=~["S23_KEEP_POST"0 0/]?\n'
    single = head + SPLIT + small + cost + end
    start, post, first, second = double_block(row)
    both = start + post + first + second[:3] + ["p;1+g;!s:p;2+g;!i:"] + second[3:]
    extra = ("\n".join(both) + "\n").encode()
    assert extra.count(b"b;40h;!!p:") == 1 and b"a;!" not in extra
    double = head + extra + end
    for i, program in enumerate((single, double), 1):
        fixture = program[len(new_prefix):]
        assert fixture.count(b"40h;!!") == i and fixture.count(b"34h;!!") == 3-i
        assert fixture.count(EMIT) == 1 and fixture.endswith(DRAIN + keep.GUARD)
        assert fixture.count(b"S23_FULL_PATH_OK") == 1 and b"," not in fixture and b"." not in fixture
        tags = re.findall(rb'"(S23_[A-Z0-9_]+)"0 0/', fixture)
        assert len(tags) == len(set(tags))
        restored = program.replace(new_prefix + pre, prefix, 1).replace(delta, b"", 1).replace(DEPTH, b"", 1)
        restored = restored.replace(extra, SPLIT + small, 1) if i == 2 else restored.replace(cost, b"", 1)
        assert restored == retained
    return single, double, synthetic(row, post, first, second)


def prepare(out, prepared=PREP):
    if not __debug__:
        raise RuntimeError("يلزم تفعيل التأكيدات")
    out, prepared = Path(out), Path(prepared)
    files = locked()
    receipt = (prepared/"receipt.json").read_bytes()
    if sha(receipt) == "1891764e27fc6c310343394f12049acb7afdfafa57f655fb2ea1de7d1473f723":
        original = (prepared / "1/program.false").read_bytes()
        expected = (prepared / "prepared_expected.json").read_bytes()
    else:
        assert sha(receipt) == "b7ea0e7e1bdec5e30d024e73e7b09a7e2cb7789e19f078f1e10d4c7b839104e2"
        original = (prepared / "interleaving.false").read_bytes()
        expected = (prepared / "expected.json").read_bytes()
    assert sha(original) == keep.INTER and sha(expected) == keep.EXPECTED
    out.mkdir(parents=True, exist_ok=False)
    patched, bound = overlay(out / "overlay", files)
    single, double, controls = programs(files, patched, original, expected)
    (out / "single.false").write_bytes(single)
    (out / "double.false").write_bytes(double)
    report = dict(project_id="PC-BRANCH-FALSE-ARABIC", source_pin=keep.LOCK, source_tree=TREE,
                  runtime_pin=keep.RUNTIME, runtime_sha256=keep.BINARY, source_blobs=PINS,
                  bound_generator_sha256=bound, prepared_program_sha256=keep.INTER,
                  input_receipt_sha256=sha(receipt), expected_sha256=keep.EXPECTED,
                  overlay_sha256=GUARDED, overlay_manifest_sha256=MANIFEST, guard_cases=11,
                  single_sha256=sha(single), double_sha256=sha(double),
                  single_retained_checks=192, double_disjoint_range_checks=72,
                  synthetic_double_controls=controls, physical_depth_guard=True, empty_stack_guard=True,
                  reverse_diff_exact=True, double_heap_formula="2*single_heap-157",
                  address_space_limit_bytes=2**31, timeout_seconds=600, headroom_seconds=30,
                  headroom_bytes=256*1024**2, native_executed=False, stage_acceptance=False,
                  production_promotion=False)
    (out / "receipt.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--prepared", type=Path, default=PREP)
    args = parser.parse_args()
    print(json.dumps(prepare(args.out, args.prepared), indent=2))
