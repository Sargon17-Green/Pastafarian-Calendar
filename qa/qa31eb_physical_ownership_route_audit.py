#!/usr/bin/env python3
"""Befunge-98 кыргызча бутагы үчүн QA31EB көз карандысыз аудити.

Бекитилген QA31DH архивин окуйт, ички архивдерди, манифесттерди жана
издердин квитанцияларын текшерет; андан соң p->g->x чынжырын жана үч x
кирүү маршрутун өз алдынча текшерет. Native иштетүүсү жүргүзүлбөйт.
"""
import argparse
import collections
import copy
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
BRANCH = "qa-befunge98-stage1-order-isolation-20261008"
QA31DH_SHA256 = "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e"
SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
SOURCE_SHA256 = "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"
RUNTIME_SHA256 = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
NESTED = {
    "15925764543": "a368fff5c1d7bde7db5d9f9ccf860223cebe5649cc425fe90c181f7ce3dda3e2",
    "15929599297": "b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f",
}
CELL = (1490, 1600)
X_SITES = {(943, 1331), (1027, 1334), (1471, 100)}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse_manifest(z):
    names = set(z.namelist())
    assert "SHA256SUMS" in names
    manifest = {}
    for line in z.read("SHA256SUMS").decode("utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        name = name.strip().removeprefix("./")
        manifest[name] = digest
    assert set(manifest) == names - {"SHA256SUMS"}
    for name, digest in manifest.items():
        assert sha(z.read(name)) == digest, ("Манифесттеги SHA256 мааниси дал келбейт", name)
    return len(manifest)

def open_verified_zip(data, expected_sha=None):
    if expected_sha is not None:
        assert sha(data) == expected_sha, ("Архивдин SHA256 мааниси дал келбейт", sha(data), expected_sha)
    z = zipfile.ZipFile(io.BytesIO(data))
    assert z.testzip() is None
    manifest_count = parse_manifest(z)
    return z, manifest_count

def load_trace(z, trace_name):
    case = trace_name.split("/", 1)[0]
    receipt_name = case + "/candidate_receipt.json"
    receipt = json.loads(z.read(receipt_name))
    trace_bytes = z.read(trace_name)
    assert sha(trace_bytes) == receipt["trace_sha256"], case
    assert receipt["project_id"] == PROJECT
    assert receipt["branch"] == BRANCH
    assert receipt["source_git_blob"] == SOURCE_BLOB
    assert receipt["source_sha256"] == SOURCE_SHA256
    assert receipt["runtime_sha256"] == RUNTIME_SHA256
    assert receipt["stage1_accepted"] is False
    with gzip.GzipFile(fileobj=io.BytesIO(trace_bytes)) as f:
        events = [json.loads(line) for line in f]
    assert len(events) == receipt["ticks"], (case, len(events), receipt["ticks"])
    assert all(e["tick"] == i + 1 for i, e in enumerate(events)), case
    return case, receipt, events, len(trace_bytes)

def op(e):
    return chr(e["raw"])

def site(e):
    return tuple(e["pre"]["pos"])

def find_indices(events, predicate):
    return [i for i, e in enumerate(events) if predicate(e)]

def verify_target_chain(case, events, source_initial):
    xidxs = find_indices(events, lambda e: op(e) == "x" and site(e) == (1027, 1334))
    assert len(xidxs) == 1, (case, "Максаттуу x окуяларынын саны", len(xidxs))
    xi = xidxs[0]
    x = events[xi]

    physical = []
    for i, e in enumerate(events):
        if op(e) in ("p", "g") and e.get("pg") and tuple(e["pg"]["xy"]) == CELL:
            physical.append((i, e))
    assert len(physical) == 2, (case, "Физикалык окуялардын саны", len(physical))
    pi, p = next((i, e) for i, e in physical if op(e) == "p")
    gi, g = next((i, e) for i, e in physical if op(e) == "g")
    assert pi < gi < xi
    assert site(p) == (986, 1334)
    assert site(g) == (1015, 1334)
    assert site(x) == (1027, 1334)
    assert g["tick"] - p["tick"] == 29
    assert x["tick"] - g["tick"] == 12

    # Булак проекциясында бул уяча башында бош (боштук=32) деп көрсөтүлгөн.
    assert CELL in source_initial
    assert p["pg"] == {"after": 12, "before": 32, "value": 12, "xy": [1490, 1600]}
    assert p["stack"][-3:] == [12, 1490, 1600]
    assert g["pg"]["before"] == 12 and g["pg"]["after"] == 12
    assert g["pg"]["value"] is None
    assert g["stack"][-2:] == [1490, 1600]
    assert g["post_stack"][-1] == 12

    # Жазылган 12 мааниси (958,1325) дарегиндеги c (он алтылык 12) литералынан чыкканын текшерүү.
    # p аны колдонгонго чейин ошол стек уячасында өзгөрбөй турганын текшерүү.
    cidxs = find_indices(events, lambda e: op(e) == "c" and site(e) == (958, 1325))
    cidxs = [i for i in cidxs if i < pi and events[i]["post_stack"][-1] == 12]
    assert len(cidxs) == 1, (case, "c литералынын булагы", cidxs)
    ci = cidxs[0]
    assert events[ci]["post_stack"][4] == 12
    for e in events[ci + 1:pi]:
        assert len(e["stack"]) > 4 and e["stack"][4] == 12, (case, "p буйругуна чейин жазуучу маани жоголду", e["tick"])
        assert len(e["post_stack"]) > 4 and e["post_stack"][4] == 12, (case, "p буйругуна чейин жазуучу маани өзгөрдү", e["tick"])

    # V маанисин жана x векторун издин чийки стек сүрөттөрүнөн кайра эсептөө.
    expected_ops = ["+", "6", "a", "*", "5", "+", "+", "0", "\\", "-", "1", "x"]
    actual_ops = [op(e) for e in events[gi + 1:xi + 1]]
    assert actual_ops == expected_ops, (case, actual_ops)
    after = [e["post_stack"] for e in events[gi + 1:xi]]
    # U = g окуган 12; V = 6*10+5 = 65; U+V=77; 0-77=-77; y=1.
    assert events[gi + 1]["post_stack"][-1] == 12
    assert events[gi + 6]["post_stack"][-1] == 65
    assert events[gi + 7]["post_stack"][-1] == 77
    assert events[gi + 9]["post_stack"][-2:] == [0, 77]
    assert events[gi + 10]["post_stack"][-1] == -77
    assert events[gi + 11]["post_stack"][-1] == 1
    assert x["stack"][-2:] == [-77, 1]
    assert x["post"]["delta"] == [-77, 1]

    return {
        "case": case,
        "p_tick": p["tick"], "p_site": list(site(p)), "write_xy": list(CELL),
        "write_before": p["pg"]["before"], "W_written": p["pg"]["value"],
        "g_tick": g["tick"], "g_site": list(site(g)),
        "g_before": g["pg"]["before"], "U_read": g["post_stack"][-1],
        "x_tick": x["tick"], "x_site": list(site(x)),
        "V": 65, "formula": "x=(-(U+V),1)",
        "delta": list(x["post"]["delta"]),
        "writer_literal_site": [958, 1325],
        "intervening_writes_to_cell": 0,
        "physical_events_to_cell": 2,
    }

def verify_route_943(events):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == (943, 1331))
    assert len(idxs) == 1
    i = idxs[0]
    x = events[i]
    assert x["pre"]["delta"] == [-1, 0]
    assert x["stack"][-2:] == [8, 6]
    assert x["post"]["delta"] == [8, 6]
    assert events[i + 1]["pre"]["pos"] == [951, 1337] and op(events[i + 1]) == "^"
    assert events[i + 1]["post"]["delta"] == [0, -1]
    assert events[i + 2]["pre"]["pos"] == [951, 1336] and op(events[i + 2]) == "]"
    assert events[i + 2]["post"]["delta"] == [1, 0]
    gate = next(e for e in events[max(0, i - 8):i] if site(e) == (951, 1331) and op(e) == "_")
    assert gate["stack"][-1] == 1 and gate["post"]["delta"] == [-1, 0]
    x2 = next(e for e in events[i + 1:i + 40] if op(e) == "x" and site(e) == (964, 1336))
    assert x2["post"]["delta"] == [-14, -1]
    x3 = next(e for e in events[i + 1:i + 40] if op(e) == "x" and site(e) == (950, 1335))
    assert x3["post"]["delta"] == [-1, 0]
    return {"site":[943,1331],"counted":1,"delta":[8,6],"next":[951,1337],
            "conditional_gate":"_(951,1331), value=1 -> left",
            "route":"^ -> ] -> x(964,1336) [-14,-1] -> x(950,1335) [-1,0]"}

