#!/usr/bin/env python3
"""QA31EO: сакталган Native издериндеги түзүлгөн опкоддон кийинки суффиксти көз карандысыз кайра ойнотуу."""

from __future__ import annotations

import collections
import copy
import gzip
import hashlib
import io
import json
import pathlib
import resource
import sys
import time
import zipfile

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
BRANCH = "qa-befunge98-stage1-order-isolation-20261008"
SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
SOURCE_SHA256 = "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"
RUNTIME_SHA256 = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
OUTER_SHA256 = "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e"
INNER_NAME = "github-actions-artifact-15929599297.zip"
INNER_SHA256 = "b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f"
AUDIT_HEAD = "198e9d82bb1efa689b5d7e649add4393890e2ba6"
P_CELL = [1500, 1860]
EXPECTED_SUFFIX_ROWS = {118: 155, 62: 31}
EXPECTED_TERMINAL = {
    118: {"pos": [1500, 2014], "delta": [0, 1]},
    62: {"pos": [1530, 1860], "delta": [1, 0]},
}

class AuditError(Exception):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AuditError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_manifest(zf: zipfile.ZipFile, expected_count: int, label: str) -> int:
    names = zf.namelist()
    require(len(names) == len(set(names)), f"{label}: ZIP ичинде кайталанган ат бар")
    require(zf.testzip() is None, f"{label}: ZIP CRC катасы")
    require("SHA256SUMS" in names, f"{label}: SHA256SUMS жок")
    seen: dict[str, str] = {}
    for line in zf.read("SHA256SUMS").decode("utf-8").splitlines():
        parts = line.strip().split(None, 1)
        require(len(parts) == 2, f"{label}: SHA256SUMS сабы туура эмес")
        digest, name = parts
        if name.startswith("./"):
            name = name[2:]
        require(name not in seen, f"{label}: манифестте кайталанган жол {name}")
        require(name in names, f"{label}: манифесттеги файл жок {name}")
        require(sha256(zf.read(name)) == digest, f"{label}: SHA256 дал келбейт {name}")
        seen[name] = digest
    require(set(seen) == set(names) - {"SHA256SUMS"},
            f"{label}: манифест ZIP мазмунун толук камтыбайт")
    require(len(seen) == expected_count,
            f"{label}: манифест саптары {len(seen)} эмес, {expected_count} болушу керек")
    return len(seen)


def read_trace_suffix(trace_bytes: bytes, case: str, receipt: dict) -> tuple[list[dict], int, int, int]:
    """Издин бүт trace'ин эс тутумга жыйнабай, максаттуу fetch'тен тартып гана сактайт."""
    require(sha256(trace_bytes) == receipt["trace_sha256"],
            f"{case}: trace SHA256 дал келбейт")
    ticks = 0
    p_writes = 0
    p_write_tick = None
    p_write_pg = None
    fetch_count = 0
    suffix: list[dict] = []

    with gzip.GzipFile(fileobj=io.BytesIO(trace_bytes), mode="rb") as stream:
        for line_number, line in enumerate(stream, 1):
            event = json.loads(line.decode("utf-8"))
            ticks += 1
            require(event.get("tick") == line_number,
                    f"{case}: tick үзгүлтүгү {line_number}")

            pg = event.get("pg")
            if event.get("raw") == ord("p") and pg is not None and pg.get("xy") == P_CELL:
                p_writes += 1
                if p_write_tick is None:
                    p_write_tick = event["tick"]
                    p_write_pg = copy.deepcopy(pg)

            if p_write_tick is not None and event["tick"] > p_write_tick:
                if event.get("pre", {}).get("pos") == P_CELL:
                    fetch_count += 1
                    if fetch_count == 1:
                        suffix.append(event)
                    elif suffix:
                        suffix.append(event)
                elif suffix:
                    suffix.append(event)

    require(ticks == receipt["ticks"], f"{case}: trace саптары receipt ticks менен дал келбейт")
    require(p_writes == 1 and p_write_tick is not None and p_write_pg is not None,
            f"{case}: максаттуу p жазуусу бирөө эмес")
    require(fetch_count == 1 and bool(suffix),
            f"{case}: p жазуусунан кийинки максаттуу fetch саны 1 эмес")
    value = p_write_pg.get("after")
    require(p_write_pg.get("before") == 32 and value in (62, 118)
            and p_write_pg.get("value") == value,
            f"{case}: түзүлгөн опкоддун p receipt'и туура эмес")
    fetch_event = suffix[0]
    require(fetch_event["raw"] == value, f"{case}: биринчи fetch жазылган опкодду окуган жок")
    require(fetch_event["tick"] - p_write_tick == 28,
            f"{case}: p жазуусунан fetchке чейинки айырма 28 эмес")
    require(fetch_event["pre"]["delta"] == [1431, 1380],
            f"{case}: fetch алдындагы багыт туура эмес")
    direction = [0, 1] if value == 118 else [1, 0]
    require(fetch_event["post"] is not None
            and fetch_event["post"]["delta"] == direction
            and fetch_event["post"]["pos"] == [P_CELL[0] + direction[0],
                                                P_CELL[1] + direction[1]],
            f"{case}: түзүлгөн опкоддун багыты же кийинки IP туура эмес")
    return suffix, p_write_tick, value, ticks

