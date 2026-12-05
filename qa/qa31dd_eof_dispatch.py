#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""QA31DD: independent source decode plus bounded Native EOF-dispatch trace."""
from __future__ import print_function
import argparse
import binascii
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback

try:
    import StringIO
except ImportError:
    import io as StringIO

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
BRANCH = "qa-befunge98-stage1-order-isolation-20261008"
SOURCE = "src/work_counts.b98"
REF_COUNTS = "reference/work_counts.b98"
REF_SAVE = "reference/save.b98"
SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
SOURCE_SHA256 = "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"
COUNT_BLOB = "f941efc793c9eee4accf5d03873f8ed029b16725"
COUNT_SHA256 = "ae8bb575ec8016f90ed79ab44e114a4a6276dd949f34429105c3988f2259f094"
SAVE_BLOB = "7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44"
SAVE_SHA256 = "899459e3877c29d54267c1942fe0b413875df78c43697ecdd8c481673655ac9f"
RUNTIME_SHA256 = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
RUNTIME_PATH = "/runtime/pyfunge-0.5rc2.tar.gz"
ERROR_OUTPUT = ["-1"] * 7
GRAMMAR = re.compile(u"[ \\t\\r\\n]*([0-9]+)[ \\t\\r\\n]+([0-9]+)[ \\t\\r\\n]+([0-9]+)[ \\t\\r\\n]+([0-9]+)[ \\t\\r\\n]*\\Z")
COMMAND = ["pyfunge", "--disable-fprint", "--no-concurrent",
           "--no-filesystem", "-v98", "-d2"]
INPUTS = [
    ("two_field_eof", binascii.unhexlify("31203132333435")),
    ("two_field_lf", binascii.unhexlify("312031323334350a")),
    ("complete_lf", binascii.unhexlify("3120313233343520302036373839300a")),
]

def need(ok, why):
    if not ok:
        raise AssertionError(why)

def read(path):
    with open(path, "rb") as stream:
        return stream.read()

def write_bytes(path, data):
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "wb") as stream:
        stream.write(data)

def write_json(path, value):
    payload = json.dumps(value, sort_keys=True, indent=2) + "\n"
    if not isinstance(payload, bytes):
        payload = payload.encode("utf-8")
    write_bytes(path, payload)

def load_json(path):
    with open(path, "rb") as stream:
        return json.load(stream)

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        while True:
            block = stream.read(1 << 18)
            if not block:
                break
            h.update(block)
    return h.hexdigest()

def hex_text(data):
    value = binascii.hexlify(data)
    return value if isinstance(value, str) else value.decode("ascii")

def git_blob(data):
    prefix = ("blob %d\0" % len(data)).encode("ascii")
    return hashlib.sha1(prefix + data).hexdigest()

def verify_source_pins(source):
    need(len(source) == 1837194, "active source byte length")
    need(git_blob(source) == SOURCE_BLOB, "active source Git blob")
    need(sha256(source) == SOURCE_SHA256, "active source SHA-256")
    counts = read(REF_COUNTS)
    save = read(REF_SAVE)
    need(git_blob(counts) == COUNT_BLOB and sha256(counts) == COUNT_SHA256,
         "independent count reference pin")
    need(git_blob(save) == SAVE_BLOB and sha256(save) == SAVE_SHA256,
         "independent save reference pin")
    return counts, save

def pop(stack):
    return stack.pop() if stack else 0

def simulate_row(lines, y, initial_memory, start_x=10):
    """Decode one straight-line Befunge row through its first x transfer."""
    line = lines[y]
    stack = []
    memory = dict(initial_memory)
    events = []
    x = start_x
    steps = 0
    while x < len(line) and steps < 10000:
        steps += 1
        op = line[x]
        if op == " " or op == ">":
            x += 1
        elif op in "0123456789abcdef":
            stack.append(int(op, 16))
            x += 1
        elif op in "+-*":
            a, b = pop(stack), pop(stack)
            if op == "+":
                stack.append(b + a)
            elif op == "-":
                stack.append(b - a)
            else:
                stack.append(b * a)
            x += 1
        elif op == chr(96):
            a, b = pop(stack), pop(stack)
            stack.append(1 if b > a else 0)
            x += 1
        elif op == "!":
            stack.append(1 if pop(stack) == 0 else 0)
            x += 1
        elif op == "g":
            yy, xx = pop(stack), pop(stack)
            value = memory.get((xx, yy), 32)
            events.append({"op": "g", "at": [x, y], "xy": [xx, yy],
                           "value": value, "stack": list(stack)})
            stack.append(value)
            x += 1
        elif op == "p":
            yy, xx, value = pop(stack), pop(stack), pop(stack)
            old = memory.get((xx, yy), 32)
            memory[(xx, yy)] = value
            events.append({"op": "p", "at": [x, y], "xy": [xx, yy],
                           "value": value, "old": old, "stack": list(stack)})
            x += 1
        elif op == "j":
            offset = pop(stack)
            events.append({"op": "j", "at": [x, y], "offset": offset,
                           "stack": list(stack)})
            x += 1 + offset
        elif op == "x":
            dy, dx = pop(stack), pop(stack)
            events.append({"op": "x", "at": [x, y], "delta": [dx, dy],
                           "next": [x + dx, y + dy], "stack": list(stack)})
            return events
        else:
            raise AssertionError("unsupported static opcode %r at (%d,%d)" % (op, x, y))
    raise AssertionError("row %d did not reach a bounded x transfer" % y)