def verify_route_1027(events):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == (1027, 1334))
    assert len(idxs) == 1
    i = idxs[0]
    x = events[i]
    assert x["post"]["delta"] == [-77, 1]
    upstream = [j for j, e in enumerate(events[:i]) if op(e) == "x" and site(e) == (958, 1321)]
    assert len(upstream) == 1
    u = events[upstream[0]]
    assert u["post"]["delta"] == [1, 13]
    assert events[upstream[0] + 1]["pre"]["pos"] == [959, 1334] and op(events[upstream[0] + 1]) == ">"
    assert events[i + 1]["pre"]["pos"] == [950, 1335] and op(events[i + 1]) == "x"
    assert events[i + 1]["post"]["delta"] == [-1, 0]
    x2 = next(e for e in events[i + 1:i + 50] if op(e) == "x" and site(e) == (920, 1335))
    assert x2["post"]["delta"] == [-820, -950]
    return {"site":[1027,1334],"counted":1,"delta":[-77,1],"next":[950,1335],
            "route":"x(950,1335) [-1,0] -> x(920,1335) [-820,-950]"}

def verify_route_1471(events):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == (1471, 100))
    assert len(idxs) == 1
    i = idxs[0]
    x = events[i]
    upstream = [j for j, e in enumerate(events[:i]) if op(e) == "x" and site(e) == (1483, 101)]
    assert len(upstream) == 1
    u = events[upstream[0]]
    assert u["post"]["delta"] == [-12, -1]
    assert events[upstream[0] + 1]["pre"]["pos"] == [1471, 100]
    assert x["pre"]["delta"] == [-12, -1]
    assert x["stack"][-2:] == [-41, 1235]
    assert x["post"]["delta"] == [-41, 1235]
    assert events[i + 1]["pre"]["pos"] == [1430, 1335] and op(events[i + 1]) == "^"
    assert events[i + 1]["post"]["delta"] == [0, -1]
    x2 = next(e for e in events[i + 1:i + 100] if op(e) == "x" and site(e) == (1430, 1293))
    assert x2["post"]["delta"] == [-760, -718]
    assert events[events.index(x2) + 1]["pre"]["pos"] == [670, 575]
    lt = next(e for e in events[events.index(x2) + 1:events.index(x2) + 5] if op(e) == "<")
    assert lt["post"]["delta"] == [-1, 0]
    return {"site":[1471,100],"counted":1,"delta":[-41,1235],"next":[1430,1335],
            "route":"^ -> x(1430,1293) [-760,-718] -> (670,575) -> < [-1,0]"}

