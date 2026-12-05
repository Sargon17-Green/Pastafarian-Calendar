#!/usr/bin/env python3
"""Offline audit of the nine cells read before their first write in QA31CZ's final suffix.

This checks the four already-completed QA31CZ traces. It does not install or execute
PyFunge and does not create or rerun a Native test. The all-valid-input argument is
compositional: QA31CK validity ownership + QA31CL decimal-loop rank + QA31CM kernel
recurrence + QA31CP active signed-gate equivalence + QA31CU source composition.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
EXECUTION_HEAD = "4526a6bfbe79b0800b5a3994fd96efe52094c59c"
ACTIVE_SOURCE_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
ACTIVE_SOURCE_SHA256 = "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"
BASELINE_SOURCE_BLOB = "560d6aa5807a7f766213a33835cce85eab0fa40c"
PATCH_BLOB = "96690deb1360ec35ba64e997957b6b1a6cea64f2"
COUNT_REFERENCE_BLOB = "f941efc793c9eee4accf5d03873f8ed029b16725"
SAVE_REFERENCE_BLOB = "7b5e79aa6e2bfb636717cb018a3db6a13fb2bb44"
RUNTIME_SHA256 = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
FROZEN_SOURCE_COMMIT = "4644e9a42b091fec7ab05d0c4d9b5ff4c256b909"
TRACE_ZIP_SHA256 = "8897479c647ff4e967ec09b62db41fd9487e6fc6f5dcad6c695e9069bb7b3661"
FINAL_AUDIT_SHA256 = "3080784823e3550dd74e7d8265a1fd94694f0bac4660eeca1ab6ce12f5d09047"
MODULUS = 2**127 - 1
JOIN = (961, 1050)

CELLS = {
    "VALID": (19, 1696),
    "B": (23, 1697),
    "D": (29, 1698),
    "P": (31, 1699),
    "INC": (43, 1702),
    "DIFF": (47, 1703),
    "GAP": (59, 1705),
    "U": (61, 1706),
    "V": (67, 1707),
}
WRITER_IPS = {
    "VALID": (1332, 480),
    "B": (765, 1518),
    "D": (399, 195),
    "P": (100, 1512),
    "INC": (962, 480),
    "DIFF": (1041, 860),
    "GAP": (575, 959),
    "U": (1440, 575),
    "V": (1145, 204),
}
FIRST_READ_IPS = {
    "GAP": (860, 80),
    "DIFF": (1433, 1620),
    "U": (193, 195),
    "INC": (174, 195),
    "V": (385, 753),
    "P": (1038, 100),
    "B": (1337, 670),
    "D": (664, 1050),
    "VALID": (677, 765),
}
FIRST_WRITE_IPS = {
    "B": (765, 1518),
    "D": (399, 195),
    "P": (100, 1512),
    "GAP": (575, 959),
    "U": (1440, 575),
    "V": (1145, 204),
}
LABELS = (
    "positive_healthy",
    "positive_forced_mask33",
    "negative_healthy",
    "negative_forced_mask33",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_event(row, name, address):
    for event in row[5]:
        if event[0] == name and tuple(event[1]) == address:
            return event
    return None


def read_trace(archive: ZipFile, label: str):
    raw = archive.read(f"candidates/{label}/trace.jsonl.gz")
    with gzip.GzipFile(fileobj=__import__("io").BytesIO(raw), mode="rb") as stream:
        rows = [json.loads(line) for line in stream]
    return raw, rows


def expected_last_iteration(sign_c: int, magnitude_c: int,
                            sign_t: int, magnitude_t: int):
    valid = (
        sign_c in (0, 1) and sign_t in (0, 1)
        and (sign_c == 0 or magnitude_c > 0)
        and (sign_t == 0 or magnitude_t > 0)
    )
    if not valid:
        return {"VALID": 0, "iterations": None}
    if max(magnitude_c, magnitude_t) == 0:
        return {"VALID": 1, "iterations": 0}

    alpha, beta = 1 - 2 * sign_c, 1 - 2 * sign_t
    n = len(str(max(magnitude_c, magnitude_t)))
    place = 10 ** (n - 1)
    b, d = magnitude_c // place, magnitude_t // place
    low_c, low_t = magnitude_c % place, magnitude_t % place
    inc = place * (alpha * b + beta * d)
    diff = place * (alpha * b - beta * d)
    gap = alpha * low_c - beta * low_t
    u = (alpha * low_c + beta * low_t) % MODULUS
    v = (alpha * low_c - beta * low_t) % MODULUS
    return {
        "VALID": 1,
        "iterations": n,
        "B": b,
        "D": d,
        "P": place,
        "INC": inc,
        "DIFF": diff,
        "GAP": gap,
        "U": u,
        "V": v,
        "B_after_divide": b // 10,
        "D_after_divide": d // 10,
        "P_after_multiply": 10 * place,
        "sum_signed": alpha * magnitude_c + beta * magnitude_t,
        "difference_signed": alpha * magnitude_c - beta * magnitude_t,
        "low_c": low_c,
        "low_t": low_t,
    }



def verify_generic_algebra():
    checked = 0
    magnitudes = list(range(0, 100)) + [
        10**127 - 1, 10**127, MODULUS + 12345,
        10**300 + 9876543210123456789, 10**1000 + 10**500 + 17,
    ]
    for sign_c in (0, 1):
        for sign_t in (0, 1):
            for magnitude_c in magnitudes:
                for magnitude_t in magnitudes:
                    state = expected_last_iteration(sign_c, magnitude_c, sign_t, magnitude_t)
                    valid = ((sign_c == 0 or magnitude_c > 0) and
                             (sign_t == 0 or magnitude_t > 0))
                    require(state["VALID"] == int(valid), "generic VALID predicate")
                    if not valid:
                        continue
                    if max(magnitude_c, magnitude_t) == 0:
                        require(state["iterations"] == 0, "zero-iteration path")
                        continue
                    alpha, beta = 1 - 2 * sign_c, 1 - 2 * sign_t
                    require(0 <= state["B"] <= 9 and 0 <= state["D"] <= 9 and
                            (state["B"] != 0 or state["D"] != 0),
                            "last-iteration digit range/rank")
                    require(state["B_after_divide"] == state["D_after_divide"] == 0 and
                            state["P_after_multiply"] == 10 * state["P"],
                            "last-iteration termination")
                    require(state["GAP"] + state["DIFF"] ==
                            alpha * magnitude_c - beta * magnitude_t,
                            "generic exact difference identity")
                    require((state["U"] + state["INC"]) % MODULUS ==
                            (alpha * magnitude_c + beta * magnitude_t) % MODULUS,
                            "generic modular sum identity")
                    require((state["V"] + state["DIFF"]) % MODULUS ==
                            (alpha * magnitude_c - beta * magnitude_t) % MODULUS,
                            "generic modular difference identity")
                    checked += 1
    return checked


def trace_case(archive: ZipFile, label: str):
    raw, rows = read_trace(archive, label)
    receipt = json.loads(archive.read(f"candidates/{label}/candidate_receipt.json"))
    fields = list(map(int, archive.read(f"candidates/{label}/input.txt").split()))
    require(len(fields) == 4, f"{label}: input arity")
    sign_c, magnitude_c, sign_t, magnitude_t = fields
    expected = expected_last_iteration(*fields)
    require(expected["VALID"] == 1 and expected["iterations"] == 6,
            f"{label}: not the expected valid six-iteration witness")
    require(receipt["project_id"] == PROJECT and receipt["head"] == EXECUTION_HEAD,
            f"{label}: receipt project/HEAD")
    require(receipt["source"] == ACTIVE_SOURCE_BLOB and receipt["runtime"] == RUNTIME_SHA256,
            f"{label}: source/runtime pin")
    require(receipt["references"] == {
        "save": SAVE_REFERENCE_BLOB, "work_counts": COUNT_REFERENCE_BLOB
    }, f"{label}: independent reference pins")
    require(receipt["stage1_accepted"] is False, f"{label}: overclaims Stage 1")
    require(sha256(raw) == receipt["trace_sha256"], f"{label}: trace SHA")
    require(len(rows) == receipt["ticks"], f"{label}: trace tick count")

    joins = [row for row in rows if tuple(row[1][0]) == JOIN]
    require(len(joins) == 6, f"{label}: expected six JOIN visits")
    join = joins[-1]
    join_tick = join[0]
    require(join[4] and join[4][0][-1] == 5, f"{label}: final JOIN stack shape")

    observed = {}
    for name, address in CELLS.items():
        last_put = None
        first_get = None
        first_put_after_get = None
        for row in rows:
            if first_get is None:
                put = parse_event(row, "put", address)
                if put is not None:
                    last_put = (row, put)
            else:
                put = parse_event(row, "put", address)
                if put is not None and first_put_after_get is None:
                    first_put_after_get = (row, put)
            if row[0] > join_tick and first_get is None:
                get = parse_event(row, "get", address)
                if get is not None:
                    first_get = (row, get)
        require(last_put is not None and first_get is not None,
                f"{label}/{name}: missing last writer or suffix read")
        writer_row, writer_event = last_put
        read_row, read_event = first_get
        require(writer_row[0] < join_tick < read_row[0],
                f"{label}/{name}: writer/JOIN/reader order")
        require(chr(writer_row[3]) == "p" and chr(read_row[3]) == "g",
                f"{label}/{name}: wrong writer/reader opcode")
        require(tuple(writer_row[1][0]) == WRITER_IPS[name],
                f"{label}/{name}: last-writer source IP")
        require(tuple(read_row[1][0]) == FIRST_READ_IPS[name],
                f"{label}/{name}: first-read source IP")
        require(writer_event[2] == read_event[2],
                f"{label}/{name}: writer value differs from first suffix read")
        require(writer_event[2] == expected[name],
                f"{label}/{name}: last-writer value not derived from final-iteration invariant")

        write_record = None
        if first_put_after_get is not None:
            put_row, put_event = first_put_after_get
            require(put_row[0] > read_row[0] and chr(put_row[3]) == "p",
                    f"{label}/{name}: suffix write does not follow first read")
            require(tuple(put_row[1][0]) == FIRST_WRITE_IPS.get(name),
                    f"{label}/{name}: first suffix-writer source IP")
            write_record = {
                "tick": put_row[0], "ip": list(put_row[1][0]),
                "old": put_event[3], "new": put_event[2],
            }
        else:
            require(name in ("VALID", "INC", "DIFF"),
                    f"{label}/{name}: expected a later suffix write")

        observed[name] = {
            "last_writer": {
                "tick": writer_row[0], "ip": list(writer_row[1][0]),
                "opcode": "p", "value": writer_event[2],
            },
            "first_suffix_read": {
                "tick": read_row[0], "ip": list(read_row[1][0]),
                "opcode": "g", "value": read_event[2],
            },
            "first_suffix_write": write_record,
        }

    first_suffix_read_order = [
        name for name, item in sorted(observed.items(),
                                      key=lambda pair: pair[1]["first_suffix_read"]["tick"])
    ]
    expected_read_order = ["GAP", "DIFF", "U", "INC", "V", "P", "B", "D", "VALID"]
    require(first_suffix_read_order == expected_read_order,
            f"{label}: unexpected first suffix read order {first_suffix_read_order}")

    # The six suffix writes complete the last digit iteration and must satisfy
    # the recurrence already established by QA31CM and preserved by QA31CP.
    post = {
        "B": expected["B_after_divide"],
        "D": expected["D_after_divide"],
        "P": expected["P_after_multiply"],
        "GAP": expected["difference_signed"],
        "U": expected["sum_signed"] % MODULUS,
        "V": expected["difference_signed"] % MODULUS,
    }
    for name, value in post.items():
        put = observed[name]["first_suffix_write"]
        require(put is not None and put["new"] == value,
                f"{label}/{name}: final-iteration suffix write equation")
    for name in ("VALID", "INC", "DIFF"):
        require(observed[name]["first_suffix_write"] is None,
                f"{label}/{name}: unexpected suffix overwrite")

    digits_c = [(magnitude_c // (10 ** i)) % 10 for i in range(expected["iterations"])]
    digits_t = [(magnitude_t // (10 ** i)) % 10 for i in range(expected["iterations"])]
    alpha, beta = 1 - 2 * sign_c, 1 - 2 * sign_t
    all_increments = [(10 ** i) * (alpha * dc + beta * dt)
                      for i, (dc, dt) in enumerate(zip(digits_c, digits_t))]
    require(receipt["expected_increments"] == all_increments,
            f"{label}: full decimal increment receipt")
    expected_force_mask = 33 if "forced" in label else 0
    require(receipt["force_mask"] == expected_force_mask,
            f"{label}: exact intervention mask")
    return {
        "label": label,
        "input": fields,
        "join_tick": join_tick,
        "join_stack": join[4][0],
        "trace_steps": len(rows),
        "final_iteration": expected,
        "first_suffix_read_order": first_suffix_read_order,
        "cells": observed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace_zip", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", type=Path, help="optional active source file to rehash")
    args = parser.parse_args()
    if args.source is not None:
        source_bytes = args.source.read_bytes()
        git_blob = hashlib.sha1(b"blob %d\0" % len(source_bytes) + source_bytes).hexdigest()
        require(git_blob == ACTIVE_SOURCE_BLOB, "active source Git blob")
        require(sha256(source_bytes) == ACTIVE_SOURCE_SHA256, "active source SHA-256")

    archive_bytes = args.trace_zip.read_bytes()
    require(sha256(archive_bytes) == TRACE_ZIP_SHA256, "QA31CZ trace ZIP SHA-256")
    with ZipFile(args.trace_zip) as archive:
        require(archive.testzip() is None, "QA31CZ ZIP CRC")
        names = set(archive.namelist())
        require(len(names) == 78 and len(names) == len(archive.namelist()), "ZIP inventory")
        manifest = archive.read("SHA256SUMS").decode("ascii").splitlines()
        require(len(manifest) == 77, "final SHA256 manifest count")
        seen = set()
        for line in manifest:
            digest, name = line.split("  ", 1)
            name = name.removeprefix("./")
            require(name not in seen and name in names, "manifest duplicate/missing member")
            require(sha256(archive.read(name)) == digest, "manifest SHA-256: " + name)
            seen.add(name)
        require(seen == names - {"SHA256SUMS"}, "manifest coverage")
        require(archive.read("WORKFLOW_HEAD.txt").decode().strip() == EXECUTION_HEAD,
                "execution HEAD")
        require(archive.read("EXECUTION_COMMIT.txt").decode().strip() == EXECUTION_HEAD,
                "execution commit")
        require(archive.read("FROZEN_SOURCE_COMMIT.txt").decode().strip() == FROZEN_SOURCE_COMMIT,
                "frozen source commit")
        require(archive.read("COLLECTOR_EXIT_CODE.txt").strip() == b"0" and
                archive.read("AUDITOR_EXIT_CODE.txt").strip() == b"0" and
                archive.read("DOCKER_BUILD_EXIT_CODE.txt").strip() == b"0",
                "QA31CZ exit codes")
        require(archive.read("pyfunge-0.5rc2.tar.gz") == b"",
                "expected empty bind-mount placeholder was modified")
        audit_bytes = archive.read("final_audit.json")
        require(sha256(audit_bytes) == FINAL_AUDIT_SHA256, "independent final audit SHA")
        audit = json.loads(audit_bytes)
        require(audit["project_id"] == PROJECT and audit["head"] == EXECUTION_HEAD and
                audit["overall_pass"] is True and audit["stage1_accepted"] is False and
                audit["candidate_runs"] == 4 and audit["reference_invocations"] == 8 and
                audit["reference_outputs_verified"] == 8,
                "QA31CZ independent audit scope/result")
        receipts = json.loads(archive.read("reference_receipts.json"))
        require(len(receipts) == 8 and all(x["exit_code"] == 0 for x in receipts),
                "eight independent Native reference receipts")
        cases = [trace_case(archive, label) for label in LABELS]

    generic_samples = verify_generic_algebra()

    # Forced opposite-arm interventions must leave the nine-cell final-iteration
    # state unchanged; only the stack accumulator/derived first two and fourth
    # output fields differ in the QA31CZ causal witness.
    for healthy, forced in ((cases[0], cases[1]), (cases[2], cases[3])):
        require(healthy["final_iteration"] == forced["final_iteration"],
                "forced arm changed the nine-cell invariant state")
        for name in CELLS:
            require(healthy["cells"][name]["last_writer"]["value"] ==
                    forced["cells"][name]["last_writer"]["value"],
                    "forced arm changed a suffix input cell")

    result = {
        "schema": "qa31cz-last-iteration-inputs-v1",
        "project_id": PROJECT,
        "execution_head": EXECUTION_HEAD,
        "active_source_blob": ACTIVE_SOURCE_BLOB,
        "active_source_sha256": ACTIVE_SOURCE_SHA256,
        "baseline_source_blob": BASELINE_SOURCE_BLOB,
        "signed_increment_patch_blob": PATCH_BLOB,
        "count_reference_blob": COUNT_REFERENCE_BLOB,
        "save_reference_blob": SAVE_REFERENCE_BLOB,
        "runtime_sha256": RUNTIME_SHA256,
        "frozen_source_commit": FROZEN_SOURCE_COMMIT,
        "trace_zip_sha256": TRACE_ZIP_SHA256,
        "final_audit_sha256": FINAL_AUDIT_SHA256,
        "new_native_runs": 0,
        "native_replay_performed": False,
        "trace_steps": sum(c["trace_steps"] for c in cases),
        "generic_algebra_samples": generic_samples,
        "cases": cases,
        "generic_valid_nonzero_invariant": {
            "domain": "signC,signT in {0,1}; sign=1 requires magnitude>0; magnitudes are unbounded nonnegative integers; max(mC,mT)>0",
            "n": "decimal digit count of max(mC,mT)",
            "P": "10^(n-1)",
            "B": "floor(mC/P)",
            "D": "floor(mT/P)",
            "alpha": "1-2*signC",
            "beta": "1-2*signT",
            "INC": "P*(alpha*B+beta*D)",
            "DIFF": "P*(alpha*B-beta*D)",
            "GAP": "alpha*(mC mod P)-beta*(mT mod P)",
            "U": "(alpha*(mC mod P)+beta*(mT mod P)) mod (2^127-1)",
            "V": "(alpha*(mC mod P)-beta*(mT mod P)) mod (2^127-1)",
            "VALID": 1,
            "last_iteration_exit": "B//10=0; D//10=0; P'=10P",
            "post_update_equalities": [
                "GAP+DIFF=alpha*mC-beta*mT",
                "(U+INC) mod M=(alpha*mC+beta*mT) mod M",
                "(V+DIFF) mod M=(alpha*mC-beta*mT) mod M",
            ],
            "M": MODULUS,
        },
        "separate_paths": {
            "zero_iteration": "max(mC,mT)=0; no last iteration; separately covered by QA31CP zero-loop control and QA31CT both-zero valid Native case",
            "invalid_input": "VALID=0; bypasses arithmetic loop; separately covered by QA31CK validity owner, QA31CT six semantic invalids, and QA31CR nine raw-negative lexical probes",
        },
        "composition": {
            "QA31CK": "all 36 sign/magnitude classes establish VALID owner and first gate",
            "QA31CL": "rank max(B,D) decreases under decimal quotient; n iterations for max>0; zero iterations iff both magnitudes zero",
            "QA31CM": "source-derived per-iteration equations for B,D,P,INC,DIFF,GAP,U,V and output contracts",
            "QA31CP": "active signed-increment replacement preserves S+INC for z<0,z=0,z>0 and has no external arithmetic alias",
            "QA31CU": "pinned patch/source composition; QA31CT semantic-domain result remains non-acceptance evidence",
            "QA31CZ": "four physical traces and eight independent reference receipts; final suffix reads nine cells before their first suffix writes",
        },
        "stage1_accepted": False,
    }
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"QA31CZ last-iteration input ownership PASS | {len(cases)} traces | "
          f"{result['trace_steps']} physical steps | 9 cells | "
          f"{generic_samples} generic algebra samples | no Native replay | Stage1 NOT_ACCEPTED")


if __name__ == "__main__":
    main()