def event_one(events, op, at):
    found = [e for e in events if e["op"] == op and e["at"] == list(at)]
    need(len(found) == 1, "static event %s at %r count=%d" % (op, at, len(found)))
    return found[0]

def static_contract(source):
    lines = source.decode("latin1").splitlines()

    row6 = simulate_row(lines, 6, {}, 12)
    need(event_one(row6, "x", (73, 6))["next"] == [10, 29],
         "row6 does not transfer to row29")

    row14 = simulate_row(lines, 14, {(0, 49): 49, (2, 49): 0})
    need(event_one(row14, "p", (248, 14))["xy"] == [3, 49] and
         event_one(row14, "p", (248, 14))["value"] == 1,
         "row14 does not set pending-token flag mem[3,49]=1")

    row26 = simulate_row(lines, 26, {(1, 49): 1, (2, 49): 12345, (3, 49): 1})
    need(event_one(row26, "p", (152, 26))["xy"] == [11, 49] and
         event_one(row26, "p", (152, 26))["value"] == 12345,
         "row26 direct-fill address/value")
    need(event_one(row26, "p", (344, 26))["xy"] == [3, 49] and
         event_one(row26, "p", (344, 26))["value"] == 0,
         "row26 does not clear pending-token flag")

    row29_zero = simulate_row(lines, 29, {(3, 49): 0})
    row29_one = simulate_row(lines, 29, {(3, 49): 1})
    need(event_one(row29_zero, "g", (57, 29))["xy"] == [3, 49] and
         event_one(row29_zero, "j", (89, 29))["offset"] == 0 and
         event_one(row29_zero, "x", (150, 29))["next"] == [10, 38],
         "row29 zero-flag bypass")
    need(event_one(row29_one, "g", (57, 29))["value"] == 1 and
         event_one(row29_one, "j", (89, 29))["offset"] == 61 and
         event_one(row29_one, "x", (211, 29))["next"] == [10, 32],
         "row29 one-flag row32 dispatch")

    row32_low = simulate_row(lines, 32, {(1, 49): 1})
    row32_high = simulate_row(lines, 32, {(1, 49): 4})
    need(event_one(row32_low, "g", (57, 32))["xy"] == [1, 49] and
         event_one(row32_low, "j", (113, 32))["offset"] == 0 and
         event_one(row32_low, "x", (174, 32))["next"] == [10, 35],
         "row32 low-counter route")
    need(event_one(row32_high, "j", (113, 32))["offset"] == 61 and
         event_one(row32_high, "x", (235, 32))["next"] == [10, 44],
         "row32 greater-than-three route")

    row35 = simulate_row(lines, 35, {(1, 49): 1, (2, 49): 12345})
    need(event_one(row35, "p", (152, 35))["xy"] == [11, 49] and
         event_one(row35, "p", (152, 35))["value"] == 12345 and
         event_one(row35, "p", (248, 35))["xy"] == [1, 49] and
         event_one(row35, "p", (248, 35))["value"] == 2 and
         event_one(row35, "x", (309, 35))["next"] == [10, 38],
         "row35 counter-indexed append/increment")

    row38_two = simulate_row(lines, 38, {(1, 49): 2})
    row38_four = simulate_row(lines, 38, {(1, 49): 4})
    need(event_one(row38_two, "x", (175, 38))["next"] == [10, 44],
         "row38 incomplete-arity route")
    need(event_one(row38_four, "x", (236, 38))["next"] == [10, 41],
         "row38 four-field completion route")

    return {
        "row6_to_row29": [10, 29],
        "row29_gate": "mem[3,49] == 1",
        "row29_zero_target": [10, 38],
        "row29_one_target": [10, 32],
        "row32_gate": "mem[1,49] > 3",
        "row32_low_target": [10, 35],
        "row32_high_target": [10, 44],
        "row35_append": {"counter_before": 1, "value": 12345,
                         "cell": [11, 49], "counter_after": 2},
        "row38_count_two_target": [10, 44],
        "row38_count_four_target": [10, 41],
        "pending_flag_writers": {
            "set_one": [248, 14], "clear_zero": [344, 26]
        }
    }