def state_snapshot(events, site_xy):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == site_xy)
    assert len(idxs) == 1, (site_xy, len(idxs))
    i = idxs[0]
    e = events[i]
    writes = {}
    frames = []
    reads = []
    for d in events[:i + 1]:
        c = op(d)
        if c == "p" and d.get("pg"):
            writes[tuple(d["pg"]["xy"])] = d["pg"]["value"]
        elif c == "{":
            frames.append(d["tick"])
        elif c == "}":
            assert frames
            frames.pop()
        elif c == "~":
            reads.append({"tick":d["tick"],"pushed":len(d["post_stack"])>len(d["stack"])})
    return {
        "tick":e["tick"],"pre":e["pre"],"stack":e["stack"],
        "post":e["post"],"post_stack":e["post_stack"],
        "write_map":writes,"soss_depth":len(frames),
        "stdin_read_count":len(reads),
        "stdin_at_eof":bool(reads) and reads[-1]["pushed"] is False,
    }

def compare_states(events_a, events_b, source_initial, checkpoint):
    a = state_snapshot(events_a, checkpoint)
    b = state_snapshot(events_b, checkpoint)
    local_fields = ("post", "post_stack", "soss_depth", "stdin_at_eof")
    local_equal = all(a[k] == b[k] for k in local_fields)
    coords = set(a["write_map"]) | set(b["write_map"])
    proven_diffs = []
    for xy in sorted(coords):
        av = a["write_map"].get(xy)
        bv = b["write_map"].get(xy)
        if av is not None and bv is not None:
            if av != bv:
                proven_diffs.append({"xy":list(xy),"a":av,"b":bv})
        elif xy in source_initial:
            if av is None:
                av = 32
            if bv is None:
                bv = 32
            if av != bv:
                proven_diffs.append({"xy":list(xy),"a":av,"b":bv})
    return {
        "checkpoint":list(checkpoint),
        "case_a":"complete_lf",
        "case_b":"epoch_forward_one",
        "post_instruction_state_equal":local_equal,
        "post_state_a":{k:a[k] for k in ("post","post_stack","soss_depth","stdin_read_count","stdin_at_eof")},
        "post_state_b":{k:b[k] for k in ("post","post_stack","soss_depth","stdin_read_count","stdin_at_eof")},
        "proven_memory_differences":proven_diffs,
        "proven_memory_difference_count":len(proven_diffs),
        "full_state_equal":local_equal and not proven_diffs,
    }


