#!/usr/bin/env python3
"""Focused Native NARS2000 proof of the PostStirSavedTotal runtime helper. Never Stage1 acceptance."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib

from lx_workspace_probe import make_canary
from stage01_authorized_source import (
    SOURCE_COMMIT, HELPER_LINES, _codes, _nested_fx_expression,
    fx_definition_lines, load_locked_sources,
)

EXPECTED_INPUT = (
    158647627791824705753458596359979774258,
    53737453411033753933621896344530133343,
    5850566851108052745653019732167070087,
    121053834370018962014234508229559060928,
    77488486037977078204305482951744071156,
    24212665747035624126930420082272675784,
)
EXPECTED_SAVED = 100708267288059713314829316268484574251
EXPECTED_RANK = 491
EXPECTED_ORDER = [5, 1, 3, 6, 2, 4]
REFERENCE_RUN_ID = 46506120904
REFERENCE_ARTIFACT_ID = 15420742148
REFERENCE_ARTIFACT_ZIP_SHA256 = "d899451d6072ff1bace635f7b73d1747eb613f8598225f0e7e1ee0af554e0aae"
MARKER = (
    "APL_GERMAN_POSTSTIR_RUNTIME_HELPER_DIAGNOSTIC_V1"
    f"|SOURCE={SOURCE_COMMIT}|REFERENCE_RUN={REFERENCE_RUN_ID}"
    "|HELPER=PostStirSavedTotal|CALL=PostStirSavedSum|STAGE01=NOT_ACCEPTED"
)
ORDER = (
    "OracleInit", "RegularMod", "Save", "BuildStones",
    "Factorial", "PermutationUnrank1", "PostStirSavedSum", "GateReset",
)
LAYOUT = {
    "OracleInit": (4, 43, "OracleInit;postStirSavedTotalName"),
    "RegularMod": (64, 66, "z←d RegularMod x"),
    "Save": (68, 70, "z←Save x"),
    "BuildStones": (107, 120, "z←BuildStones;table;i;old;nw;nb;ns;nm;nr"),
    "Factorial": (161, 166, "z←Factorial n;i"),
    "PermutationUnrank1": (168, 185, "z←PermutationUnrank1 rank1;rank0;remaining;result;slots;block;q;chosen"),
    "PostStirSavedSum": (228, 231, "z←PostStirSavedSum args;bowls;stir"),
    "GateReset": (418, 421, "GateReset"),
}
WRITE_LINES = [
    "z←QAS01Write value;unused",
    "  unused←((,value),⎕UCS 10) ⎕NAPPEND QAS01Tie",
    "  z←1",
]
LOG_LINES = [
    "z←label QAS01LogEC ec;status",
    "  status←⊃ec[1]",
    "  QAS01Write (label,'_EC=' , ⍕status)",
    "  QAS01Write (label,'_ET=' , ⍕⊃ec[2])",
    "  :If status∊1 2",
    "      QAS01Write (label,'_PAYLOAD=' , ⍕⊃ec[3])",
    "  :Else",
    "      QAS01Write (label,'_PAYLOAD=NOT_RETURNED')",
    "  :EndIf",
    "  z←1",
]


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def select_functions(loaded: dict) -> dict:
    found = {b["name"]: b for b in loaded["blocks"]}
    selected = {}
    for name in ORDER:
        if name not in found:
            raise ValueError("LOCKED_FUNCTION_MISSING:" + name)
        block = found[name]
        start, end, header = LAYOUT[name]
        if (
            block["path"] != "src/normative_oracle.apl"
            or block["start_line"] != start
            or block["end_line"] != end
            or fx_definition_lines(block)[0] != header
        ):
            raise ValueError("LOCKED_FUNCTION_ANCHOR_MISMATCH:" + name)
        selected[name] = block

    oracle = "\n".join(fx_definition_lines(selected["OracleInit"]))
    saved = "\n".join(fx_definition_lines(selected["PostStirSavedSum"]))
    if (
        "postStirSavedTotalName←⎕FX (⊂'z←PostStirSavedTotal x'),(⊂'  z←+/⊃x')" not in oracle
        or ":If ~'PostStirSavedTotal'≡postStirSavedTotalName" not in oracle
        or "bowls←⊃args[1] ⋄ stir←args[2]" not in saved
        or "z←Save ((⍎'PostStirSavedTotal bowls')+(149×stir))" not in saved
        or "bowls←⊃⊃args[1]" in saved
    ):
        raise ValueError("RUNTIME_HELPER_SOURCE_CONTRACT_MISMATCH")
    return selected


def runtime_main_definition() -> list[str]:
    old = " ".join(f"{value}x" for value in EXPECTED_INPUT)
    return [
        "z←QAS01RuntimeHelperMain;initEC;sumEC;rankEC;orderEC;old",
        "  QAS01Write 'SOURCE_COMMIT=" + SOURCE_COMMIT + "'",
        "  QAS01Write 'REFERENCE_RUN_ID=" + str(REFERENCE_RUN_ID) + "'",
        "  initEC←⎕EC 'OracleInit'",
        "  'ORACLE_INIT' QAS01LogEC initEC",
        "  QAS01Write 'HELPER_NC=' , ⍕⎕NC 'PostStirSavedTotal'",
        "  :If (⊃initEC[1])∊1 2",
        f"      old←{old}",
        "      sumEC←⎕EC 'QAS01Saved←PostStirSavedSum ((⊂old),(⊂1))'",
        "      'POSTSTIR_SAVED_SUM' QAS01LogEC sumEC",
        "      :If (⊃sumEC[1])∊1 2",
        "          QAS01Write 'SAVED_SHAPE=' , ⍕⍴QAS01Saved",
        "          QAS01Write 'SAVED_VALUE=' , ⍕QAS01Saved",
        f"          QAS01Write 'SAVED_EXPECTED_MATCH=' , ⍕QAS01Saved≡{EXPECTED_SAVED}x",
        "          rankEC←⎕EC 'QAS01Rank←1+(720 RegularMod (QAS01Saved-1))'",
        "          'RANK' QAS01LogEC rankEC",
        "          :If (⊃rankEC[1])∊1 2",
        "              QAS01Write 'RANK_VALUE=' , ⍕QAS01Rank",
        "              orderEC←⎕EC 'QAS01Order←PermutationUnrank1 QAS01Rank'",
        "              'ORDER' QAS01LogEC orderEC",
        "              :If (⊃orderEC[1])∊1 2",
        "                  QAS01Write 'ORDER_SHAPE=' , ⍕⍴QAS01Order",
        "                  QAS01Write 'ORDER_VALUE=' , ⍕QAS01Order",
        "              :EndIf",
        "          :EndIf",
        "      :EndIf",
        "  :Else",
        "      QAS01Write 'POSTSTIR_SAVED_SUM_SKIPPED=ORACLE_INIT_FAILED'",
        "  :EndIf",
        "  z←1",
    ]


def build_candidate(
    raw_workspace: bytes,
    repo_root: pathlib.Path,
    values_path: str,
    marker_path: str,
) -> tuple[bytes, dict]:
    loaded = load_locked_sources(repo_root)
    blocks = select_functions(loaded)
    main_lines = runtime_main_definition()

    write_fx = "⎕FX " + _nested_fx_expression(WRITE_LINES)
    log_fx = "⎕FX " + _nested_fx_expression(LOG_LINES)
    fix_fx = "⎕FX " + _nested_fx_expression(HELPER_LINES)
    main_fx = "⎕FX " + _nested_fx_expression(main_lines)

    parts = [
        "⎕IO←1 ⋄ ⎕CT←0",
        f"QAS01Tie←(⎕UCS {_codes(values_path)}) ⎕NCREATE 0",
        "QAS01WriteName←" + write_fx,
        "QAS01LogECName←" + log_fx,
        "QAS01Write 'WRITE_HELPER_FX=' , ⍕QAS01WriteName",
        "QAS01Write 'LOG_HELPER_FX=' , ⍕QAS01LogECName",
        "QAS01Write 'SOURCE_COMMIT=" + SOURCE_COMMIT + "'",
        "QAS01Write 'REFERENCE_RUN_ID=" + str(REFERENCE_RUN_ID) + "'",
        "Stage01FXCount←0",
        "QAS01Stage01FixName←" + fix_fx,
        "QAS01Write 'STAGE01_FIX_HELPER=' , ⍕QAS01Stage01FixName",
    ]
    for name in ORDER:
        fx = (
            f"(⎕UCS {_codes(name)}) Stage01Fix "
            + _nested_fx_expression(fx_definition_lines(blocks[name]))
        )
        variable = "QAS01FX_" + name
        parts.extend([
            f"{variable}←⎕EC ⎕UCS {_codes(fx)}",
            f"'{name}_FX' QAS01LogEC {variable}",
            f":If (⊃{variable}[1])∊1 2",
            ":Else",
            "  ⎕ERROR 'LOCKED_FUNCTION_FX_FAILED'",
            ":EndIf",
        ])
    parts.extend([
        "QAS01Write 'FX_COUNT=' , ⍕Stage01FXCount",
        "QAS01RuntimeMainCompileEC←⎕EC ⎕UCS " + _codes("QAS01RuntimeMainName←" + main_fx),
        "'RUNTIME_MAIN_COMPILE' QAS01LogEC QAS01RuntimeMainCompileEC",
        "QAS01RuntimeMainCallEC←⎕EC 'QAS01RuntimeHelperMain'",
        "'RUNTIME_MAIN_CALL' QAS01LogEC QAS01RuntimeMainCallEC",
    ])

    body = " ⋄ ".join(parts)
    top_level = (
        "QAS01OuterEC←⎕EC ⎕UCS " + _codes(body)
        + " ⋄ QAS01Write 'OUTER_EC=' , ⍕⊃QAS01OuterEC[1]"
        + " ⋄ QAS01Write 'OUTER_ET=' , ⍕⊃QAS01OuterEC[2]"
        + " ⋄ QAS01Write 'OUTER_PAYLOAD=' , ⍕⊃QAS01OuterEC[3]"
        + f" ⋄ (⎕UCS {_codes(MARKER)}) ⎕NAPPEND ((⎕UCS {_codes(marker_path)}) ⎕NCREATE 0)"
    )
    outer = "⎕EC ⎕UCS " + _codes(top_level)

    base, meta = make_canary(raw_workspace, marker_path, mode="display")
    serialized = outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if (
        serialized.replace("{diamond}", "⋄").replace("{quad}", "⎕") != outer
        or not serialized.isascii()
        or "'" in serialized
        or '"' in serialized
    ):
        raise ValueError("LX_SERIALIZATION_CONTRACT_FAILED")

    gid = meta["lx_new_global"]
    prefix = f":{gid}=V C "
    before = base.decode("cp1252").splitlines(keepends=True)
    after = list(before)
    hits = []
    for index, line in enumerate(after):
        if line.startswith(prefix):
            ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
            after[index] = f":{gid}=V C {len(outer)} 1 {len(outer)} '{serialized}'" + ending
            hits.append(index)
    if len(hits) != 1:
        raise ValueError("LX_GLOBAL_NOT_UNIQUE")
    candidate = "".join(after).encode("cp1252")
    reverse = list(after)
    reverse[hits[0]] = before[hits[0]]
    if "".join(reverse).encode("cp1252") != base:
        raise ValueError("NONLOCAL_WORKSPACE_MUTATION")

    functions = [{
        "name": name,
        "path": blocks[name]["path"],
        "start_line": blocks[name]["start_line"],
        "end_line": blocks[name]["end_line"],
        "definition_sha256": sha("\n".join(fx_definition_lines(blocks[name])).encode("utf-8")),
    } for name in ORDER]
    receipt = {
        "schema": "APL_GERMAN_POSTSTIR_RUNTIME_HELPER_CANDIDATE_V1",
        "status": "GENERATED_NOT_NATIVE_VALIDATED",
        "stage01": "NOT_ACCEPTED",
        "native_executed": False,
        "source_commit": SOURCE_COMMIT,
        "source_manifest_sha256": loaded["manifest"]["manifest_sha256"],
        "qa_commit": os.environ.get("GITHUB_SHA", "LOCAL_NOT_GITHUB"),
        "reference_run_id": REFERENCE_RUN_ID,
        "reference_artifact_id": REFERENCE_ARTIFACT_ID,
        "reference_artifact_zip_sha256": REFERENCE_ARTIFACT_ZIP_SHA256,
        "function_count": len(functions),
        "function_names": list(ORDER),
        "functions": functions,
        "runtime_helper_name": "PostStirSavedTotal",
        "runtime_helper_definition": ["z←PostStirSavedTotal x", "  z←+/⊃x"],
        "runtime_call_expression": "⍎'PostStirSavedTotal bowls'",
        "expected_input": list(EXPECTED_INPUT),
        "expected_saved": str(EXPECTED_SAVED),
        "expected_rank": EXPECTED_RANK,
        "expected_order": EXPECTED_ORDER,
        "original_stage01_tests_executed": False,
        "original_stage01_acceptance_token_present": False,
        "stage01_acceptance": "NOT_REQUESTED",
        "values_path": values_path,
        "marker_path": marker_path,
        "marker_token": MARKER,
        "workspace_source_sha256": meta["input_sha256"],
        "candidate_sha256": sha(candidate),
        "outer_lx_sha256": sha(outer.encode("utf-8")),
        "outer_lx_characters": len(outer),
        "serialized_workspace_characters": len(serialized),
        "lx_previous_global": meta["lx_previous_global"],
        "lx_new_global": gid,
    }
    return candidate, receipt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=pathlib.Path, required=True)
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--candidate", type=pathlib.Path, required=True)
    parser.add_argument("--receipt", type=pathlib.Path, required=True)
    parser.add_argument("--values", required=True)
    parser.add_argument("--marker", required=True)
    args = parser.parse_args()

    candidate, receipt = build_candidate(
        args.source.read_bytes(),
        args.repo_root.resolve(),
        args.values,
        args.marker,
    )
    args.candidate.parent.mkdir(parents=True, exist_ok=True)
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    args.candidate.write_bytes(candidate)
    args.receipt.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("POSTSTIR_RUNTIME_HELPER_CANDIDATE " + receipt["candidate_sha256"])
    print("STAGE01=NOT_ACCEPTED")


if __name__ == "__main__":
    main()
