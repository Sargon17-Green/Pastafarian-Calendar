#!/usr/bin/env python3
"""QA31EI: эки бөлүнгөн жолдогу маани жана башкаруу белгилерин акыркы чыгарууга чейин көзөмөлдөө."""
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
ROOTS = {(10, 49): "R10", (12, 49): "R12"}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_audit(helper, projection):
    temp = tempfile.TemporaryDirectory(prefix="qa31ei_")
    root = pathlib.Path(temp.name)
    target = root / "qa31ec_audit.py"
    shutil.copyfile(helper, target)
    (root / "source_projection.json").write_bytes(projection)
    spec = importlib.util.spec_from_file_location("qa31ei_pinned_audit", target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, temp


def pop(stack):
    return stack.pop() if stack else set()


def take(stack, count):
    need(0 <= count <= 16, "стек өлчөмү чектен чыкты")
    return [pop(stack) for _ in range(count)]


def process_case(case, native, audit, targets):
    name = case + "/trace.jsonl.gz"
    receipt = json.loads(native.read(case + "/candidate_receipt.json"))
    need(receipt["project_id"] == PROJECT and receipt["branch"] == BRANCH, f"{case}: receipt ID дал келбейт")
    need(receipt["stage1_accepted"] is False, f"{case}: Stage1 белгиси туура эмес")

    snapshots = {}
    def collect(phase, pos, op, tick, key, last, prev):
        if phase == "pre":
            snapshots[tick] = key
    replay = audit.replay(native, name, receipt, targets, collect)
    need(replay["ticks"] == receipt["ticks"], f"{case}: кадамдардын саны дал келбейт")
    need(snapshots[START][6] == (10, 49), f"{case}: баштапкы TOSS дал келбейт")

    mem_tags = {xy: set() for xy in targets}
    for xy, tag in ROOTS.items():
        mem_tags[xy] = {tag}
    stack_tags = [set(), set()]
    frame_tags = []
    control_tags = set()
    branch_events, frame_events, output_events, memory_events = [], [], [], []
    instruction_fetch_events = []
    x_controls = []
    processed_steps = 0

    for d in audit.events(native, name, receipt):
        tick = d["tick"]
        if tick < START:
            continue
        processed_steps += 1
        op = chr(d["raw"])
        pre_stack = d["stack"]
        post_stack = d["post_stack"]
        if d["post"] is None:
            need(op == "@", f"{case}:{tick}: акыркы окуя @ эмес")
            continue
        key = snapshots[tick]
        numeric_frames = key[7]
        ip = tuple(d["pre"]["pos"])
        fetch_tag = set(mem_tags.get(ip, set()))
        if fetch_tag:
            instruction_fetch_events.append({"tick": tick, "ip": list(ip), "op": op, "instruction_taint": sorted(fetch_tag), "delta_before": d["pre"]["delta"], "delta_after": d["post"]["delta"] if d["post"] else None, "ip_after": d["post"]["pos"] if d["post"] else None})
            control_tags |= fetch_tag
        need(len(stack_tags) == len(pre_stack), f"{case}:{tick}: TOSS узундугу дал келбейт")
        need(len(frame_tags) == len(numeric_frames), f"{case}:{tick}: SOSS деңгээли дал келбейт")
        need([len(x) for x in frame_tags] == [len(x) for x in numeric_frames], f"{case}:{tick}: SOSS стектеринин өлчөмү дал келбейт")

        if op in "0123456789abcdef":
            stack_tags.append(set())
        elif op in "+-*`/%":
            right = pop(stack_tags)
            left = pop(stack_tags)
            stack_tags.append(left | right)
        elif op == "!":
            stack_tags.append(pop(stack_tags))
        elif op == ":":
            top = pop(stack_tags)
            stack_tags.extend((set(top), set(top)))
        elif op == "\\":
            right = pop(stack_tags)
            left = pop(stack_tags)
            stack_tags.extend((right, left))
        elif op == "$":
            pop(stack_tags)
        elif op in "pg":
            y_tag = pop(stack_tags)
            x_tag = pop(stack_tags)
            address_tag = x_tag | y_tag
            xy = tuple(d["pg"]["xy"])
            need(xy in mem_tags, f"{case}:{tick}: проекциядан тышкаркы уяча {xy}")
            if op == "p":
                value_tag = pop(stack_tags)
                mem_tags[xy] = value_tag | address_tag
                memory_events.append({"tick": tick, "op": "p", "xy": list(xy), "value": d["pg"]["value"], "value_taint": sorted(value_tag), "address_taint": sorted(address_tag), "stored_taint": sorted(mem_tags[xy])})
            else:
                value_tag = set(mem_tags[xy])
                result_tag = value_tag | address_tag
                stack_tags.append(result_tag)
                memory_events.append({"tick": tick, "op": "g", "xy": list(xy), "value": d["pg"]["before"], "memory_taint": sorted(value_tag), "address_taint": sorted(address_tag), "result_taint": sorted(result_tag)})
        elif op == "x":
            b_tag = pop(stack_tags)
            a_tag = pop(stack_tags)
            used = a_tag | b_tag
            control_tags |= used
            x_controls.append({"tick": tick, "taint": sorted(used)})
        elif op == "w":
            b_tag = pop(stack_tags)
            a_tag = pop(stack_tags)
            used = a_tag | b_tag
            control_tags |= used
            branch_events.append({"tick": tick, "op": op, "condition_taint": sorted(used), "ip": d["pre"]["pos"], "ip_after": d["post"]["pos"]})
        elif op in "_|":
            used = pop(stack_tags)
            control_tags |= used
            branch_events.append({"tick": tick, "op": op, "condition_taint": sorted(used), "condition": pre_stack[-1] if pre_stack else 0, "ip": d["pre"]["pos"], "ip_after": d["post"]["pos"]})
        elif op == "j":
            used = pop(stack_tags)
            control_tags |= used
            branch_events.append({"tick": tick, "op": op, "condition_taint": sorted(used), "ip": d["pre"]["pos"], "ip_after": d["post"]["pos"]})
        elif op == "k":
            used = pop(stack_tags)
            control_tags |= used
            right = pop(stack_tags)
            left = pop(stack_tags)
            stack_tags.append(left | right)
            branch_events.append({"tick": tick, "op": op, "condition_taint": sorted(used), "count": pre_stack[-1] if pre_stack else 0, "ip": d["pre"]["pos"], "ip_after": d["post"]["pos"]})
        elif op == "{":
            v = pre_stack[-1] if pre_stack else 0
            count_tag = pop(stack_tags)
            control_tags |= count_tag
            frame_events.append({"tick": tick, "op": op, "count_taint": sorted(count_tag), "count": v, "ip": d["pre"]["pos"]})
            new_stack = []
            if v > 0:
                new_stack = take(stack_tags, v)[::-1]
            elif v < 0:
                stack_tags.extend(take(new_stack, -v)[::-1])
            stack_tags.extend((set(), set()))
            frame_tags.append(stack_tags)
            stack_tags = new_stack
        elif op == "}":
            need(bool(frame_tags), f"{case}:{tick}: SOSS кадры жок")
            old_stack = frame_tags.pop()
            take(old_stack, 2)  # offsetтин эки координатасы белги алып жүрбөйт
            v = pre_stack[-1] if pre_stack else 0
            count_tag = pop(stack_tags)
            control_tags |= count_tag
            frame_events.append({"tick": tick, "op": op, "count_taint": sorted(count_tag), "count": v, "ip": d["pre"]["pos"]})
            if v > 0:
                old_stack.extend(take(stack_tags, v)[::-1])
            elif v < 0:
                take(old_stack, -v)
            stack_tags = old_stack
        elif op == "u":
            n = pre_stack[-1] if pre_stack else 0
            count_tag = pop(stack_tags)
            control_tags |= count_tag
            frame_events.append({"tick": tick, "op": op, "count_taint": sorted(count_tag), "count": n, "ip": d["pre"]["pos"]})
            need(bool(frame_tags), f"{case}:{tick}: u үчүн SOSS кадры жок")
            old_stack = frame_tags[-1]
            if n > 0:
                stack_tags.extend(take(old_stack, n)[::-1])
            elif n < 0:
                take(stack_tags, -n)
                old_stack.extend(take(stack_tags, -n)[::-1])
        elif op in "><^v#[]r@":
            pass
        elif op == ".":
            value_tag = pop(stack_tags)
            output_events.append({"tick": tick, "site": d["pre"]["pos"], "value": pre_stack[-1] if pre_stack else 0, "value_taint": sorted(value_tag), "control_taint": sorted(control_tags)})
        elif op == ",":
            value_tag = pop(stack_tags)
            output_events.append({"tick": tick, "site": d["pre"]["pos"], "value": pre_stack[-1] if pre_stack else 0, "value_taint": sorted(value_tag), "control_taint": sorted(control_tags)})
        elif op in "n":
            pass
        else:
            raise ValueError(f"{case}:{tick}: таанылбаган опкод {op!r}")

        need(len(stack_tags) == len(post_stack), f"{case}:{tick}: TOSS post өлчөмү дал келбейт ({op})")
        if tick < replay["ticks"]:
            next_key = snapshots.get(tick + 1)
            if next_key is not None:
                need(len(frame_tags) == len(next_key[7]), f"{case}:{tick}: кийинки SOSS деңгээли дал келбейт")
                need([len(x) for x in frame_tags] == [len(x) for x in next_key[7]], f"{case}:{tick}: кийинки SOSS өлчөмү дал келбейт")

    need(len(output_events) == 7, f"{case}: жети чыгаруу окуясы табылган жок")
    need([x["value"] for x in output_events] == [-1] * 7, f"{case}: чыгарылыштар жети -1 эмес")
    return {
        "case": case,
        "ticks": replay["ticks"],
        "outputs": output_events,
        "branches": branch_events,
        "frame_transfers": frame_events,
        "instruction_fetches": instruction_fetch_events,
        "processed_steps": processed_steps,
        "x_direction_controls": x_controls,
        "memory_events": memory_events,
        "final_control_taint": sorted(control_tags),
        "final_toss_length": len(stack_tags),
        "final_soss_depth": len(frame_tags),
    }


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Колдонуу: python qa31ei_output_taint.py QA31DH.zip output.json")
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
            inner = dh.read("github-actions-artifact-15929599297.zip")
            need(sha(inner) == INNER_SHA256, "Native артефакт SHA-256 дал келбейт")
            with zipfile.ZipFile(io.BytesIO(inner)) as native:
                audit.verify(native)
                projection = json.loads(projection_bytes)
                coords = [tuple(map(int, x.split(","))) for x in projection["initial"].split()]
                targets = {xy: i for i, xy in enumerate(coords)}
                results = {case: process_case(case, native, audit, targets) for case in CASES}

            # Бирдей маанилүү чыгарылыштардын маалыматтык жана башкаруу көз карандылыгын бөлүү.
            for case in CASES:
                outputs = results[case]["outputs"]
                need(all(x["value"] == -1 for x in outputs), f"{case}: output мааниси күтүлгөн эмес")
                need(all(x["control_taint"] for x in outputs), f"{case}: чыгарылышта башкаруу белгиси жок")
            a, b = results[CASES[0]], results[CASES[1]]
            offsets = [a["outputs"][i]["tick"] - b["outputs"][i]["tick"] for i in range(7)]
            need(offsets == [76] * 7, "чыгаруу убакыт жылышы 76 эмес")
            need([x["site"] for x in a["outputs"]] == [x["site"] for x in b["outputs"]], "чыгаруу даректери тең эмес")
            output_data_tags = sorted({tag for case in CASES for row in results[case]["outputs"] for tag in row["value_taint"]})
            output_control_tags = sorted({tag for case in CASES for row in results[case]["outputs"] for tag in row["control_taint"]})
            branch_tags = sorted({tag for case in CASES for row in results[case]["branches"] for tag in row["condition_taint"]})
            instruction_tags = sorted({tag for case in CASES for row in results[case]["instruction_fetches"] for tag in row["instruction_taint"]})
            self_modified = {}
            for case in CASES:
                writes = [e for e in results[case]["memory_events"] if e["op"] == "p" and e["xy"] == [1500, 1860]]
                fetches = [e for e in results[case]["instruction_fetches"] if e["ip"] == [1500, 1860]]
                need(len(writes) == len(fetches) == 1, f"{case}: өзүн-өзү өзгөрткөн > буйругу табылган жок")
                need(writes[0]["value"] == 62 and writes[0]["stored_taint"] == ["R10", "R12"], f"{case}: > буйругунун жазылышы күтүлгөн эмес")
                need(fetches[0]["op"] == ">" and fetches[0]["instruction_taint"] == ["R10", "R12"], f"{case}: > опкоду белги менен окулган жок")
                need(fetches[0]["delta_before"] == [1431, 1380] and fetches[0]["delta_after"] == [1, 0], f"{case}: > багытты калыбына келтирген жок")
                self_modified[case] = {"write": writes[0], "fetch": fetches[0], "space_counterfactual": {"original_byte": 32, "no_op_effect": "delta өзгөрбөй [1431,1380] бойдон калмак", "exact_wrapped_next_ip": "эсептелген жок"}}

            result = {
                "project_id": PROJECT,
                "branch": BRANCH,
                "scope": "9702ден акыркы @га чейинки эки сакталган Native из; value-taint жана control-taint өзүнчө эсептелди.",
                "input_sha256": DH_SHA256,
                "inner_native_sha256": INNER_SHA256,
                "helper_sha256": HELPER_SHA256,
                "cases": results,
                "output_summary": {
                    "values_each": [-1] * 7,
                    "same_sites": True,
                    "tick_offsets": offsets,
                    "value_taint_union": output_data_tags,
                    "control_taint_union": output_control_tags,
                    "branch_condition_taint_union": branch_tags,
                    "instruction_fetch_taint_union": instruction_tags,
                },
                "self_modified_code": self_modified,
                "interpretation": "Чыгаруу маанилеринин түз маалыматтык белгиси менен аларга алып келген башкаруу жолунун белгиси өзүнчө берилди. Башкаруу белгиси output маанисине автоматтык түрдө кошулган жок.",
                "native_ci_stage1": {"new_native": False, "new_ci": False, "stage1_accepted": False, "production_source_changed": False},
                "conclusion": "Эки из тең жети -1 чыгарат жана чыгаруу даректери бирдей, бирок убакыттары 76 кадамга жылган. Чыгаруу маанилеринин түз value_taint белгиси бош: -1 маанилери эки түпкү айырмадан түз эсептелген эмес. Бирок output жолунун control_taint белгисине R10 жана R12 кирет. R10 биринчи | бутагына жетет; R10/R12 биргелешкен p(1500,1860) жазуусу 32 байттык бош уячаны 62 байттык > опкодуна өзгөртөт. Ал опкод [1431,1380] багытын [1,0] кылып калыбына келтирет. Эгер уяча бош бойдон калса, мейкиндик белгиси багытты өзгөртпөй калмак. Демек, R12 биринчи бутакты өзгөртпөйт, бирок кийин өзүн-өзү өзгөрткөн код аркылуу чыгаруу жолуна катышат. Бул жыйынтык эки гана сакталган изге тиешелүү.",
            }
            pathlib.Path(output_path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({
                "output_value_taint_union": output_data_tags,
                "output_control_taint_union": output_control_tags,
                "branch_condition_taint_union": branch_tags,
                "instruction_fetch_taint_union": instruction_tags,
                "tick_offsets": offsets,
                "output_count": 7,
                "exit": 0,
            }, ensure_ascii=False))
        finally:
            temp.cleanup()


if __name__ == "__main__":
    main()