def parse_valid_fields(raw):
    try:
        text = raw.decode("ascii")
    except (AttributeError, UnicodeDecodeError):
        return None
    match = GRAMMAR.match(text)
    if match is None or match.end() != len(raw):
        return None
    fields = [int(value) for value in match.groups()]
    sign_c, magnitude_c, sign_t, magnitude_t = fields
    if sign_c not in (0, 1) or sign_t not in (0, 1):
        return None
    if (sign_c == 1 and magnitude_c == 0) or (sign_t == 1 and magnitude_t == 0):
        return None
    return fields

def resource_limits():
    def read_text(path):
        with open(path, "r") as stream:
            return stream.read().strip()
    need(os.path.exists("/sys/fs/cgroup/cgroup.controllers"),
         "cgroup v2 unavailable")
    cpu = read_text("/sys/fs/cgroup/cpu.max")
    memory = read_text("/sys/fs/cgroup/memory.max")
    pids = read_text("/sys/fs/cgroup/pids.max")
    need(cpu == "100000 100000", "cpu.max=%s" % cpu)
    need(memory == "1073741824", "memory.max=%s" % memory)
    need(pids == "128", "pids.max=%s" % pids)

    with open("/proc/net/route", "r") as stream:
        ipv4_lines = stream.read().splitlines()[1:]
    ipv4_defaults = 0
    for line in ipv4_lines:
        fields = line.split()
        if len(fields) >= 4 and fields[1] == "00000000":
            flags = int(fields[3], 16)
            if flags & 1:
                ipv4_defaults += 1

    with open("/proc/net/ipv6_route", "r") as stream:
        ipv6_lines = stream.read().splitlines()
    ipv6_defaults = 0
    for line in ipv6_lines:
        fields = line.split()
        need(len(fields) == 10, "malformed IPv6 route row")
        if fields[0] == "0" * 32 and fields[1].lower() == "00":
            flags = int(fields[8], 16)
            reject_sentinel = (
                fields[9] == "lo" and fields[4] == "0" * 32 and
                fields[5].lower() == "ffffffff" and flags & 0x200 and
                not flags & 1
            )
            if not reject_sentinel:
                ipv6_defaults += 1

    interfaces = sorted(os.listdir("/sys/class/net"))
    need(ipv4_defaults == 0 and ipv6_defaults == 0,
         "usable default route present")
    need(interfaces == ["lo"], "unexpected network interfaces %r" % interfaces)
    return {
        "cgroup_version": 2, "cpu_max": cpu, "memory_max": memory,
        "pids_max": pids, "ipv4_default_routes": ipv4_defaults,
        "ipv6_default_routes": ipv6_defaults, "interfaces": interfaces
    }

def verify_runtime(runtime):
    need(sha_file(runtime) == RUNTIME_SHA256, "PyFunge runtime SHA-256")
    return read(SOURCE)

def verify_all_pins(runtime):
    source = read(SOURCE)
    verify_source_pins(source)
    verify_runtime(runtime)
    return source

def state(ip):
    return {
        "pos": list(ip.position), "delta": list(ip.delta),
        "offset": list(ip.offset), "string": bool(ip.stringmode),
        "queue": bool(getattr(ip.stack, "queuemode", False)),
        "invert": bool(getattr(ip.stack, "invertmode", False))
    }