def replay_suffix(suffix: list[dict], expected_output: list[int], case: str,
                  g_records: dict, p_records: dict) -> dict:
    require(bool(suffix), f"{case}: суффикс бош")
    first = suffix[0]
    first_opcode = first["raw"]
    require(first_opcode in (62, 118), f"{case}: суффикс түзүлгөн '>' же 'v' менен башталбайт")

    stack = list(first["stack"])
    pos = list(first["pre"]["pos"])
    delta = list(first["pre"]["delta"])
    require(stack == [], f"{case}: fetch учурунда стек бош эмес")
    require(pos == P_CELL, f"{case}: fetch IP туура эмес")
    require(delta == [1431, 1380], f"{case}: fetch алдындагы багыт туура эмес")

    outputs: list[int] = []
    g_count = 0
    dot_count = 0
    halt_state = None
    steps: list[dict] = []

    def pop(tick: int) -> int:
        require(bool(stack), f"{case}: {tick}-тик учурунда стек бош")
        return stack.pop()

    for index, event in enumerate(suffix):
        tick = first["tick"] + index
        require(event["tick"] == tick, f"{case}: суффикстеги tick үзгүлтүгү {tick}")
        pre = event["pre"]
        require(pre["pos"] == pos, f"{case}: {tick}-тик алдындагы IP дал келбейт")
        require(pre["delta"] == delta, f"{case}: {tick}-тик алдындагы багыт дал келбейт")
        require(event["stack"] == stack, f"{case}: {tick}-тик алдындагы стек дал келбейт")
        require(pre["offset"] == [0, 0] and pre["invert"] is False
                and pre["queue"] is False and pre["string"] is False,
                f"{case}: {tick}-тик алдында күтүлбөгөн режим бар")

        opcode = event["raw"]
        stack_before = stack.copy()
        delta_before = delta.copy()
        pg = event.get("pg")

        if opcode == ord("@"):
            require(index == len(suffix) - 1, f"{case}: @ акыркы trace сабы эмес")
            require(stack == [], f"{case}: @ учурунда стек бош эмес")
            require(pg is None, f"{case}: @ учурунда күтүлбөгөн pg окуясы бар")
            require(event.get("post") is None and event.get("post_stack") is None,
                    f"{case}: @ үчүн post абалы күтүлбөгөндөй бар")
            halt_state = {"tick": tick, "pos": pos.copy(), "delta": delta.copy()}
            steps.append({"tick": tick, "ip": pos.copy(), "opcode": "@",
                          "stack_before": stack_before, "stack_after": stack.copy(),
                          "direction_before": delta_before, "direction_after": None,
                          "next_ip": None})
            break

        if opcode == ord("v"):
            delta = [0, 1]
        elif opcode == ord(">"):
            delta = [1, 0]
        elif ord("0") <= opcode <= ord("9"):
            require(pg is None, f"{case}: цифра буйругунда pg окуясы бар")
            stack.append(opcode - ord("0"))
        elif opcode == ord("a"):
            require(pg is None, f"{case}: a буйругунда pg окуясы бар")
            stack.append(10)
        elif opcode in (ord("+"), ord("-"), ord("*")):
            require(pg is None, f"{case}: арифметика буйругунда pg окуясы бар")
            right = pop(tick)
            left = pop(tick)
            if opcode == ord("+"):
                stack.append(left + right)
            elif opcode == ord("-"):
                stack.append(left - right)
            else:
                stack.append(left * right)
        elif opcode == ord("g"):
            require(pg is not None, f"{case}: {tick}-тик g окуусунун receipt'и жок")
            y = pop(tick)
            x = pop(tick)
            target = [x, y]
            require(pg.get("xy") == target, f"{case}: {tick}-тик g дареги стекке дал келбейт")
            require(pg.get("before") == pg.get("after") and pg.get("value") is None,
                    f"{case}: {tick}-тик g окуу receipt'и туура эмес")
            lineage = g_records.get((case, tick))
            require(lineage is not None, f"{case}: {tick}-тик үчүн көз карандысыз g жазуусу жок")
            require(lineage.get("g_site") == pos and lineage.get("target") == target
                    and lineage.get("value") == pg.get("after"),
                    f"{case}: {tick}-тик g окуусу writer-reader аудити менен дал келбейт")
            writer_tick = lineage.get("writer")
            writer = p_records.get((case, writer_tick))
            require(writer is not None and writer_tick < tick
                    and writer.get("target") == target
                    and writer.get("after") == lineage.get("value"),
                    f"{case}: {tick}-тик g окуусунун мурунку p жазуучусу дал келбейт")
            stack.append(lineage["value"])
            g_count += 1
        elif opcode == ord("."):
            require(pg is None, f"{case}: . буйругунда pg окуясы бар")
            value = pop(tick)
            outputs.append(value)
            dot_count += 1
        else:
            raise AuditError(f"{case}: суффиксте колдоого алынбаган opcode {opcode} ({tick}-тик)")

        post = event.get("post")
        require(post is not None, f"{case}: {tick}-тик post абалы жок")
        next_pos = [pos[0] + delta[0], pos[1] + delta[1]]
        require(post["delta"] == delta, f"{case}: {tick}-тик багытты кайра эсептөө дал келбейт")
        require(post["pos"] == next_pos, f"{case}: {tick}-тик кийинки IP дал келбейт")
        require(post["offset"] == [0, 0] and post["invert"] is False
                and post["queue"] is False and post["string"] is False,
                f"{case}: {tick}-тик post режиминде күтүлбөгөн өзгөрүү бар")
        require(event.get("post_stack") == stack,
                f"{case}: {tick}-тик post стекти кайра эсептөө дал келбейт")

        steps.append({
            "tick": tick, "ip": pos.copy(), "opcode": chr(opcode),
            "stack_before": stack_before, "stack_after": stack.copy(),
            "direction_before": delta_before, "direction_after": delta.copy(),
            "next_ip": next_pos,
        })
        pos = next_pos

    require(halt_state is not None, f"{case}: терминалдык @ жок")
    require(len(outputs) == 7 and dot_count == 7,
            f"{case}: жети чыгарылыш табылган жок")
    require(len(expected_output) == 7 and outputs == expected_output,
            f"{case}: көз карандысыз чыгарылыш stdout/receipt менен дал келбейт")
    require(stack == [], f"{case}: терминалда стек бош эмес")
    expected_terminal = EXPECTED_TERMINAL[first_opcode]
    require(halt_state["pos"] == expected_terminal["pos"]
            and halt_state["delta"] == expected_terminal["delta"],
            f"{case}: терминалдык абал күтүлгөн чекитке дал келбейт")
    if first_opcode == 118:
        require(g_count == 7, f"{case}: 'v' суффиксинде g окууларынын саны 7 эмес")
    else:
        require(g_count == 0 and outputs == [-1] * 7,
                f"{case}: жараксыз '>' суффиксинин жети -1 чыгарылышы дал келбейт")

    sequence = "".join(chr(event["raw"]) for event in suffix)
    step_bytes = "\n".join(json.dumps(step, sort_keys=True, separators=(",", ":"))
                            for step in steps).encode("utf-8")
    return {
        "fetched_opcode": chr(first_opcode),
        "suffix_rows_including_fetch_and_halt": len(suffix),
        "suffix_tick_delta": suffix[-1]["tick"] - suffix[0]["tick"],
        "g_reads": g_count,
        "numeric_outputs": outputs,
        "output_count": len(outputs),
        "terminal": halt_state,
        "opcode_sequence": sequence,
        "opcode_sequence_sha256": sha256(sequence.encode("ascii")),
        "replay_sha256": sha256(step_bytes),
        "steps": steps,
    }


