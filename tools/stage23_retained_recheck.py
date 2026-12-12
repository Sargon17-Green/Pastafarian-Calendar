#!/usr/bin/env python3
"""توليد فحص احتفاظ للمرحلة 23 واختباره على نموذج صغير. لا ينفذ المفسر."""
import argparse
import hashlib
import json
import re
from itertools import combinations
from pathlib import Path

LOCK = "09b43bec1afab26d2a9c42dedfd50d73063fa7d4"
INTER = "54247a4d5c80610c442249e197affff696d3408c137061783bb05a6bf9a9d768"
EXPECTED = "5605dd8f91e047c3ed32e9c01b635a9fa6a661909a5c102d21867a9fd11b11af"
FRESH = "da5cc6b26f3d62aa8baab38af0d885d9a9e1b9d0b93eed156357f18f5410ebac"
CORPUS = "76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be"
RUNTIME = "eb3135565a8670cced3f6bbca4dbf7b014c45634"
BINARY = "a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f"
LIMIT = 2**31
GUARD = '§0=~["S23_KEEP_STACK"0 0/]?\n'.encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cells(n):
    """أعد ترميز العدد من بتاته من دون استعمال دالة المولد."""
    size = max(1, (abs(n).bit_length() + 8) // 9)
    return [(n > 0) - (n < 0), size] + [(abs(n) >> (9*i)) & 511 for i in range(size)]


def table(row):
    assert row["pair"] == [-(1 << 63), (1 << 63)-1]
    assert row["returnOrder"] == row["order46"] == [6, 1, 2, 3, 4, 5]
    bowls = [cells(n) for n in row["finalBowls"]]
    assert len(bowls) == 6 and sum(map(len, bowls)) == 98
    inputs = cells(row["pair"][0]) + cells(row["pair"][1])
    assert len(inputs) == 19
    return bowls, inputs


def checks(row):
    """إعادة قراءة السجل والجداول من الكومة بعد العودة من النداء الرخيص الثاني."""
    bowls, inputs = table(row)
    lines = []

    def fail(expr, tag):
        lines.append(expr + '["S23_KEEP_' + tag + '"0 0/]?')

    def eq(expr, value, tag):
        want = str(abs(value)) + ("_" if value < 0 else "") if isinstance(value, int) else value
        fail(expr + want + "-0=~", tag)

    def inside(reg, size, tag):
        # الحد الأعلى المستبعد m هو أول خلية خصصها النداء الرخيص الأخير.
        fail(reg + ";y;<", tag + "_LOW")
        fail(reg + ";" + str(size) + "+m;>", tag + "_HIGH")

    def apart(a, b):
        r, width, name = a
        s, length, other = b
        fail(f"{r};{width}+{s};>{s};{length}+{r};>&", name + "_OVERLAP_" + other)

    eq("k;", "w;", "FRAME")
    eq("k;", "l;", "PARENT")
    eq("b;", "x;19+", "ARG")
    eq("x;21+", "y;", "INPUT_END")
    eq("m;1+", "n;", "SECOND_BASE")
    fail("d;7+x;>", "FIRST_END")
    fail("p;n;<", "SECOND_LOW")
    fail("p;7+z;>", "SECOND_HIGH")
    inside("o", 3, "ROOT")
    eq("o;g;!", 2, "ROOT_LENGTH")
    eq("o;1+g;!", "v;", "BOWLS_HANDLE")
    eq("o;2+g;!", "u;", "ORDER_HANDLE")
    records = [("o", 3, "ROOT"), ("v", 7, "BOWLS"), ("u", 7, "ORDER")]
    for reg, size, name in records[1:]:
        inside(reg, size, name)
        eq(reg + ";g;!", 6, name + "_LENGTH")
    for left, right in combinations(records, 2):
        apart(left, right)
    for j, raw in enumerate(bowls, 1):
        name = f"BOWL_{j}"
        current = ("t", len(raw), name)
        lines.append(f"v;{j}+g;!t:")
        inside(*current)
        for other in records:
            apart(current, other)
        for i in range(1, j):
            lines.append(f"v;{i}+g;!q:")
            apart(current, ("q", len(bowls[i-1]), f"BOWL_{i}"))
        for i, value in enumerate(raw):
            eq(f"t;{i}+g;!", value, f"{name}_CELL_{i}")
    for i, value in enumerate(row["returnOrder"], 1):
        eq(f"u;{i}+g;!", value, f"ORDER_{i}")
    for i, value in enumerate(inputs + ["x;0+", "x;10+"]):
        eq(f"x;{i}+g;!", value, f"INPUT_{i}")
    assert sum("_OVERLAP_" in line for line in lines) == 36
    return lines


def build(original, expected):
    """إدراج قابل للعكس دون تعديل عمليات المصدر أو تخصيص خلايا في الكومة."""
    if not __debug__:
        raise RuntimeError("يلزم تفعيل التأكيدات")
    assert sha(original) == INTER and sha(expected) == EXPECTED
    start = b'e;g;!1-0=~["S23_INTER_FIRST_ARG_FINAL"0 0/]?\n'
    assert original.count(start) == 1 and original.endswith(b"[z;0>][%z;1-z:]#\n")
    before, after = original.split(start)
    assert before.count(b"m;34h;!!p:") == 1 and after.startswith(b'z;r:"S23_HEAP_BITS_LSB="')
    lines = checks(json.loads(expected))
    block = ("\n".join(lines) + "\n").encode()
    assert not any(t in block for t in (b"a;!", b"h;!!", b"z:", b"k:"))
    program = before + start + block + after + GUARD
    assert program.count(block) == 1 and program.count(GUARD) == 1
    assert program.removesuffix(GUARD).replace(block, b"", 1) == original
    return program, block


def simulate(block, registers, heap):
    """تقييم مجموعة التعليمات المضافة فقط على خلايا اصطناعية، مع كشف أثر المكدس."""
    regs = registers.copy()
    for line in block.decode().splitlines():
        expr, split, tail = line.partition('["')
        stack = []
        tokens = re.findall(r"g;!|[a-z][;:]|[0-9]+_?|[-+<>=~&]", expr)
        assert "".join(tokens) == expr
        for token in tokens:
            if token == "g;!":
                assert len(stack) == 1
                stack.append(heap[stack.pop()])
            elif token.endswith(";"):
                stack.append(regs[token[0]])
            elif token.endswith(":"):
                assert token in ("q:", "t:")
                regs[token[0]] = stack.pop()
            elif token[0].isdigit():
                stack.append(-int(token[:-1]) if token.endswith("_") else int(token))
            elif token == "~":
                stack.append(~stack.pop())
            else:
                b, a = stack.pop(), stack.pop()
                stack.append({"+": a+b, "-": a-b, "<": -int(a<b), ">": -int(a>b),
                              "=": -int(a==b), "&": a&b}[token])
        if split:
            assert re.fullmatch(r'S23_KEEP_[A-Z0-9_]+"0 0/\]\?', tail)
            assert len(stack) == 1
            if stack.pop():
                return tail.split('"')[0]
        assert not stack
    return None


def controls(block, row):
    """تغيير خلية واحدة في كل تجربة وفحص رفض التشارك الجزئي والكامل."""
    bowls, inputs = table(row)
    regs = dict(x=72, y=93, b=91, d=64, m=500, n=501, p=523, z=531,
                k=-1, w=-1, l=-1, o=496, u=120, v=410)
    handles = [150+30*i for i in range(6)]
    heap = {}
    for start, data in [(72, inputs+[72, 82]), (496, [2, 410, 120]),
                        (120, [6]+row["returnOrder"]), (410, [6]+handles), *zip(handles, bowls)]:
        for i, x in enumerate(data):
            assert start+i not in heap
            heap[start+i] = x
    assert len(heap) == 136 and simulate(block, regs, heap) is None
    for address in heap:
        # حوّل كل مقبض إلى عنوان خارج النطاق، وغيّر كل قيمة عددية ببت واحد.
        wrong = 500 if address in {497, 498, *range(411, 417)} else heap[address] ^ 1
        assert simulate(block, regs, {**heap, address: wrong}) is not None
    for address in [150, 166, 135, 410, 122, 496-15]:
        marker = simulate(block, regs, {**heap, 412: address})
        assert marker and "_OVERLAP_" in marker, marker
    for reg in ("k", "b", "w", "l", "x", "y", "m", "n", "o", "u", "v", "d", "p"):
        bad = {**regs, reg: 999}
        assert simulate(block, bad, heap) is not None
    return {"positive": 1, "cell_mutants": len(heap), "overlap_mutants": 6, "register_mutants": 13}


def project(boundary):
    """إسقاط مشروط باستقلال عدد التخصيصات عن إزاحة الكومة، لا قياس لنداء ثانٍ."""
    case = boundary / "case_01"
    assert sha((case / "receipt.json").read_bytes()) == "48aa3e75a1ab95f9edfdd156dbc3c73aaab7511c5f2a1858302ea07cd058c2fb"
    r = json.loads((case / "receipt.json").read_bytes())
    assert (boundary / "source_lock.txt").read_text().splitlines() == [LOCK, "fe70890b73d2f2e6a868413b1dc54b8bdadbeade"]
    assert (boundary / "run_identity.txt").read_text().splitlines() == ["4106d7b04a5439945b8e571db35470340f430fc9", "48963425209", "1"]
    assert (boundary / "runtime_observed.txt").read_text().strip() == RUNTIME
    assert sha((boundary / "false_int").read_bytes()) == BINARY
    assert sha((case / "program.false").read_bytes()) == r["program_sha256"] == FRESH
    assert r["passed"] is True and r["exit_code"] == 0 and not (case / "stderr.txt").read_bytes()
    assert r["heap_cells"] == 73235460 and 0 < r["elapsed_seconds"] <= 600
    assert (case / "stdout.txt").read_bytes() == b"S23_HEAP_BITS_LSB=" + format(r["heap_cells"], "b")[::-1].encode() + b";S23_FULL_PATH_OK"
    increment = r["heap_cells"] - 41 - 21
    same = r["heap_cells"] + increment
    assert same * 24 > LIMIT and (same + 21) * 24 > LIMIT
    return {"fresh_heap": r["heap_cells"], "estimated_op40_delta": increment,
            "assumed_lp64_bytes_per_token": 24, "same_args_estimated_cells": same,
            "same_args_estimated_bytes": same*24, "new_args_estimated_bytes": (same+21)*24,
            "estimated_seconds_linear": round(2*r["elapsed_seconds"], 3),
            "timeout_seconds": 600, "address_space_limit_bytes": LIMIT,
            "required_headroom_bytes": 256*1024**2, "required_headroom_seconds": 30,
            "safe_to_start_unmodified_double": False}


def main():
    if not __debug__:
        raise RuntimeError("يلزم تفعيل التأكيدات")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, default=Path("prep/stage23_replay_mutant_prepare"))
    parser.add_argument("--corpus", type=Path, default=Path("calc/corpus.json"))
    parser.add_argument("--boundary", type=Path, default=Path("bounds"))
    parser.add_argument("--out", type=Path, default=Path("evidence/stage23_retained_recheck"))
    args = parser.parse_args()
    original = (args.prepared / "interleaving.false").read_bytes()
    expected = (args.prepared / "expected.json").read_bytes()
    corpus = args.corpus.read_bytes()
    assert sha(corpus) == CORPUS
    records = json.loads(corpus)["records"]
    assert len(records) == 55 and records[1] == json.loads(expected)
    program, block = build(original, expected)
    report = dict(project_id="PC-BRANCH-FALSE-ARABIC", source_pin=LOCK, runtime_pin=RUNTIME,
                  prepared_program_sha256=INTER, corpus_sha256=CORPUS, expected_sha256=EXPECTED,
                  recheck_sha256=sha(block), program_sha256=sha(program), reverse_diff_exact=True,
                  retained_rechecks=block.count(b'S23_KEEP_'), final_stack_guards=1,
                  synthetic_controls=controls(block, records[1]), projection=project(args.boundary),
                  native_executed=False, double_full_executed=False, stage_acceptance=False)
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "retained.false").write_bytes(program)
    (args.out / "block.false").write_bytes(block)
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    (args.out / "receipt.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