def negative_controls(events, source_initial):
    def mutate_and_reject(label, mutate):
        trial = copy.deepcopy(events)
        mutate(trial)
        try:
            verify_target_chain("negative-control-" + label, trial, source_initial)
        except (AssertionError, StopIteration, KeyError):
            return label
        raise AssertionError("Өзгөртүлгөн далил жаңылыш кабыл алынды: " + label)

    def find_one(ev, predicate):
        return next(i for i, e in enumerate(ev) if predicate(e))

    tests = []
    tests.append(mutate_and_reject("writer_value", lambda ev: ev[find_one(ev, lambda e: op(e)=="p" and tuple(e["pg"]["xy"])==CELL)]["pg"].update(value=13)))
    tests.append(mutate_and_reject("reader_before", lambda ev: ev[find_one(ev, lambda e: op(e)=="g" and tuple(e["pg"]["xy"])==CELL)]["pg"].update(before=13)))
    def add_intervening_writer(ev):
        pi = find_one(ev, lambda e: op(e)=="p" and tuple(e["pg"]["xy"])==CELL)
        fake = copy.deepcopy(ev[pi])
        fake["tick"] += 1
        ev.append(fake)
    tests.append(mutate_and_reject("duplicate_writer", add_intervening_writer))
    tests.append(mutate_and_reject("x_vector", lambda ev: ev[find_one(ev, lambda e: op(e)=="x" and site(e)==(1027,1334))]["post"]["delta"].__setitem__(0,-76)))
    def remove_reader(ev):
        gi = find_one(ev, lambda e: op(e)=="g" and tuple(e["pg"]["xy"])==CELL)
        ev.pop(gi)
    tests.append(mutate_and_reject("missing_reader", remove_reader))
    return {"rejected":len(tests),"total":len(tests),"tests":tests}


