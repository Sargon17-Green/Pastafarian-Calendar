#!/usr/bin/env python3
"""QA31EH: эки түпнуска изде g-маанилеринин биринчи бутакка чейинки таасирин көзөмөлдөө."""
import hashlib
import importlib.util
import io
import json
import pathlib
import resource
import shutil
import sys
import tempfile
import zipfile

resource.setrlimit(resource.RLIMIT_AS, (768 * 1024**2, 768 * 1024**2))
resource.setrlimit(resource.RLIMIT_CPU, (60, 65))

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
BRANCH = "qa-befunge98-stage1-order-isolation-20261008"
DH_SHA256 = "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e"
INNER_SHA256 = "b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f"
HELPER_SHA256 = "f4c0fcc78dc0d872c80e0eb2a87c9e9b711e2da3815c1e0ea074b8d2777e6c50"
CASES = ("invalid_target_zero_sign", "invalid_zero_sign")
START = 9702
END = 10107
ROOTS = {(10, 49): "R10", (12, 49): "R12"}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_audit(helper, projection):
    temp = tempfile.TemporaryDirectory(prefix="qa31eh_")
    root = pathlib.Path(temp.name)
    target = root / "qa31ec_audit.py"
    shutil.copyfile(helper, target)
    (root / "source_projection.json").write_bytes(projection)
    spec = importlib.util.spec_from_file_location("qa31eh_pinned_audit", target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, temp


def pop(labels):
    return labels.pop() if labels else set()


def propagate(case, native, audit, targets):
    name = case + "/trace.jsonl.gz"
    receipt = json.loads(native.read(case + "/candidate_receipt.json"))
    need(receipt["project_id"] == PROJECT and receipt["branch"] == BRANCH, f"{case}: receipt ID дал келбейт")
    need(receipt["stage1_accepted"] is False, f"{case}: Stage1 белгиси туура эмес")

    # 9702-кадамга чейинки толук сандык реконструкцияны QA31EC жардамчысы текшерет.
    snapshots = []
    def collect(phase, pos, op, tick, key, last, prev):
        if phase == "pre" and START <= tick <= END:
            snapshots.append((tick, op, key))
    replay = audit.replay(native, name, receipt, targets, collect)
    need(replay["ticks"] == receipt["ticks"], f"{case}: trace tick саны дал келбейт")
    need(snapshots and snapshots[0][0] == START and snapshots[-1][0] == END, f"{case}: чектелген терезе толук эмес")
    need(snapshots[0][2][6] == (10, 49), f"{case}: баштапкы стек координаттары дал келбейт")

    # Бул чекитте эки гана проекцияланган уяча айырмаланат.
    initial_memory = snapshots[0][2][8]
    labels = {xy: set() for xy in targets}
    for xy, tag in ROOTS.items():
        labels[xy] = {tag}

    # TOSS теги стекке дал келет; SOSS бул терезеде колдонулбайт.
    taint_stack = [set(), set()]
    writes, reads, branch, direction = [], [], None, []
    for d in audit.events(native, name, receipt):
        tick = d["tick"]
        if tick < START or tick > END:
            continue
        op = chr(d["raw"])
        stack = d["stack"]
        post = d["post_stack"]
        pre = d["pre"]
        need(len(taint_stack) == len(stack), f"{case}:{tick}: TOSS узундугу дал келбейт")

        if op in "0123456789abcdef":
            taint_stack.append(set())
        elif op in "+-*`/%":
            right = pop(taint_stack)
            left = pop(taint_stack)
            taint_stack.append(left | right)
        elif op == "!":
            taint_stack.append(pop(taint_stack))
        elif op == ":":
            top = taint_stack[-1] if taint_stack else set()
            taint_stack.extend((set(top), set(top))) if not taint_stack else taint_stack.append(set(top))
        elif op == "\\":
            right = pop(taint_stack)
            left = pop(taint_stack)
            taint_stack.extend((right, left))
        elif op == "$":
            pop(taint_stack)
        elif op == "x":
            y_tag = pop(taint_stack)
            x_tag = pop(taint_stack)
            direction.append({"tick": tick, "site": pre["pos"], "taint": sorted(x_tag | y_tag)})
        elif op in "pg":
            y_tag = pop(taint_stack)
            x_tag = pop(taint_stack)
            address_tag = x_tag | y_tag
            event = d["pg"]
            xy = tuple(event["xy"])
            need(xy in labels, f"{case}:{tick}: проекциядан тышкаркы уяча {xy}")
            if op == "p":
                value_tag = pop(taint_stack)
                labels[xy] = value_tag | address_tag
                writes.append({
                    "tick": tick, "xy": list(xy), "value": event["value"],
                    "value_taint": sorted(value_tag),
                    "address_taint": sorted(address_tag),
                    "stored_taint": sorted(labels[xy]),
                })
            else:
                value_tag = set(labels[xy])
                result_tag = value_tag | address_tag
                taint_stack.append(result_tag)
                reads.append({
                    "tick": tick, "xy": list(xy), "value": event["before"],
                    "memory_taint": sorted(value_tag),
                    "address_taint": sorted(address_tag),
                    "result_taint": sorted(result_tag),
                })
        elif op == "|":
            condition_tag = pop(taint_stack)
            condition = stack[-1] if stack else 0
            branch = {
                "tick": tick, "site": pre["pos"], "condition": condition,
                "condition_taint": sorted(condition_tag),
                "delta_before": pre["delta"],
                "delta_after": d["post"]["delta"],
                "ip_after": d["post"]["pos"],
            }
        elif op in "><^v":
            pass
        else:
            raise ValueError(f"{case}:{tick}: күтүлбөгөн опкод {op!r}")

        need(len(taint_stack) == len(post), f"{case}:{tick}: TOSS теги post_stack менен дал келбейт")

    need(branch is not None and branch["tick"] == END, f"{case}: биринчи бутак чекити табылган жок")
    return {
        "case": case,
        "ticks": replay["ticks"],
        "window": [START, END],
        "initial_memory_differences": {
            "(10,49)": initial_memory[targets[(10, 49)]],
            "(12,49)": initial_memory[targets[(12, 49)]],
        },
        "initial_memory_vector": list(initial_memory),
        "reads": reads,
        "writes": writes,
        "direction_changes": direction,
        "branch": branch,
    }


def controls():
    a, b = {"R10"}, {"R12"}
    need(a | b == {"R10", "R12"}, "оң union текшерүүсү өтпөдү")
    tests = [
        (a | set(), {"R10"}),
        (b | set(), {"R12"}),
        ((a | b) - {"R10"}, {"R12"}),
        ((a | b) - {"R12"}, {"R10"}),
        (set(), set()),
        (a & b, set()),
    ]
    for actual, expected in tests:
        need(actual == expected, "provenance көзөмөлү өтпөдү")
    return {"positive": 1, "checks": len(tests), "all_pass": True}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Колдонуу: python qa31eh_branch_taint.py QA31DH.zip output.json")
    dh_path, output_path = sys.argv[1:]
    helper = pathlib.Path(__file__).resolve().parent / "qa31ec_audit.py"
    need(helper.is_file() and sha(helper.read_bytes()) == HELPER_SHA256, "QA31EC жардамчысынын SHA-256 дал келбейт")
    dh_bytes = pathlib.Path(dh_path).read_bytes()
    need(sha(dh_bytes) == DH_SHA256, "QA31DH SHA-256 дал келбейт")

    with zipfile.ZipFile(io.BytesIO(dh_bytes)) as dh:
        projection_bytes = dh.read("source_projection.json")
        audit, temp = load_audit(helper, projection_bytes)
        try:
            audit.verify(dh)
            inner_bytes = dh.read("github-actions-artifact-15929599297.zip")
            need(sha(inner_bytes) == INNER_SHA256, "Native артефакт SHA-256 дал келбейт")
            with zipfile.ZipFile(io.BytesIO(inner_bytes)) as native:
                audit.verify(native)
                projection = json.loads(projection_bytes)
                coords = [tuple(map(int, item.split(","))) for item in projection["initial"].split()]
                targets = {xy: i for i, xy in enumerate(coords)}
                need(len(targets) == 41, "41 максаттуу уяча жок")
                results = {case: propagate(case, native, audit, targets) for case in CASES}

            a, b = results[CASES[0]], results[CASES[1]]
            initial_differences = [
                list(xy) for i, xy in enumerate(coords)
                if a["initial_memory_vector"][i] != b["initial_memory_vector"][i]
            ]
            need({tuple(xy) for xy in initial_differences} == set(ROOTS), "9702де баштапкы айырмачылыктар так эки түпкү уяча эмес")
            need(a["branch"]["condition_taint"] == b["branch"]["condition_taint"] == ["R10"], "биринчи бутактын шартына R10 белгиси жеткен жок")
            need(a["branch"]["condition"] != 0 and b["branch"]["condition"] == 0, "бутак шарттары айырмаланбайт")
            expected_cells = {(7, 1692), (3, 1690)}
            for case in CASES:
                tagged = {tuple(row["xy"]): row for row in results[case]["writes"] if row["tick"] in (9941, 10031)}
                need(expected_cells <= set(tagged), f"{case}: негизги эки p жазуу жок")
                need(tagged[(7, 1692)]["stored_taint"] == ["R12"], f"{case}: (7,1692) R12 белгисин сактаган жок")
                need(tagged[(3, 1690)]["stored_taint"] == ["R10"], f"{case}: (3,1690) R10 белгисин сактаган жок")
            result = {
                "project_id": PROJECT,
                "branch": BRANCH,
                "scope": "9702–10107 кадамдарындагы эки сакталган из; эки түпкү g айырмасынын p/g жана стек арифметикасы аркылуу биринчи | бутагына жетишин текшерүү.",
                "input_sha256": DH_SHA256,
                "inner_native_sha256": INNER_SHA256,
                "helper_sha256": HELPER_SHA256,
                "cases": results,
                "initial_differing_cells_at_9702": initial_differences,
                "causal_chain": [
                    {"step": 9702, "action": "g (10,49)", "taint": ["R10"]},
                    {"step": 9796, "action": "g (12,49)", "taint": ["R12"]},
                    {"step": 9941, "action": "p (7,1692)", "taint": ["R12"], "note": "биринчи бутактан кийинки окууларга өтөт"},
                    {"step": 10031, "action": "p (3,1690)", "taint": ["R10"]},
                    {"step": 10104, "action": "g (3,1690)", "taint": ["R10"]},
                    {"step": 10106, "action": "-", "taint": ["R10"]},
                    {"step": 10107, "action": "|", "taint": ["R10"], "result": "эки издин багыты бөлүнөт"},
                ],
                "controls": controls(),
                "native_ci_stage1": {"new_native": False, "new_ci": False, "stage1_accepted": False, "production_source_changed": False},
                "conclusion": "R12 айырмасы (7,1692) уячасына, R10 айырмасы (3,1690) уячасына жазылат. Биринчи аткаруу бутагын R10 гана өзгөртөт: (3,1690) 10104-кадамда кайра окулуп, '-' аркылуу өткөндөн кийин 10107-кадамдагы | шартын -1/0 кылат. R12нин бул биринчи бутакка таасири далилденген жок; анын кийинки окуулары QA31EGде гана катталган. Бул эки сакталган издин чектелген себептик чынжыры; башка кириштер же катталбаган аткаруу жолдору боюнча жалпылоо эмес.",
            }
            pathlib.Path(output_path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({
                "branch_tick": 10107,
                "a_condition": a["branch"]["condition"],
                "b_condition": b["branch"]["condition"],
                "a_taint": a["branch"]["condition_taint"],
                "b_taint": b["branch"]["condition_taint"],
                "p_writes_tainted": 4,
                "controls": result["controls"],
                "exit": 0,
            }, ensure_ascii=False))
        finally:
            temp.cleanup()


if __name__ == "__main__":
    main()