def reject_mutations(suffix: list[dict], expected_output: list[int], case: str,
                     group: int, g_records: dict, p_records: dict) -> list[dict]:
    rejected: list[dict] = []

    def check(name: str, mutated: list[dict], expected: list[int]) -> None:
        try:
            replay_suffix(mutated, expected, case, g_records, p_records)
        except (AuditError, KeyError, IndexError, TypeError, ValueError):
            rejected.append({"case": case, "mutation": name, "rejected": True})
        else:
            rejected.append({"case": case, "mutation": name, "rejected": False})

    m = copy.deepcopy(suffix)
    digit_index = next(i for i, event in enumerate(m)
                       if ord("0") <= event["raw"] <= ord("9"))
    old = m[digit_index]["raw"]
    m[digit_index]["raw"] = ord("8") if old != ord("8") else ord("7")
    check("цифра_опкоду", m, expected_output)

    m = copy.deepcopy(suffix)
    arithmetic_index = next(i for i, event in enumerate(m)
                            if event["raw"] in (ord("+"), ord("-"), ord("*")))
    old = m[arithmetic_index]["raw"]
    m[arithmetic_index]["raw"] = ord("*") if old != ord("*") else ord("+")
    check("арифметика_опкоду", m, expected_output)

    m = copy.deepcopy(suffix)
    direction = m[0]["post"]["delta"]
    m[0]["post"]["delta"] = [direction[0] + 1, direction[1]]
    check("багыт_квитанциясы", m, expected_output)

    m = copy.deepcopy(suffix)
    m[0]["post_stack"] = [999]
    check("post_стек", m, expected_output)

    m = copy.deepcopy(suffix)
    m[-1]["pre"]["pos"] = [m[-1]["pre"]["pos"][0] + 1,
                            m[-1]["pre"]["pos"][1]]
    check("терминалдык_IP", m, expected_output)

    m = copy.deepcopy(suffix)
    dot_index = next(i for i, event in enumerate(m) if event["raw"] == ord("."))
    m[dot_index]["raw"] = ord("+")
    check("чыгаруу_опкоду", m, expected_output)

    altered_output = expected_output.copy()
    altered_output[0] += 1
    check("stdout_мааниси", copy.deepcopy(suffix), altered_output)

    if group == 118:
        m = copy.deepcopy(suffix)
        g_index = next(i for i, event in enumerate(m) if event["raw"] == ord("g"))
        m[g_index]["pg"]["before"] += 1
        m[g_index]["pg"]["after"] += 1
        check("g_окуу_мааниси", m, expected_output)

    return rejected