def exact_snapshot(events, site_xy, source_initial):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == site_xy)
    assert len(idxs) == 1, (site_xy, len(idxs))
    i = idxs[0]
    e = events[i]
    memory = {xy: 32 for xy in source_initial}
    frames = []
    reads = []
    for d in events[:i + 1]:
        c = op(d)
        if c == "p" and d.get("pg"):
            memory[tuple(d["pg"]["xy"])] = d["pg"]["value"]
        elif c == "{":
            frames.append(d["tick"])
        elif c == "}":
            assert frames
            frames.pop()
        elif c == "~":
            reads.append(len(d["post_stack"]) > len(d["stack"]))
    local = (
        tuple(e["post"]["pos"]), tuple(e["post"]["delta"]), tuple(e["post"]["offset"]),
        e["post"]["invert"], e["post"]["queue"], e["post"]["string"],
        tuple(e["post_stack"]), len(frames), bool(reads) and not reads[-1]
    )
    first_access = {}
    for d in events[i + 1:]:
        c = op(d)
        if c in ("p", "g") and d.get("pg"):
            xy = tuple(d["pg"]["xy"])
            if xy in source_initial and xy not in first_access:
                first_access[xy] = {"op":c,"tick":d["tick"],"site":tuple(d["pre"]["pos"]),
                                    "value":d["pg"]["value"] if c == "p" else d["pg"]["before"]}
    return {"local": local, "memory": tuple(sorted(memory.items())),
            "first_access": first_access}

def pairwise_liveness_search(case_snapshots, route_a, route_b, checkpoint):
    pairs = []
    live_pairs = 0
    dead_only_pairs = []
    live_cells_total = 0
    for ca in route_a:
        for cb in route_b:
            sa = case_snapshots[ca].get(checkpoint)
            sb = case_snapshots[cb].get(checkpoint)
            if sa is None or sb is None:
                continue
            ma, mb = dict(sa["memory"]), dict(sb["memory"])
            diffs = [xy for xy in ma if ma[xy] != mb[xy]]
            live = []
            untouched = []
            for xy in diffs:
                aa = sa["first_access"].get(xy)
                bb = sb["first_access"].get(xy)
                if (aa and aa["op"] == "g") or (bb and bb["op"] == "g"):
                    live.append(xy)
                elif aa is None and bb is None:
                    untouched.append(xy)
            pairs.append((ca, cb))
            live_cells_total += len(live)
            if live:
                live_pairs += 1
            else:
                dead_only_pairs.append({"case_a":ca,"case_b":cb,
                                        "differing_cells":len(diffs),
                                        "cells_never_accessed_again":[list(xy) for xy in diffs if xy in untouched]})
    return {"checkpoint":list(checkpoint),"pairs":len(pairs),
            "pairs_with_at_least_one_future_read_before_overwrite":live_pairs,
            "pairs_with_only_unread_differences":len(dead_only_pairs),
            "dead_only_pairs":dead_only_pairs,
            "total_live_differing_cells_across_pairs":live_cells_total}

def pairwise_full_state_search(case_snapshots, route_a, route_b, checkpoint):
    pairs = []
    local_equal = 0
    memory_equal = 0
    full_equal = 0
    for ca in route_a:
        for cb in route_b:
            sa = case_snapshots[ca].get(checkpoint)
            sb = case_snapshots[cb].get(checkpoint)
            if sa is None or sb is None:
                continue
            pairs.append((ca, cb))
            le = sa["local"] == sb["local"]
            me = sa["memory"] == sb["memory"]
            local_equal += int(le)
            memory_equal += int(me)
            full_equal += int(le and me)
    return {"checkpoint":list(checkpoint),"pairs":len(pairs),
            "local_state_equal_pairs":local_equal,
            "memory_equal_pairs":memory_equal,
            "full_state_equal_pairs":full_equal}


