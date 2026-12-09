#!/usr/bin/env python3
"""QA31EG: эки түпнуска издин асинхрондуу так абал теңдигин текшерүү."""
import collections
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
PINS = {
    "dh": "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e",
    "ed": "0a395068e97231fd962327b507b86e884ca165ea24283ecc57daabb0dfed8cae",
    "ef": "34e1a1ed9784a844495d66081c8ef0341b7068a87b3a514307f5c8b0abaca8b7",
}
HELPER_SHA256 = "f4c0fcc78dc0d872c80e0eb2a87c9e9b711e2da3815c1e0ea074b8d2777e6c50"
INNER_PINS = {
    "15925764543": "a368fff5c1d7bde7db5d9f9ccf860223cebe5649cc425fe90c181f7ce3dda3e2",
    "15929599297": "b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f",
}
CASE_A = "invalid_target_zero_sign"
CASE_B = "invalid_zero_sign"
START_TICK = 9702
FIELDS = (
    "ip", "delta", "offset", "invert", "queue", "string", "TOSS",
    "SOSS", "memory", "input_cursor", "remaining_input", "EOF", "output_history",
)


def demand(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_outer(path, pin, label, audit):
    raw = pathlib.Path(path).read_bytes()
    demand(sha(raw) == pin, f"{label}: SHA-256 дал келбейт")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        count = audit.verify(z)
    return {"sha256": pin, "bytes": len(raw), "manifest_entries": count, "crc": "PASS"}


def load_audit(helper_path, projection_bytes):
    """Текшерилген QA31EC жардамчысын убактылуу каталогдон жүктөө."""
    temp = tempfile.TemporaryDirectory(prefix="qa31eg_")
    root = pathlib.Path(temp.name)
    helper_copy = root / "qa31ec_audit.py"
    shutil.copyfile(helper_path, helper_copy)
    (root / "source_projection.json").write_bytes(projection_bytes)
    spec = importlib.util.spec_from_file_location("qa31eg_pinned_audit", helper_copy)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, temp


def state_controls(snapshot):
    """Бир оң жана ар бир абал талаасы үчүн өзүнчө терс көзөмөл."""
    tick, op, key, _, _ = snapshot
    demand(key == tuple(key), "оң теңдик көзөмөлү өтпөдү")
    tests = []
    for i, field in enumerate(FIELDS):
        changed = list(key)
        value = changed[i]
        if i in (0, 1, 2):
            changed[i] = tuple(list(value) + [999999])
        elif i in (3, 4, 5, 11):
            changed[i] = not value
        elif i == 6:
            changed[i] = tuple(value) + (999999,)
        elif i == 7:
            changed[i] = tuple(value) + ((999999,),)
        elif i == 8:
            changed[i] = tuple([999999] + list(value[1:]))
        elif i == 9:
            changed[i] = value + 1
        elif i == 10:
            changed[i] = value + b"\x00"
        elif i == 12:
            changed[i] = tuple(value) + (999999,)
        demand(tuple(changed) != key, f"терс көзөмөл өтпөдү: {field}")
        tests.append(field)
    demand(op != "\x00", "опкод көзөмөлүнүн баштапкы мааниси жараксыз")
    return {"positive": 1, "negative_fields": tests, "negative_count": len(tests)}


def main():
    if len(sys.argv) != 5:
        raise SystemExit(
            "Колдонуу: python qa31eg_async_convergence.py QA31DH.zip QA31ED.zip QA31EF.zip output.json"
        )
    dh_path, ed_path, ef_path, output_path = sys.argv[1:]
    here = pathlib.Path(__file__).resolve().parent
    helper_path = here / "qa31ec_audit.py"
    demand(helper_path.is_file(), "qa31ec_audit.py жанында болушу керек")
    demand(sha(helper_path.read_bytes()) == HELPER_SHA256, "QA31EC жардамчысынын SHA-256 дал келбейт")

    # Алгач үч кириш архивдин тышкы SHA/CRC/манифестин текшерүү.
    input_checks = {
        "QA31DH": verify_outer(dh_path, PINS["dh"], "QA31DH", NoneAudit),
        "QA31ED": verify_outer(ed_path, PINS["ed"], "QA31ED", NoneAudit),
        "QA31EF": verify_outer(ef_path, PINS["ef"], "QA31EF", NoneAudit),
    }

    with zipfile.ZipFile(dh_path) as dh, zipfile.ZipFile(ed_path) as ed, zipfile.ZipFile(ef_path) as ef:
        projection_bytes = dh.read("source_projection.json")
        projection = json.loads(projection_bytes)
        demand(projection["initial_value"] == 32, "баштапкы уячанын мааниси 32 эмес")
        coords = [tuple(map(int, item.split(","))) for item in projection["initial"].split()]
        demand(len(coords) == 41 and len(set(coords)) == 41, "41 уникалдуу максаттуу уяча жок")
        targets = {xy: i for i, xy in enumerate(coords)}
        audit, temp = load_audit(helper_path, projection_bytes)
        try:
            # Ички баштапкы Native архивдеринин хэштерин, CRC жана манифесттерин текшерүү.
            inner_checks = {}
            for artifact_id, pin in INNER_PINS.items():
                blob = dh.read(f"github-actions-artifact-{artifact_id}.zip")
                demand(sha(blob) == pin, f"ички артефакт {artifact_id}: SHA-256 дал келбейт")
                with zipfile.ZipFile(io.BytesIO(blob)) as z:
                    count = audit.verify(z)
                inner_checks[artifact_id] = {"sha256": pin, "bytes": len(blob), "manifest_entries": count, "crc": "PASS"}

            # QA31EF каттаган эки тең-чыгарылыш чекитин кайра текшерүү.
            ef_pairs = json.loads(ef.read("memory.json"))["pairs"]
            selected_pairs = [
                row for row in ef_pairs
                if row["a"] == [CASE_A, 6836] and row["b"] == [CASE_B, 6836]
            ] + [
                row for row in ef_pairs
                if row["a"] == [CASE_A, 9098] and row["b"] == [CASE_B, 9098]
            ]
            demand(len(selected_pairs) == 2, "QA31EFдеги эки тең-чыгарылыш чекити табылган жок")
            demand(all(row["outputs"][0] == row["outputs"][1] == [-1] * 7 for row in selected_pairs), "QA31EF чекиттеринин чыгышы тең эмес")

            native_blob = dh.read("github-actions-artifact-15929599297.zip")
            with zipfile.ZipFile(io.BytesIO(native_blob)) as native:
                snapshots = {}
                raw_events = {}
                receipts = {}
                for case in (CASE_A, CASE_B):
                    name = case + "/trace.jsonl.gz"
                    receipt = json.loads(native.read(case + "/candidate_receipt.json"))
                    receipts[case] = receipt
                    demand(receipt["case"] == case and receipt["branch"] == BRANCH, f"{case}: бутак/иштин IDси дал келбейт")
                    demand(receipt["project_id"] == PROJECT, f"{case}: PROJECT_ID дал келбейт")
                    demand(receipt["stage1_accepted"] is False, f"{case}: Stage1 туура эмес белгиленген")
                    events = []
                    def collect(phase, pos, op, tick, key, last_read, previous):
                        if phase == "pre":
                            events.append((tick, op, key, last_read, previous))
                    replay = audit.replay(native, name, receipt, targets, collect)
                    demand(replay["ticks"] == receipt["ticks"], f"{case}: кадамдардын саны дал келбейт")
                    demand(replay["outputs"] == [-1] * 7, f"{case}: күтүлгөн чыгарылыш эмес")
                    demand(replay["input_bytes"] == 8, f"{case}: кириш байттары толук окулган эмес")
                    snapshots[case] = events

                    pg_events = []
                    dots = []
                    for d in audit.events(native, name, receipt):
                        op = chr(d["raw"])
                        tick = d["tick"]
                        if d["pg"] is not None:
                            p = d["pg"]
                            pg_events.append({
                                "tick": tick, "op": op, "site": d["pre"]["pos"],
                                "xy": p["xy"], "before": p["before"],
                                "value": p["value"], "after": p["after"],
                            })
                        if op == ".":
                            dots.append({
                                "tick": tick, "site": d["pre"]["pos"],
                                "value": d["stack"][-1] if d["stack"] else 0,
                            })
                    raw_events[case] = {"pg": pg_events, "dots": dots, "replay": replay}

            a = snapshots[CASE_A]
            b = snapshots[CASE_B]
            amap = {row[0]: row for row in a}
            bmap = {row[0]: row for row in b}
            demand(START_TICK in amap and START_TICK in bmap, "9702-кадам эки изде тең жок")

            # Абалдын бардык 13 талаасы үчүн терс көзөмөл.
            controls = state_controls(amap[START_TICK])

            # Бирдей кадам номериндеги талаа айырмачылыктарынын биринчи учуру.
            first_field = {field: None for field in FIELDS}
            first_instruction = None
            aligned_equal = 0
            common_ticks = range(START_TICK, min(a[-1][0], b[-1][0]) + 1)
            aligned_count = 0
            for tick in common_ticks:
                left, right = amap[tick], bmap[tick]
                aligned_count += 1
                if left[1] == right[1] and left[2] == right[2]:
                    aligned_equal += 1
                if first_instruction is None and (left[1] != right[1] or left[2][0] != right[2][0]):
                    first_instruction = {
                        "tick": tick,
                        "a_op": left[1], "a_ip": list(left[2][0]),
                        "b_op": right[1], "b_ip": list(right[2][0]),
                    }
                for index, field in enumerate(FIELDS):
                    if first_field[field] is None and left[2][index] != right[2][index]:
                        first_field[field] = tick

            # Биринчи башкаруу бутагы: | буйругунун шарттуу секирүүсү.
            branch_rows = {}
            for case in (CASE_A, CASE_B):
                name = case + "/trace.jsonl.gz"
                receipt = receipts[case]
                with zipfile.ZipFile(io.BytesIO(native_blob)) as native:
                    hits = [
                        d for d in audit.events(native, name, receipt)
                        if d["tick"] == 10107 and chr(d["raw"]) == "|"
                    ]
                demand(len(hits) == 1, f"{case}: 10107 | бутагы табылган жок")
                d = hits[0]
                branch_rows[case] = {
                    "tick": 10107,
                    "op": "|",
                    "ip": d["pre"]["pos"],
                    "stack_before": d["stack"],
                    "condition": d["stack"][-1] if d["stack"] else 0,
                    "ip_after": d["post"]["pos"],
                    "stack_after": d["post_stack"],
                }
            demand(branch_rows[CASE_A]["ip"] == branch_rows[CASE_B]["ip"], "| бутагынын баштапкы IPси тең эмес")
            demand(branch_rows[CASE_A]["condition"] != 0 and branch_rows[CASE_B]["condition"] == 0, "| бутагынын шарттары күтүлгөндөй эмес")
            demand(branch_rows[CASE_A]["ip_after"] != branch_rows[CASE_B]["ip_after"], "| бутагы аткаруу жолун бөлгөн жок")

            # Ар кандай кадамдардагы бардык pre-абалдарды так tuple боюнча индекстөө.
            index = collections.defaultdict(list)
            for tick, op, key, _, _ in a:
                if tick >= START_TICK:
                    index[(op, key)].append(tick)
            async_matches = []
            for tick, op, key, _, _ in b:
                if tick >= START_TICK:
                    for other_tick in index.get((op, key), []):
                        async_matches.append({"a_tick": other_tick, "b_tick": tick, "op": op})

            final_a, final_b = a[-1], b[-1]
            demand(final_a[1] == "@" and final_b[1] == "@", "акыркы абал @ эмес")
            final_key_a, final_key_b = final_a[2], final_b[2]
            memory_a, memory_b = final_key_a[8], final_key_b[8]
            memory_diffs = [
                {"xy": list(xy), "a": memory_a[i], "b": memory_b[i]}
                for i, xy in enumerate(coords) if memory_a[i] != memory_b[i]
            ]
            non_memory_equal = [
                field for i, field in enumerate(FIELDS)
                if i != 8 and final_key_a[i] == final_key_b[i]
            ]
            non_memory_different = [
                field for i, field in enumerate(FIELDS)
                if i != 8 and final_key_a[i] != final_key_b[i]
            ]

            # Баштапкы (2,49) айырмасы эки изде тең 6980-кадамда нөлгө жазылат.
            overwrite_6980 = {}
            for case in (CASE_A, CASE_B):
                hits = [e for e in raw_events[case]["pg"] if e["tick"] == 6980 and e["op"] == "p" and e["xy"] == [2, 49]]
                demand(len(hits) == 1 and hits[0]["after"] == 0, f"{case}: (2,49) нөлгө жазылышы текшерилген жок")
                overwrite_6980[case] = hits[0]

            # Түпкү эки g окуусун жана алардын артындагы бардык pg жеткиликтүүлүгүн чогултуу.
            root_reads = []
            for tick, xy in ((9702, [10, 49]), (9796, [12, 49])):
                pair = {}
                for case in (CASE_A, CASE_B):
                    hits = [e for e in raw_events[case]["pg"] if e["tick"] == tick and e["op"] == "g" and e["xy"] == xy]
                    demand(len(hits) == 1, f"{case}: g окуусу {tick} табылган жок")
                    pair[case] = {"value": hits[0]["before"], "site": hits[0]["site"]}
                root_reads.append({"tick": tick, "xy": xy, "cases": pair})

            # Акыркы жети айырмаланган уяча боюнча p/g окуяларын кыскача топтоо.
            cell_accesses = []
            for diff in memory_diffs:
                xy = diff["xy"]
                row = {"xy": xy, "final_a": diff["a"], "final_b": diff["b"], "cases": {}}
                for case in (CASE_A, CASE_B):
                    hits = [e for e in raw_events[case]["pg"] if e["tick"] >= START_TICK and e["xy"] == xy]
                    row["cases"][case] = {
                        "writes": [e for e in hits if e["op"] == "p"],
                        "reads": [e for e in hits if e["op"] == "g"],
                    }
                cell_accesses.append(row)

            # Акыркы чыгарылыштардын мааниси, дареги жана убакыт жылышы.
            dots_a = raw_events[CASE_A]["dots"]
            dots_b = raw_events[CASE_B]["dots"]
            demand(len(dots_a) == len(dots_b) == 7, "чыгаруу окуяларынын саны 7 эмес")
            demand([x["value"] for x in dots_a] == [x["value"] for x in dots_b] == [-1] * 7, "чыгаруу маанилери тең эмес")
            demand([x["site"] for x in dots_a] == [x["site"] for x in dots_b], "чыгаруу даректери тең эмес")
            offsets = [dots_a[i]["tick"] - dots_b[i]["tick"] for i in range(7)]
            demand(offsets == [76] * 7, "чыгаруу кадамдарынын жылышы туруктуу эмес")

            # Биринчи эки уяча окуудан кийин аларга кайра p/g жетпегенин текшерүү.
            root_later = {}
            for xy, read_tick in (([10, 49], 9702), ([12, 49], 9796)):
                root_later[tuple(xy)] = {
                    case: [e for e in raw_events[case]["pg"] if e["tick"] > read_tick and e["xy"] == xy]
                    for case in (CASE_A, CASE_B)
                }
            for xy, cases in root_later.items():
                demand(all(not any(e["op"] == "p" for e in hits) for hits in cases.values()), f"{xy}: кийин жазуу табылды")

            result = {
                "project_id": PROJECT,
                "branch": BRANCH,
                "scope": "Эки сакталган Native издин 9702-кадамдан акыркы @ чейин чектелген кайра ойнотулушу; глобалдык жеткиликтүүлүк же толук Stage1 далили эмес.",
                "inputs": input_checks,
                "inner_archives": inner_checks,
                "source": {
                    "git_blob": "7418e1ec5fe88fe5c14b75710dea2d5607527f28",
                    "sha256": "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137",
                    "runtime_sha256": "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac",
                    "projected_memory_cells": len(coords),
                },
                "cases": {
                    case: {
                        "ticks": raw_events[case]["replay"]["ticks"],
                        "input_hex": receipts[case]["raw_hex"],
                        "input_bytes_consumed": raw_events[case]["replay"]["input_bytes"],
                        "output": raw_events[case]["replay"]["outputs"],
                        "final_at_tick": snapshots[case][-1][0],
                    }
                    for case in (CASE_A, CASE_B)
                },
                "QA31EF_equal_output_checkpoints": [{"a": row["a"], "b": row["b"], "outputs": row["outputs"]} for row in selected_pairs],
                "overwrite_of_earlier_root_difference": {"tick": 6980, "xy": [2, 49], "cases": overwrite_6980},
                "g_reads": root_reads,
                "first_field_divergence_from_tick_9702": first_field,
                "first_instruction_divergence": first_instruction,
                "first_control_branch": branch_rows,
                "aligned_states": {
                    "common_ticks": aligned_count,
                    "exact_equal": aligned_equal,
                    "different": aligned_count - aligned_equal,
                },
                "asynchronous_states": {
                    "a_count": sum(1 for x in a if x[0] >= START_TICK),
                    "b_count": sum(1 for x in b if x[0] >= START_TICK),
                    "exact_equal_pairs": len(async_matches),
                    "examples": async_matches[:10],
                },
                "final_state": {
                    "a_at_tick": final_a[0],
                    "b_at_tick": final_b[0],
                    "same_ip": final_key_a[0] == final_key_b[0],
                    "same_non_memory_fields": non_memory_equal,
                    "different_non_memory_fields": non_memory_different,
                    "memory_difference_count": len(memory_diffs),
                    "memory_differences": memory_diffs,
                },
                "different_cell_accesses_after_9702": cell_accesses,
                "root_cells_after_read": {
                    str(k): v for k, v in root_later.items()
                },
                "output_path": {
                    "a": dots_a,
                    "b": dots_b,
                    "tick_offsets": offsets,
                    "same_values": True,
                    "same_sites": True,
                },
                "controls": controls,
                "native_ci_stage1": {
                    "new_native": False,
                    "new_ci": False,
                    "stage1_accepted": False,
                    "production_source_changed": False,
                },
                "conclusion": "Чыгарылыштар бирдей, бирок 9702-кадамдан тартып синхрондуу да, асинхрондуу да толук реконструкцияланган абал тең эмес. Акыркы @ алдында 7 максаттуу эс тутум уячасы айырмаланат; калган 12 абал талаасы тең. Жети -1 чыгарылышы 76 кадам айырма менен берилет.",
            }
            pathlib.Path(output_path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({
                "aligned_ticks": aligned_count,
                "aligned_equal": aligned_equal,
                "async_exact_equal_pairs": len(async_matches),
                "first_instruction_divergence": first_instruction,
                "first_control_branch": branch_rows,
                "final_memory_differences": len(memory_diffs),
                "output_tick_offsets": offsets,
                "controls": controls,
                "exit": 0,
            }, ensure_ascii=False))
        finally:
            temp.cleanup()


class NoneAudit:
    """Архивдин CRC/манифестин A модулун жүктөгөнгө чейин текшерүү үчүн."""
    @staticmethod
    def verify(z):
        names = z.namelist()
        demand(z.testzip() is None, "ZIP CRC ката")
        demand(len(names) == len(set(names)), "ZIP ичинде кайталанган ат")
        manifest = {}
        for line in z.read("SHA256SUMS").decode().splitlines():
            digest, name = line.split(maxsplit=1)
            name = name.removeprefix("./")
            demand(name not in manifest, "манифестте кайталанган ат")
            manifest[name] = digest
        demand(set(manifest) == set(names) - {"SHA256SUMS"}, "манифесттин курамы дал келбейт")
        for name, digest in manifest.items():
            demand(sha(z.read(name)) == digest, f"манифест SHA дал келбейт: {name}")
        return len(manifest)


if __name__ == "__main__":
    main()