def analyze_case(zf: zipfile.ZipFile, case: str, g_records: dict,
                 p_records: dict) -> tuple[dict, list[dict]]:
    receipt = json.loads(zf.read(f"{case}/candidate_receipt.json").decode("utf-8"))
    require(receipt.get("case") == case, f"{case}: receipt case туура эмес")
    require(receipt.get("project_id") == PROJECT and receipt.get("branch") == BRANCH,
            f"{case}: project/branch дал келбейт")
    require(receipt.get("source_git_blob") == SOURCE_BLOB
            and receipt.get("source_sha256") == SOURCE_SHA256,
            f"{case}: булактын pin'и дал келбейт")
    require(receipt.get("runtime_sha256") == RUNTIME_SHA256,
            f"{case}: runtime SHA256 дал келбейт")
    require(receipt.get("stage1_accepted") is False,
            f"{case}: receipt Stage1 кабыл алынган деп көрсөтүп турат")

    raw_input = zf.read(f"{case}/input.txt")
    require(raw_input.hex() == receipt.get("raw_hex"),
            f"{case}: кириш байттары receipt менен дал келбейт")
    stdout = [int(value) for value in zf.read(f"{case}/stdout.txt").split()]
    receipt_output = [int(value) for value in receipt.get("output", [])]
    require(stdout == receipt_output, f"{case}: stdout менен receipt дал келбейт")
    require(len(stdout) == 7, f"{case}: stdout'да жети сан жок")

    suffix, p_tick, generated, trace_ticks = read_trace_suffix(
        zf.read(f"{case}/trace.jsonl.gz"), case, receipt
    )
    require(len(suffix) == EXPECTED_SUFFIX_ROWS[generated],
            f"{case}: суффикс саптары {len(suffix)} эмес, {EXPECTED_SUFFIX_ROWS[generated]} болушу керек")
    replay = replay_suffix(suffix, stdout, case, g_records, p_records)
    controls = reject_mutations(suffix, stdout, case, generated, g_records, p_records)
    return ({
        "case": case,
        "trace_ticks": trace_ticks,
        "trace_sha256": receipt["trace_sha256"],
        "input_hex": raw_input.hex(),
        "p_write_tick": p_tick,
        "fetch_tick": suffix[0]["tick"],
        "generated_opcode": chr(generated),
        "suffix_rows": len(suffix),
        "suffix_tick_delta": replay["suffix_tick_delta"],
        "g_reads": replay["g_reads"],
        "g_writer_reader_pairs": replay["g_reads"],
        "outputs": replay["numeric_outputs"],
        "terminal": replay["terminal"],
        "opcode_sequence_sha256": replay["opcode_sequence_sha256"],
        "replay_sha256": replay["replay_sha256"],
        "stage1_accepted": False,
    }, controls)