def all_pairwise_full_state_search(case_snapshots, checkpoint):
    cases = sorted(c for c, s in case_snapshots.items() if checkpoint in s)
    local_equal = 0
    memory_equal = 0
    full_equal = 0
    pair_count = 0
    for i, ca in enumerate(cases):
        for cb in cases[i + 1:]:
            sa = case_snapshots[ca][checkpoint]
            sb = case_snapshots[cb][checkpoint]
            le = sa["local"] == sb["local"]
            me = sa["memory"] == sb["memory"]
            pair_count += 1
            local_equal += int(le)
            memory_equal += int(me)
            full_equal += int(le and me)
    return {"checkpoint":list(checkpoint),"cases":len(cases),"pairs":pair_count,
            "local_state_equal_pairs":local_equal,
            "memory_equal_pairs":memory_equal,
            "full_state_equal_pairs":full_equal}

def normalized_suffix(events, site_xy):
    idxs = find_indices(events, lambda e: op(e) == "x" and site(e) == site_xy)
    assert len(idxs) == 1
    suffix = events[idxs[0] + 1:]
    signature = [{k:v for k,v in e.items() if k != "tick"} for e in suffix]
    outputs = [e["stack"][-1] for e in suffix if op(e) == "." and e.get("stack")]
    return signature, outputs, (op(suffix[-1]) if suffix else None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("qa31dh_zip", type=Path)
    ap.add_argument("--output", type=Path, default=Path("qa31eb_result.json"))
    args = ap.parse_args()

    outer_bytes = args.qa31dh_zip.read_bytes()
    assert sha(outer_bytes) == QA31DH_SHA256
    outer, outer_manifest = open_verified_zip(outer_bytes, QA31DH_SHA256)
    projection = json.loads(outer.read("source_projection.json"))
    assert projection["blob"] == SOURCE_BLOB and projection["sha256"] == SOURCE_SHA256
    source_initial = {tuple(map(int, item.split(","))) for item in projection["initial"].split()}
    assert CELL in source_initial and projection["initial_value"] == 32

    summaries = []
    all_x_counts = collections.Counter()
    representative = {}
    case_snapshots = {}
    route943_cases = set()
    route1027_cases = set()
    all_write_targets = set()
    total_ticks = 0
    trace_count = 0
    inner_manifest_counts = {}
    for artifact_id, expected_sha in NESTED.items():
        nested_bytes = outer.read("github-actions-artifact-" + artifact_id + ".zip")
        nested, manifest_count = open_verified_zip(nested_bytes, expected_sha)
        inner_manifest_counts[artifact_id] = manifest_count
        for trace_name in sorted(n for n in nested.namelist() if n.endswith("/trace.jsonl.gz")):
            case, receipt, events, compressed_size = load_trace(nested, trace_name)
            trace_count += 1
            total_ticks += len(events)
            for e in events:
                if op(e) == "x" and site(e) in X_SITES:
                    all_x_counts[site(e)] += 1
                if op(e) == "p" and e.get("pg"):
                    all_write_targets.add(tuple(e["pg"]["xy"]))
            case_snapshots[case] = {}
            for checkpoint in ((950, 1335), (1471, 100), (1430, 1293)):
                if any(op(e) == "x" and site(e) == checkpoint for e in events):
                    case_snapshots[case][checkpoint] = exact_snapshot(events, checkpoint, source_initial)
            if any(op(e) == "x" and site(e) == (1027, 1334) for e in events):
                route1027_cases.add(case)
                summaries.append(verify_target_chain(case, events, source_initial))
                verify_route_1027(events)
            if any(op(e) == "x" and site(e) == (943, 1331) for e in events):
                route943_cases.add(case)
                verify_route_943(events)
            if any(op(e) == "x" and site(e) == (1471, 100) for e in events):
                verify_route_1471(events)
            if case in ("complete_lf", "epoch_forward_one", "invalid_zero_sign", "invalid_target_zero_sign"):
                representative[case] = events

    assert trace_count == 20 and total_ticks == 738071
    assert len(summaries) == 11
    assert len(all_write_targets) == 41 and all_write_targets <= source_initial
    assert all_x_counts[(943, 1331)] == 7
    assert all_x_counts[(1027, 1334)] == 11
    assert all_x_counts[(1471, 100)] == 18

    # Эки альтернативдүү кирүү маршруту бириккен биринчи чекит.
    state_950 = compare_states(representative["complete_lf"], representative["epoch_forward_one"], source_initial, (950, 1335))
    # Жалпы уландыдан кийинки x кирүү чекити.
    state_1471 = compare_states(representative["complete_lf"], representative["epoch_forward_one"], source_initial, (1471, 100))
    # Кийинки жалпы x чекитинде жергиликтүү абал бирдей, бирок глобалдык абал бирдей эмес.
    state_1430 = compare_states(representative["complete_lf"], representative["epoch_forward_one"], source_initial, (1430, 1293))
    controls = negative_controls(representative["epoch_forward_one"], source_initial)
    assert controls["rejected"] == 5
    route_a = sorted(route943_cases)
    route_b = sorted(route1027_cases)
    assert len(route_a) == 7 and len(route_b) == 11 and not (set(route_a) & set(route_b))
    checkpoints = ((950, 1335), (1471, 100), (1430, 1293))
    pairwise = [pairwise_full_state_search(case_snapshots, route_a, route_b, cp)
                for cp in checkpoints]
    all18_pairwise = [all_pairwise_full_state_search(case_snapshots, cp) for cp in checkpoints]
    liveness = pairwise_liveness_search(case_snapshots, route_a, route_b, (1471, 100))
    dead_a = case_snapshots["invalid_zero_sign"][(1471, 100)]
    dead_b = case_snapshots["invalid_target_zero_sign"][(1471, 100)]
    dead_mem_a, dead_mem_b = dict(dead_a["memory"]), dict(dead_b["memory"])
    dead_cells = [{"xy":list(xy),"a":dead_mem_a[xy],"b":dead_mem_b[xy]}
                  for xy in sorted(dead_mem_a) if dead_mem_a[xy] != dead_mem_b[xy]]
    assert len(dead_cells) == 7
    assert all(xy not in dead_a["first_access"] and xy not in dead_b["first_access"]
               for xy in [tuple(x["xy"]) for x in dead_cells])
    suffix_a, outputs_a, final_a = normalized_suffix(representative["invalid_zero_sign"], (1471, 100))
    suffix_b, outputs_b, final_b = normalized_suffix(representative["invalid_target_zero_sign"], (1471, 100))
    dead_suffix = {"case_a":"invalid_zero_sign","case_b":"invalid_target_zero_sign",
                   "different_memory_cells":dead_cells,
                   "all_7_cells_never_accessed_again":True,
                   "suffix_events_a":len(suffix_a),"suffix_events_b":len(suffix_b),
                   "suffix_identical_ignoring_tick":suffix_a == suffix_b,
                   "outputs_a":outputs_a,"outputs_b":outputs_b,
                   "final_opcode_a":final_a,"final_opcode_b":final_b,
                   "full_state_equal":False}
    assert all(x["pairs"] == 77 and x["full_state_equal_pairs"] == 0 for x in pairwise)
    assert all(x["pairs"] == 153 and x["memory_equal_pairs"] == 0 and x["full_state_equal_pairs"] == 0
               for x in all18_pairwise)
    assert dead_suffix["suffix_events_a"] == 506 and dead_suffix["suffix_events_b"] == 506
    assert dead_suffix["suffix_identical_ignoring_tick"] and outputs_a == outputs_b == [-1] * 7
    assert final_a == final_b == "@"
    assert liveness["pairs"] == 77 and liveness["pairs_with_at_least_one_future_read_before_overwrite"] == 76
    assert liveness["pairs_with_only_unread_differences"] == 1
    assert state_950["post_instruction_state_equal"] and not state_950["full_state_equal"]
    assert state_1471["post_instruction_state_equal"] and not state_1471["full_state_equal"]
    assert state_1430["post_instruction_state_equal"] and not state_1430["full_state_equal"]
    assert any(x["xy"] == [1490,1600] and x["a"] == 32 and x["b"] == 12 for x in state_950["proven_memory_differences"])

    result = {
        "project_id":PROJECT,"branch":BRANCH,
        "input_archive":{"name":args.qa31dh_zip.name,"bytes":len(outer_bytes),"sha256":sha(outer_bytes),
                         "outer_manifest_entries":outer_manifest,"nested_manifest_entries":inner_manifest_counts},
        "source":{"git_blob":SOURCE_BLOB,"sha256":SOURCE_SHA256,
                  "runtime_sha256":RUNTIME_SHA256,
                  "initial_blank_cell":[1490,1600],"initial_value":32},
        "corpus":{"traces":trace_count,"ticks":total_ticks},
        "physical_chain":{"count":len(summaries),"cases":[s["case"] for s in summaries],
                          "all_11_verified":True,"writer_value_W":12,"reader_value_U":12,
                          "constant_V":65,"formula":"x=(-(U+V),1)","result_delta":[-77,1],
                          "chains":summaries},
        "route_counts":{"943,1331":all_x_counts[(943,1331)],
                        "1027,1334":all_x_counts[(1027,1334)],
                        "1471,100":all_x_counts[(1471,100)]},
        "route_interpretation":{
            "943,1331":{"delta":[8,6],"destination":[951,1337],
                        "gate":"_(951,1331) дарегинде 1 мааниси солго бурууну тандайт",
                        "followup":"^, андан кийин ], андан соң x(964,1336) [-14,-1], кийин x(950,1335) [-1,0]"},
            "1027,1334":{"upstream":"x(958,1321) [1,13] -> >(959,1334) аркылуу кирет",
                         "delta":[-77,1],"destination":[950,1335],
                         "followup":"x(950,1335) [-1,0], андан соң x(920,1335) [-820,-950]"},
            "1471,100":{"upstream":"x(1483,101) [-12,-1] аркылуу (1471,100) чекитине келет",
                        "delta":[-41,1235],"destination":[1430,1335],
                        "followup":"^, андан соң x(1430,1293) [-760,-718], кийин (670,575) жана < [-1,0]"}
        },
        "full_state_comparison":{
            "complete_lf_vs_epoch_forward_one":{"at_950_1335":state_950,
                "at_1471_100":state_1471,"at_1430_1293":state_1430,
                "native_candidate":False,
                "reason":"Бириккен чекитте IP/стек абалы жергиликтүү деңгээлде дал келет, бирок FungeSpace айырмаланат: биринчи биригүүдө (1490,1600) complete_lf үчүн 32, epoch_forward_one үчүн 12."}
        },
        "negative_controls":controls,
        "cross_route_full_state_search":{"route_943_cases":route_a,"route_1027_cases":route_b,
                                         "results":pairwise,"all_77_pairs_checked_at_each_checkpoint":True,
                                         "all_18_trace_pairs":all18_pairwise,
                                         "memory_difference_liveness_at_1471_100":liveness,
                                         "dead_memory_pair_suffix":dead_suffix,
                                         "dynamic_write_targets":len(all_write_targets),
                                         "all_dynamic_targets_covered_by_source_projection":True},
        "decision":{"qa31eb_offline_audit":"PASS",
                    "stage1":"NOT_ACCEPTED",
                    "native_run":"NOT_RUN",
                    "reason":"Салыштырылган шарттуу кирүү маршруттарында толук абалы дароо тең келген талапкер табылган жок."}
    }
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "traces":trace_count,"ticks":total_ticks,"target_chains":len(summaries),
        "x_counts":{str(k):v for k,v in all_x_counts.items()},
        "memory_diffs":{"x950":state_950["proven_memory_difference_count"],
                        "x1471":state_1471["proven_memory_difference_count"],
                        "x1430":state_1430["proven_memory_difference_count"]},
        "native_candidate":False,"result":str(args.output)
    },ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()