def collect_candidate(label, raw, outdir, runtime):
    limits = resource_limits()
    source = verify_all_pins(runtime)
    from funge.languages.funge98 import Befunge98
    from funge.platform import BufferedPlatform
    from funge.program import Program

    stdout = StringIO.StringIO()
    program = Program(Befunge98, platform=BufferedPlatform(
        [], {}, stdin=StringIO.StringIO(raw), stdout=stdout))
    program.load_code(source)
    program.create_ip()
    need(len(program.ips) == 1, "candidate must start with one IP")
    space = program.space
    tick = [0]
    trace_path = os.path.join(outdir, "trace.jsonl.gz")
    trace = gzip.open(trace_path, "wb")
    old_step = program.execute_step

    def step(self):
        tick[0] += 1
        need(tick[0] <= 300000 and len(self.ips) == 1,
             "single-IP/300000-step bound")
        ip = self.ips[0]
        pre = state(ip)
        raw_opcode = int(space.get(ip.position))
        stack = list(ip.stack[-1])
        pg = None
        point = None
        if not pre["string"] and raw_opcode in (ord("p"), ord("g")):
            need(not pre["queue"] and not pre["invert"],
                 "p/g in unsupported stack mode")
            count = 3 if raw_opcode == ord("p") else 2
            operands = [0] * max(0, count - len(stack)) + stack[-count:]
            xy = [operands[-2] + pre["offset"][0],
                  operands[-1] + pre["offset"][1]]
            point = type(ip.position)(xy)
            pg = {
                "xy": xy, "before": int(space.get(point)),
                "value": operands[0] if raw_opcode == ord("p") else None
            }
        result = None
        try:
            result = old_step()
            return result
        finally:
            post = None
            post_stack = None
            if self.ips:
                current = self.ips[0]
                post = state(current)
                post_stack = list(current.stack[-1])
            if pg is not None:
                if raw_opcode == ord("p"):
                    pg["after"] = int(space.get(point))
                else:
                    pg["after"] = post_stack[-1] if post_stack else None
            row = {
                "tick": tick[0], "pre": pre, "raw": raw_opcode,
                "stack": stack, "pg": pg, "post": post,
                "post_stack": post_stack
            }
            trace.write(json.dumps(row, sort_keys=True,
                                   separators=(",", ":")) + "\n")

    program.execute_step = step.__get__(program, program.__class__)
    started = time.time()
    try:
        program.execute()
    finally:
        trace.close()
    elapsed = time.time() - started
    need(not program.ips, "candidate did not halt")
    need(tick[0] <= 300000 and elapsed <= 220.0,
         "candidate step/time bound")
    output_raw = stdout.getvalue()
    receipt = {
        "project_id": PROJECT, "branch": BRANCH, "case": label,
        "raw_hex": hex_text(raw),
        "source_git_blob": SOURCE_BLOB, "source_sha256": SOURCE_SHA256,
        "count_reference_blob": COUNT_BLOB, "save_reference_blob": SAVE_BLOB,
        "runtime_sha256": RUNTIME_SHA256,
        "head": os.environ.get("QA_HEAD_SHA"),
        "workflow_sha": os.environ.get("QA_WORKFLOW_SHA"),
        "resource_limits": limits, "ticks": tick[0],
        "elapsed_seconds": elapsed, "trace_sha256": sha_file(trace_path),
        "output": output_raw.split(), "stage1_accepted": False
    }
    write_bytes(os.path.join(outdir, "input.txt"), raw)
    write_bytes(os.path.join(outdir, "stdout.txt"), output_raw)
    write_json(os.path.join(outdir, "candidate_receipt.json"), receipt)
    print("QA31DD_CANDIDATE_PASS", label, "ticks", tick[0],
          "trace_sha256", receipt["trace_sha256"])
    sys.stdout.flush()

def run_child(label, raw, outdir, runtime):
    case_dir = os.path.join(outdir, label)
    if not os.path.isdir(case_dir):
        os.makedirs(case_dir)
    command = [
        "timeout", "--kill-after=5s", "220s", sys.executable,
        os.path.abspath(__file__), "--candidate", label,
        hex_text(raw), case_dir, runtime
    ]
    log_path = os.path.join(case_dir, "candidate.log")
    with open(log_path, "wb") as log:
        rc = subprocess.call(command, stdout=log, stderr=subprocess.STDOUT)
    need(rc == 0, "candidate child exit %d: %s" % (rc, label))
    return load_json(os.path.join(case_dir, "candidate_receipt.json"))