def main() -> int:
    if len(sys.argv) != 3:
        print("Колдонуу: python3 qa31eo_independent_suffix_replay.py QA31DH.zip OUTPUT.json",
              file=sys.stderr)
        return 2

    started = time.monotonic()
    input_path = pathlib.Path(sys.argv[1])
    output_path = pathlib.Path(sys.argv[2])
    resource.setrlimit(resource.RLIMIT_AS, (768 * 1024 * 1024, 768 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 65))

    outer_bytes = input_path.read_bytes()
    require(sha256(outer_bytes) == OUTER_SHA256, "QA31DH архивинин SHA256 дал келбейт")
    with zipfile.ZipFile(io.BytesIO(outer_bytes)) as outer:
        outer_manifest_count = verify_manifest(outer, 8, "QA31DH")
        offline_audit = json.loads(outer.read("result.json").decode("utf-8"))
        require(offline_audit.get("stage1_accepted") is False,
                "QA31DH аудити Stage1 кабыл алынган деп көрсөтүп турат")
        require(offline_audit.get("totals") == {
            "p": 3239, "ordinary_operand_checked": 9232,
            "g": 5993, "ticks": 738071
        }, "QA31DH writer-reader аудитинин көлөмү күтүлгөндөй эмес")
        g_records = {}
        for record in offline_audit.get("all_g_events", []):
            key = (record["case"], record["g_tick"])
            require(key not in g_records, f"QA31DH g жазуусу кайталанат: {key}")
            g_records[key] = record
        p_records = {}
        for record in offline_audit.get("all_p_events", []):
            key = (record["case"], record["tick"])
            require(key not in p_records, f"QA31DH p жазуусу кайталанат: {key}")
            p_records[key] = record
        require(len(g_records) == 5993 and len(p_records) == 3239,
                "QA31DH writer-reader жазууларынын саны туура эмес")
        inner_bytes = outer.read(INNER_NAME)
    require(sha256(inner_bytes) == INNER_SHA256, "ички Native архивинин SHA256 дал келбейт")

    with zipfile.ZipFile(io.BytesIO(inner_bytes)) as inner:
        inner_manifest_count = verify_manifest(inner, 97, "Native")
        cases = sorted({name.split("/", 1)[0] for name in inner.namelist()
                        if name.endswith("/trace.jsonl.gz")})
        require(len(cases) == 17, f"17 trace күтүлгөн, табылганы {len(cases)}")
        summaries = []
        all_controls = []
        for case in cases:
            summary, controls = analyze_case(inner, case, g_records, p_records)
            summaries.append(summary)
            all_controls.extend(controls)

    groups = dict(collections.Counter(item["generated_opcode"] for item in summaries))
    require(groups == {"v": 14, ">": 3}, f"түзүлгөн опкоддордун бөлүштүрүлүшү туура эмес: {groups}")
    require(all(item["outputs"] and len(item["outputs"]) == 7 for item in summaries),
            "кеминде бир изде жети чыгарылыш жок")
    require(all(item["terminal"]["pos"] == EXPECTED_TERMINAL[ord(item["generated_opcode"])]["pos"]
                for item in summaries), "терминалдык координаталар топко дал келбейт")
    require(all(control["rejected"] for control in all_controls),
            "терс көзөмөлдөрдүн кеминде бири четке кагылбады")

    sequences = {}
    for opcode in ("v", ">"):
        sequences[opcode] = sorted({
            item["opcode_sequence_sha256"] for item in summaries
            if item["generated_opcode"] == opcode
        })
    require(len(sequences["v"]) == 1 and len(sequences[">"]) == 1,
            "бир топтун ичиндеги суффикс опкод тизмеги өзгөрүп турат")

    total_suffix_rows = sum(item["suffix_rows"] for item in summaries)
    total_outputs = sum(len(item["outputs"]) for item in summaries)
    controls_attempted = len(all_controls)
    controls_rejected = sum(1 for item in all_controls if item["rejected"])
    elapsed = time.monotonic() - started
    max_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    result = {
        "project_id": PROJECT,
        "branch": BRANCH,
        "audited_branch_head": AUDIT_HEAD,
        "source": {"git_blob": SOURCE_BLOB, "sha256": SOURCE_SHA256},
        "input_archive": {
            "name": input_path.name,
            "bytes": len(outer_bytes),
            "sha256": sha256(outer_bytes),
            "manifest_entries": outer_manifest_count,
        },
        "native_capture_archive": {
            "name": INNER_NAME,
            "bytes": len(inner_bytes),
            "sha256": sha256(inner_bytes),
            "manifest_entries": inner_manifest_count,
        },
        "writer_reader_lineage": {
            "source": "QA31DH result.json: all_g_events жана all_p_events",
            "g_records_available": len(g_records),
            "p_records_available": len(p_records),
            "suffix_g_reads_cross_checked": sum(item["g_writer_reader_pairs"] for item in summaries),
        },
        "corpus": {
            "traces": len(summaries),
            "groups": groups,
            "suffix_rows_replayed": total_suffix_rows,
            "numeric_outputs_replayed": total_outputs,
            "outputs_per_trace": 7,
        },
        "suffix_contract": {
            "start": "максаттуу p жазуусунан кийин (1500,1860) уячасындагы биринчи fetch",
            "v": {"rows_including_fetch_and_halt": 155,
                  "tick_delta": 154,
                  "terminal": EXPECTED_TERMINAL[118]},
            ">": {"rows_including_fetch_and_halt": 31,
                  "tick_delta": 30,
                  "terminal": EXPECTED_TERMINAL[62]},
            "supported_opcodes": "v, >, 0..9, a, +, -, *, g, ., @",
        },
        "cases": summaries,
        "negative_controls": {
            "attempted": controls_attempted,
            "rejected": controls_rejected,
            "details": all_controls,
        },
        "new_native": False,
        "new_ci": False,
        "production_source_changed": False,
        "main_changed": False,
        "stage1_accepted": False,
        "scope_limit": "17 сакталган trace'тин түзүлгөн опкоддон кийинки чектелген суффикстери гана; башка маршруттар жана толук функционалдык/геометриялык кабыл алуу UNKNOWN бойдон калат.",
        "execution_metrics": {
            "elapsed_seconds": round(elapsed, 3),
            "max_rss_kib": max_rss,
            "address_space_limit_bytes": 768 * 1024 * 1024,
            "cpu_limit_seconds": [60, 65],
            "external_timeout_seconds": 75,
            "exit_code": 0,
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(json.dumps({
        "traces": len(summaries),
        "groups": groups,
        "suffix_rows_replayed": total_suffix_rows,
        "numeric_outputs_replayed": total_outputs,
        "negative_controls": controls_attempted,
        "negative_controls_rejected": controls_rejected,
        "elapsed_seconds": round(elapsed, 3),
        "max_rss_kib": max_rss,
        "new_native": False,
        "new_ci": False,
        "stage1_accepted": False,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AuditError as exc:
        print(f"QA31EO КАТА: {exc}", file=sys.stderr)
        raise SystemExit(1)