def native_reference(path, raw, label, outdir, blob):
    command = ["timeout", "--kill-after=2s", "50s"] + COMMAND + [path]
    started = time.time()
    process = subprocess.Popen(command, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output, error = process.communicate(raw)
    receipt = {
        "role": label, "path": path, "reference_blob": blob,
        "raw_hex": hex_text(raw), "exit_code": process.returncode,
        "elapsed_seconds": time.time() - started,
        "stdout": output, "stderr_sha256": sha256(error),
        "output": output.split()
    }
    base = os.path.join(outdir, label)
    write_bytes(base + ".input.txt", raw)
    write_bytes(base + ".stdout.txt", output)
    write_bytes(base + ".stderr.txt", error)
    write_json(base + ".receipt.json", receipt)
    return receipt

def collect_all(outdir, runtime):
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    limits = resource_limits()
    source = verify_all_pins(runtime)
    static = static_contract(source)
    write_json(os.path.join(outdir, "static_decode.json"), static)

    candidate_receipts = {}
    for label, raw in INPUTS:
        candidate_receipts[label] = run_child(label, raw, outdir, runtime)

    refs_dir = os.path.join(outdir, "references")
    if not os.path.isdir(refs_dir):
        os.makedirs(refs_dir)
    complete_raw = INPUTS[2][1]
    refs = [
        native_reference(REF_COUNTS, complete_raw, "complete_counts",
                         refs_dir, COUNT_BLOB),
        native_reference(REF_SAVE, b"1 12345\n", "complete_save_c",
                         refs_dir, SAVE_BLOB),
        native_reference(REF_SAVE, b"0 67890\n", "complete_save_t",
                         refs_dir, SAVE_BLOB)
    ]
    need(all(r["exit_code"] == 0 for r in refs),
         "independent Native reference exit")
    expected_complete = refs[0]["output"] + refs[1]["output"] + refs[2]["output"]
    need(len(expected_complete) == 7, "independent Native reference shape")

    for label in ("two_field_eof", "two_field_lf"):
        need(parse_valid_fields(dict(INPUTS)[label]) is None,
             "two-field input unexpectedly satisfies four-field grammar")
        need(candidate_receipts[label]["output"] == ERROR_OUTPUT,
             "incomplete input did not return exactly seven -1 fields: " + label)
    need(parse_valid_fields(complete_raw) == [1, 12345, 0, 67890],
         "complete positive control grammar")
    need(candidate_receipts["complete_lf"]["output"] == expected_complete,
         "complete candidate differs from independent Native references")

    summary = {
        "schema": "qa31dd-eof-dispatch-v1", "project_id": PROJECT,
        "branch": BRANCH, "head": os.environ.get("QA_HEAD_SHA"),
        "workflow_sha": os.environ.get("QA_WORKFLOW_SHA"),
        "source_git_blob": SOURCE_BLOB, "source_sha256": SOURCE_SHA256,
        "runtime_sha256": RUNTIME_SHA256, "resource_limits": limits,
        "static_decode": static, "candidate_native_runs": 3,
        "reference_invocations": 3,
        "candidate_outputs": dict((k, v["output"]) for k, v in candidate_receipts.items()),
        "complete_expected_output": expected_complete,
        "stage1_accepted": False, "status": "PASS"
    }
    write_json(os.path.join(outdir, "run_summary.json"), summary)
    print("QA31DD_NATIVE_CAPTURE_PASS candidates=3 references=3 row32_eof_path=PASS")
    sys.stdout.flush()

def vector_add(a, b):
    return [a[0] + b[0], a[1] + b[1]]

def audit_trace(source, path, receipt, label):
    lines = source.decode("latin1").splitlines()
    memory = {}
    last_writer = {}
    row32_reads = []
    row29_reads = []
    steps = 0
    final = None

    def value_at(xy):
        key = tuple(xy)
        if key in memory:
            return memory[key]
        x, y = key
        if y < 0 or y >= len(lines) or x < 0 or x >= len(lines[y]):
            return 32
        return ord(lines[y][x])

    with gzip.open(path, "rb") as stream:
        for line in stream:
            row = json.loads(line)
            steps += 1
            need(row["tick"] == steps and steps <= 300000,
                 label + ": nonconsecutive/overlong trace")
            pre = row["pre"]
            pos = pre["pos"]
            delta = pre["delta"]
            offset = pre["offset"]
            raw = int(row["raw"])
            stack = row["stack"]
            need(raw == value_at(pos),
                 label + ": fetched opcode differs from source/last p-write")
            need(row["post"] is None or len(row["post"]["pos"]) == 2,
                 label + ": malformed post-state")

            if not pre["string"] and raw in (ord("p"), ord("g")):
                need(not pre["queue"] and not pre["invert"],
                     label + ": unsupported p/g stack mode")
                count = 3 if raw == ord("p") else 2
                operands = [0] * max(0, count - len(stack)) + stack[-count:]
                target = [operands[-2] + offset[0], operands[-1] + offset[1]]
                pg = row["pg"]
                need(pg is not None and pg["xy"] == target,
                     label + ": p/g target mismatch")
                before = value_at(target)
                need(pg["before"] == before,
                     label + ": p/g previous value mismatch")
                if raw == ord("p"):
                    new_value = operands[0]
                    need(pg["value"] == new_value and pg["after"] == new_value,
                         label + ": p write value mismatch")
                    expected_stack = stack[:-3] if len(stack) >= 3 else []
                    memory[tuple(target)] = new_value
                    last_writer[tuple(target)] = {
                        "tick": steps, "ip": pos, "value": new_value
                    }
                else:
                    new_value = before
                    need(pg["value"] is None and pg["after"] == new_value,
                         label + ": g read value mismatch")
                    expected_stack = (stack[:-2] if len(stack) >= 2 else []) + [new_value]
                    if pos == [57, 29] and target == [3, 49]:
                        row29_reads.append({
                            "tick": steps, "value": new_value,
                            "last_writer": last_writer.get((3, 49))
                        })
                    if pos == [57, 32] and target == [1, 49]:
                        row32_reads.append({
                            "tick": steps, "value": new_value,
                            "last_writer": last_writer.get((1, 49))
                        })
                need(row["post_stack"] == expected_stack,
                     label + ": p/g post-stack mismatch")
            else:
                need(row["pg"] is None, label + ": unexpected p/g record")

            post = row["post"]
            if raw == ord("x") and not pre["string"]:
                need(len(stack) >= 2 and post is not None,
                     label + ": x stack/state")
                expected_delta = [stack[-2], stack[-1]]
                need(post["delta"] == expected_delta and
                     post["pos"] == vector_add(pos, expected_delta),
                     label + ": x vector transfer mismatch")
            if raw == ord("j") and not pre["string"]:
                jump = stack[-1] if stack else 0
                expected_pos = [pos[0] + (jump + 1) * delta[0],
                                pos[1] + (jump + 1) * delta[1]]
                need(post is not None and post["pos"] == expected_pos and
                     post["delta"] == delta,
                     label + ": j transfer mismatch")
            final = row

    need(final is not None and final["raw"] == ord("@") and final["post"] is None,
         label + ": trace did not terminate at @")
    need(steps == receipt["ticks"], label + ": trace tick count mismatch")
    need(sha_file(path) == receipt["trace_sha256"],
         label + ": trace SHA-256 mismatch")
    return {
        "steps": steps, "row29_reads": row29_reads,
        "row32_reads": row32_reads,
        "last_writer_mem3": last_writer.get((3, 49))
    }

def one_at(rows, pos, opcode=None):
    found = [r for r in rows if r["pre"]["pos"] == list(pos) and
             (opcode is None or r["raw"] == ord(opcode))]
    need(len(found) == 1, "expected one trace step at %r opcode=%r got %d" %
         (pos, opcode, len(found)))
    return found[0]

def read_trace_rows(path):
    with gzip.open(path, "rb") as stream:
        return [json.loads(line) for line in stream]

def audit_route(label, rows, trace_result):
    positions = [tuple(r["pre"]["pos"]) for r in rows]
    has32 = any(y == 32 for x, y in positions)
    has35 = any(y == 35 for x, y in positions)
    if label == "two_field_eof":
        eof = [r for r in rows if r["pre"]["pos"] == [13, 5] and
               r["raw"] == ord("~") and r["post"] is not None and
               r["post"]["pos"] == [12, 5]]
        need(len(eof) == 1 and eof[0]["post"]["delta"] == [-1, 0],
             "EOF did not reflect from row5 to row6")
        turn = one_at(rows, (12, 5), "v")
        need(turn["post"]["pos"] == [12, 6] and turn["post"]["delta"] == [0, 1],
             "EOF turn into row6")
        need(one_at(rows, (73, 6), "x")["post"]["pos"] == [10, 29],
             "row6 caller did not enter row29")
        row29 = one_at(rows, (57, 29), "g")
        need(row29["pg"]["xy"] == [3, 49] and row29["pg"]["after"] == 1,
             "row29 did not read pending-token flag 1")
        need(trace_result["row29_reads"][0]["last_writer"]["ip"] == [248, 14] and
             trace_result["row29_reads"][0]["last_writer"]["value"] == 1,
             "row29 flag lacks row14 last-writer provenance")
        need(one_at(rows, (89, 29), "j")["post"]["pos"] == [151, 29],
             "row29 did not take the one-flag branch")
        need(one_at(rows, (211, 29), "x")["post"]["pos"] == [10, 32],
             "row29 did not transfer to row32")
        row32 = one_at(rows, (57, 32), "g")
        need(row32["pg"]["xy"] == [1, 49] and row32["pg"]["after"] == 1,
             "row32 counter was not one")
        need(trace_result["row32_reads"][0]["last_writer"]["ip"] == [248, 26] and
             trace_result["row32_reads"][0]["last_writer"]["value"] == 1,
             "row32 counter lacks row26 last-writer provenance")
        need(one_at(rows, (174, 32), "x")["post"]["pos"] == [10, 35],
             "row32 low-counter branch did not enter row35")
        append = one_at(rows, (152, 35), "p")
        need(append["pg"]["xy"] == [11, 49] and append["pg"]["value"] == 12345,
             "row35 did not append pending magnitude to cell11")
        increment = one_at(rows, (248, 35), "p")
        need(increment["pg"]["xy"] == [1, 49] and increment["pg"]["value"] == 2,
             "row35 did not increment counter to two")
        need(one_at(rows, (309, 35), "x")["post"]["pos"] == [10, 38],
             "row35 did not transfer to row38")
        need(one_at(rows, (57, 38), "g")["pg"]["after"] == 2 and
             one_at(rows, (175, 38), "x")["post"]["pos"] == [10, 44],
             "row38 did not reject incomplete two-field arity")
        need(has32 and has35, "EOF path missed row32/row35")
        need(not any(y == 41 for x, y in positions),
             "incomplete EOF unexpectedly reached row41")
        return "EOF -> row6 -> row29(mem3=1) -> row32(mem1=1) -> row35 -> row38(count=2) -> row44"

    if label == "two_field_lf":
        resets = [r for r in rows if r["pre"]["pos"] == [344, 26] and
                  r["raw"] == ord("p")]
        need(len(resets) == 2 and all(
            r["pg"]["xy"] == [3, 49] and r["pg"]["value"] == 0
            for r in resets),
             "LF path must commit both fields and clear pending-token flag")
        row29 = one_at(rows, (57, 29), "g")
        need(row29["pg"]["xy"] == [3, 49] and row29["pg"]["after"] == 0,
             "LF row29 gate was not zero")
        need(trace_result["row29_reads"][0]["last_writer"]["ip"] == [344, 26] and
             trace_result["row29_reads"][0]["last_writer"]["value"] == 0,
             "LF row29 zero lacks row26 last-writer provenance")
        need(one_at(rows, (150, 29), "x")["post"]["pos"] == [10, 38],
             "LF path did not bypass row32")
        need(not has32 and not has35, "LF path unexpectedly entered row32/row35")
        need(one_at(rows, (57, 38), "g")["pg"]["after"] == 2,
             "LF incomplete-token counter")
        return "LF -> row26(clear mem3) -> row29(mem3=0) -> row38 -> row44"

    if label == "complete_lf":
        row29 = one_at(rows, (57, 29), "g")
        need(row29["pg"]["after"] == 0 and not has32 and not has35,
             "complete LF path should use direct-fill, not row32")
        need(one_at(rows, (57, 38), "g")["pg"]["after"] == 4,
             "complete LF did not commit four fields")
        need(one_at(rows, (236, 38), "x")["post"]["pos"] == [10, 41],
             "complete LF did not reach row41")
        need(any(y == 41 for x, y in positions),
             "complete LF missing row41")
        return "four fields + LF -> row26 direct-fill -> row38(count=4) -> row41"
    raise AssertionError("unknown route label " + label)

def audit_all(run_dir, source_path, runtime_path, head):
    source = read(source_path)
    verify_source_pins(source)
    need(sha_file(runtime_path) == RUNTIME_SHA256, "auditor runtime pin")
    static = static_contract(source)
    summary = load_json(os.path.join(run_dir, "run_summary.json"))
    need(summary["status"] == "PASS" and summary["project_id"] == PROJECT and
         summary["branch"] == BRANCH and summary["head"] == head,
         "run summary identity/status")
    need(summary["candidate_native_runs"] == 3 and
         summary["reference_invocations"] == 3 and
         summary["stage1_accepted"] is False,
         "aggregate invocation/acceptance boundary")

    refs_dir = os.path.join(run_dir, "references")
    refs = [
        load_json(os.path.join(refs_dir, "complete_counts.receipt.json")),
        load_json(os.path.join(refs_dir, "complete_save_c.receipt.json")),
        load_json(os.path.join(refs_dir, "complete_save_t.receipt.json"))
    ]
    need([r["exit_code"] for r in refs] == [0, 0, 0],
         "Native reference exit codes")
    need([r["reference_blob"] for r in refs] == [COUNT_BLOB, SAVE_BLOB, SAVE_BLOB],
         "Native reference source pins")
    expected_complete = refs[0]["output"] + refs[1]["output"] + refs[2]["output"]
    need(len(expected_complete) == 7, "Native reference field shape")

    routes = {}
    for label, raw in INPUTS:
        case_dir = os.path.join(run_dir, label)
        receipt = load_json(os.path.join(case_dir, "candidate_receipt.json"))
        need(read(os.path.join(case_dir, "input.txt")) == raw and
             receipt["raw_hex"] == hex_text(raw),
             label + ": exact raw input")
        need(receipt["head"] == head and
             receipt["source_git_blob"] == SOURCE_BLOB and
             receipt["source_sha256"] == SOURCE_SHA256 and
             receipt["runtime_sha256"] == RUNTIME_SHA256 and
             receipt["stage1_accepted"] is False,
             label + ": candidate receipt pins")
        trace_path = os.path.join(case_dir, "trace.jsonl.gz")
        trace_result = audit_trace(source, trace_path, receipt, label)
        rows = read_trace_rows(trace_path)
        routes[label] = audit_route(label, rows, trace_result)
        if label in ("two_field_eof", "two_field_lf"):
            need(receipt["output"] == ERROR_OUTPUT,
                 label + ": expected seven -1 output")
            need(parse_valid_fields(raw) is None,
                 label + ": independent four-field grammar")
        else:
            need(parse_valid_fields(raw) == [1, 12345, 0, 67890],
                 "complete input grammar")
            need(receipt["output"] == expected_complete,
                 "complete candidate/Native reference mismatch")

    result = {
        "schema": "qa31dd-independent-audit-v1",
        "project_id": PROJECT, "branch": BRANCH, "head": head,
        "status": "PASS", "stage1_accepted": False,
        "source_git_blob": SOURCE_BLOB, "source_sha256": SOURCE_SHA256,
        "runtime_sha256": RUNTIME_SHA256,
        "candidate_native_runs": 3, "reference_invocations": 3,
        "static_decode": static, "routes": routes,
        "complete_expected_output": expected_complete,
        "reconciliation": {
            "QA31CT": "38 Native invocations; output-only artifact; no trace members",
            "QA31CZ": "four traces; row29 read mem[3,49]=0; row32/35 absent",
            "new_class": "two-field EOF prefix; distinct from prior 14 QA31CT and 9 QA31CS positive cases"
        }
    }
    write_json(os.path.join(run_dir, "final_audit.json"), result)
    print(json.dumps(result, sort_keys=True))
    return result

def python2_harness_selftest(source):
    if sys.version_info[0] != 2:
        return
    from funge.languages.funge98 import Befunge98
    from funge.platform import BufferedPlatform
    from funge.program import Program
    stdout = StringIO.StringIO()
    program = Program(Befunge98, platform=BufferedPlatform(
        [], {}, stdin=StringIO.StringIO(""), stdout=stdout))
    program.load_code(source)
    program.create_ip()
    need(len(program.ips) == 1, "PyFunge harness IP count")
    ip = program.ips[0]
    need(len(state(ip)["pos"]) == 2 and int(program.space.get(ip.position)) >= 0,
         "PyFunge harness source load/state")
    list(ip.stack[-1])
    old_step = program.execute_step
    def sentinel(self):
        return None
    program.execute_step = sentinel.__get__(program, program.__class__)
    need(callable(program.execute_step), "PyFunge execute_step hook binding")
    program.execute_step = old_step
    need(hex_text("1") == "31", "Python 2/3 hex text conversion")
    print("QA31DD_PYFUNGE_HARNESS_PASS load/state/hook binding; no instruction executed")

def selftest():
    source = read(SOURCE)
    verify_source_pins(source)
    python2_harness_selftest(source)
    static = static_contract(source)
    need(parse_valid_fields(INPUTS[0][1]) is None and
         parse_valid_fields(INPUTS[1][1]) is None,
         "two-field prefixes must fail the independent grammar")
    need(parse_valid_fields(INPUTS[2][1]) == [1, 12345, 0, 67890],
         "complete control grammar")
    need(static["row29_gate"] == "mem[3,49] == 1" and
         static["row32_gate"] == "mem[1,49] > 3",
         "static gate ownership")
    print("QA31DD_SELFTEST_PASS source pins static decode and input oracle")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--outdir", default="/out")
    parser.add_argument("--runtime", default=RUNTIME_PATH)
    parser.add_argument("--run-dir", default="/out")
    parser.add_argument("--source", default=SOURCE)
    parser.add_argument("--head", default="")
    args = parser.parse_args()
    if args.selftest:
        selftest()
    elif args.collect:
        collect_all(args.outdir, args.runtime)
    elif args.audit:
        audit_all(args.run_dir, args.source, args.runtime, args.head)
    else:
        parser.error("select --selftest, --collect, or --audit")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--candidate":
        label, raw_hex, outdir, runtime = sys.argv[2:]
        raw = binascii.unhexlify(raw_hex)
        collect_candidate(label, raw, outdir, runtime)
    else:
        main()
