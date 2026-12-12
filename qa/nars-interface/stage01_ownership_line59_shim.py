#!/usr/bin/env python3
"""QA-only runtime scalar shim for the two empty-state predicates; never Stage 1 acceptance."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import re
import sys

import stage01_authorized_import as base
from stage01_authorized_source import SOURCE_COMMIT, fx_definition_lines, load_locked_sources
from stage01_fx_prefix_probe import nested_fx_expression

def _singleton_boolean_shim(name: str, target: str) -> tuple[str, ...]:
    # NARS monadic disclose is Mix, not First. Reject all but the
    # observed simple singleton Boolean vector, including nested values.
    return (
        f"z←{name} ctx;raw",
        f"  raw←{target} ctx",
        "  :If 1≠≢⍴raw",
        "      ⎕ERROR 'QA: Bool Rang'",
        "  :EndIf",
        "  :If ~(,1)≡⍴raw",
        "      ⎕ERROR 'QA: Bool Form'",
        "  :EndIf",
        "  :If 110≠⎕DR raw",
        "      ⎕ERROR 'QA: Bool Typ'",
        "  :EndIf",
        "  :If ~∧/raw∊0 1",
        "      ⎕ERROR 'QA: Bool Wert'",
        "  :EndIf",
        "  z←↑raw",
        "  :If (0≠≢⍴z)∨110≠⎕DR z",
        "      ⎕ERROR 'QA: Bool Skalar'",
        "  :EndIf",
        "  :If ~(,z)≡raw",
        "      ⎕ERROR 'QA: Bool Identitaet'",
        "  :EndIf",
    )

PENDING_SHIM_LINES = _singleton_boolean_shim("QAS01PendingScalarIsEmpty", "MonsterBasePendingIsEmpty")
ROLLBACK_SHIM_LINES = _singleton_boolean_shim("QAS01RollbackScalarIsEmpty", "MonsterBaseRollbackIsEmpty")
GUARD_RECEIPT_LINES = [
    "prefix QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_EC=',,⍕⊃ec[1]",
    "  QAS01TracePV prefix,'_ET=',,⍕⊃ec[2]",
    "  QAS01TracePV prefix,'_PAYLOAD_DR=',,⍕⎕DR ⊃ec[3]",
    "  QAS01TracePV prefix,'_PAYLOAD_SHAPE=',,⍕⍴⊃ec[3]",
    "  QAS01TracePV prefix,'_END'"
]
LABEL_ISOLATION_LINES = [
    "prefix QAS01LabelIsolation args;ec;label;cond;ucs;payload;depth;dr;rank;shape",
    "  label←''",
    "  cond←0",
    "  ucs←⍳0",
    "  payload←''",
    "  depth←¯1",
    "  dr←¯1",
    "  rank←¯1",
    "  shape←⍳0",
    "  QAS01TracePV prefix,'_CONDITION_EXTRACT_BEGIN'",
    "  ec←⎕EC 'cond←⊃args[1]'",
    "  (prefix,'_CONDITION_EXTRACT') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_CONDITION_DEPTH_BEGIN'",
    "  ec←⎕EC 'depth←≡cond'",
    "  (prefix,'_CONDITION_DEPTH') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_CONDITION_DEPTH_VALUE=',,⍕depth",
    "  QAS01TracePV prefix,'_CONDITION_DR_BEGIN'",
    "  ec←⎕EC 'dr←⎕DR cond'",
    "  (prefix,'_CONDITION_DR') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_CONDITION_DR_VALUE=',,⍕dr",
    "  QAS01TracePV prefix,'_LABEL_EXTRACT_BEGIN'",
    "  ec←⎕EC 'label←⊃args[2]'",
    "  (prefix,'_LABEL_EXTRACT') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_DEPTH_BEGIN'",
    "  ec←⎕EC 'depth←≡label'",
    "  (prefix,'_LABEL_DEPTH') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_DEPTH_VALUE=',,⍕depth",
    "  QAS01TracePV prefix,'_LABEL_DR_BEGIN'",
    "  ec←⎕EC 'dr←⎕DR label'",
    "  (prefix,'_LABEL_DR') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_DR_VALUE=',,⍕dr",
    "  QAS01TracePV prefix,'_LABEL_RANK_BEGIN'",
    "  ec←⎕EC 'rank←≢⍴label'",
    "  (prefix,'_LABEL_RANK') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_RANK_VALUE=',,⍕rank",
    "  QAS01TracePV prefix,'_LABEL_SHAPE_BEGIN'",
    "  ec←⎕EC 'shape←⍴label'",
    "  (prefix,'_LABEL_SHAPE') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_SHAPE_VALUE=',,⍕shape",
    "  QAS01TracePV prefix,'_LABEL_CONVERT_BEGIN'",
    "  ec←⎕EC 'ucs←⎕UCS label'",
    "  (prefix,'_LABEL_CONVERT') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_FORMAT_BEGIN'",
    "  ec←⎕EC 'payload←,⍕ucs'",
    "  (prefix,'_LABEL_FORMAT') QAS01GuardReceipt ec",
    "  QAS01TracePV prefix,'_LABEL_APPEND_BEGIN'",
    "  ec←⎕EC 'QAS01TracePV prefix,''_LABEL_UCS='',payload'",
    "  (prefix,'_LABEL_APPEND') QAS01GuardReceipt ec",
    # Re-extract directly, exactly as the locked AssertTrue does. A failed
    # guarded assignment must never turn a default value into proof.
    "  cond←⊃args[1]",
    "  label←⊃args[2]",
    "  :If (0≠≢⍴cond)∨110≠⎕DR cond",
    "      ⎕ERROR 'QA: Bedingung nicht skalar-boolesch'",
    "  :EndIf",
    "  :If ~cond∊0 1",
    "      ⎕ERROR 'QA: Bedingung nicht boolesch'",
    "  :EndIf",
    "  :If (1≠≢⍴label)∨1611≠⎕DR label",
    "      ⎕ERROR 'QA: Beschriftung nicht einfacher Zeichenvektor'",
    "  :EndIf",
    "  :If prefix≡'DIRECT_L59'",
    "      :If ~label≡'Nach erfolgreicher Bestätigung bleibt kein ausstehender Zustand zurück'",
    "          ⎕ERROR 'QA: Beschriftung 59 abweichend'",
    "      :EndIf",
    "  :ElseIf prefix≡'DIRECT_L60'",
    "      :If ~label≡'Nach erfolgreicher Bestätigung bleibt keine Wiederherstellungskopie zurück'",
    "          ⎕ERROR 'QA: Beschriftung 60 abweichend'",
    "      :EndIf",
    "  :ElseIf prefix≡'DIRECT_L73'",
    "      :If ~label≡'Auch nach erfolgreicher Wiederholung bleibt kein ausstehender Zustand zurück'",
    "          ⎕ERROR 'QA: Beschriftung 73 abweichend'",
    "      :EndIf",
    "  :ElseIf prefix≡'DIRECT_L74'",
    "      :If ~label≡'Auch nach erfolgreicher Wiederholung bleibt keine Wiederherstellungskopie zurück'",
    "          ⎕ERROR 'QA: Beschriftung 74 abweichend'",
    "      :EndIf",
    "  :ElseIf prefix≡'DIRECT_L79'",
    "      :If ~label≡'Ein fehlgeschlagener Wiederholungsversuch kann keinen ausstehenden Zustand in den Aufrufer lecken'",
    "          ⎕ERROR 'QA: Beschriftung 79 abweichend'",
    "      :EndIf",
    "  :ElseIf prefix≡'DIRECT_L80'",
    "      :If ~label≡'Ein fehlgeschlagener Wiederholungsversuch kann keine Wiederherstellungskopie in den Aufrufer lecken'",
    "          ⎕ERROR 'QA: Beschriftung 80 abweichend'",
    "      :EndIf",
    "  :Else",
    "      ⎕ERROR 'QA: Unbekannte Zeile'",
    "  :EndIf",
    "  :If ~ucs≡⎕UCS label",
    "      ⎕ERROR 'QA: Unicode abweichend'",
    "  :EndIf",
    "  QAS01TracePV prefix,'_SIMPLE_ARGS_VERIFIED'",
    "  QAS01TracePV prefix,'_CAPTURE_COMPLETE'"
]
# Owner-authorized one-run isolation; no source or assertion mutation.
DIAGNOSTIC_INSERTION_ANCHOR = "QAS01OwnershipDiagEC←⎕EC 'QAS01OwnershipTraceMain'"
SHIM_INSERTION_ANCHOR = "QAS01OwnershipTraceName←''"
SETUP_PREFIX = "QAS01OwnershipSetupEC←⎕EC ⎕UCS "
# Ein einzelner geklammerter Text bildet in APL keinen verschachtelten Strang.
# Drei eigene Zeilen bewahren die Ausgabe und beide Aufrufgrenzen.
SCHLUSS = ("  QAS01T 'O065S'", "  ⎕←'BESITZTESTS PASS'", "  QAS01T 'O065E'")
SCHLUSS_ALT = "  " + " ⋄ ".join(zeile.strip() for zeile in SCHLUSS)
VERKETTUNG = "QAS01OwnershipTraceDef←" + ",".join(f"QAS01OwnershipTracePart{i:02d}" for i in range(9))


def _codes(value: str) -> str:
    return base._codes(value)


def _decode_codes(value: str) -> str:
    tokens = value.split()
    if not tokens or any(not token.isdecimal() for token in tokens):
        raise ValueError("SCALAR_SHIM_UCS_PAYLOAD_INVALID")
    try:
        return "".join(chr(int(token)) for token in tokens)
    except (ValueError, OverflowError) as exc:
        raise ValueError("SCALAR_SHIM_UCS_CODEPOINT_INVALID") from exc


def decode_transport_text(raw: str, witness: str) -> tuple[list[int], list[int]]:
    """Unabhängige strikte Dekodierung der Rang-/Form-/UCS-Hülle."""
    values = [int(token) for token in raw.split()]
    proof = [int(token) for token in witness.split()]
    if not values or values[0] != 8000001 or values.count(8000001) != 1 or values.count(8000002) != 1:
        raise ValueError("TRANSPORT_ENVELOPE_MARKERS")
    delimiter = values.index(8000002)
    shape, codes = values[1:delimiter], values[delimiter+1:]
    if any(n < 0 for n in shape) or math.prod(shape) != len(codes):
        raise ValueError("TRANSPORT_ENVELOPE_SHAPE")
    if any(not 0 <= n <= 0x10ffff or 0xd800 <= n <= 0xdfff for n in codes):
        raise ValueError("TRANSPORT_ENVELOPE_UCS")
    if not proof or proof[0] != len(codes) or proof[1:] != codes:
        raise ValueError("TRANSPORT_ENVELOPE_WITNESS_MISMATCH")
    return shape, codes


def scalar_shim_header(qa_commit: str) -> str:
    return (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE59_SCALAR_SHIM_DIRECT_ARGS_V2|SOURCE={SOURCE_COMMIT}"
        f"|QA={qa_commit}|SCOPE=DIAGNOSTIC_ONLY|PATCH=GUARDED_SINGLETON_FIRST_EXPLICIT_CAT"
        "|WRAPPERS=QAS01PendingScalarIsEmpty,QAS01RollbackScalarIsEmpty"
        "|TARGETS=MonsterBasePendingIsEmpty,MonsterBaseRollbackIsEmpty|"
    )


def scalar_shim_program(qa_commit: str) -> str:
    header = scalar_shim_header(qa_commit)
    return " ⋄ ".join((
        "QAS01PendingShimDef←" + nested_fx_expression(list(PENDING_SHIM_LINES)),
        "QAS01PendingShimFXResult←0",
        "QAS01PendingShimFXEC←⎕EC 'QAS01PendingShimFXResult←⎕FX QAS01PendingShimDef'",
        "QAS01RollbackShimDef←" + nested_fx_expression(list(ROLLBACK_SHIM_LINES)),
        "QAS01RollbackShimFXResult←0",
        "QAS01RollbackShimFXEC←⎕EC 'QAS01RollbackShimFXResult←⎕FX QAS01RollbackShimDef'",
        "QAS01GuardReceiptDef←" + nested_fx_expression(list(GUARD_RECEIPT_LINES)),
        "QAS01GuardReceiptFXEC←⎕EC 'QAS01GuardReceiptFXResult←⎕FX QAS01GuardReceiptDef'",
        "QAS01LabelIsolationDef←" + nested_fx_expression(list(LABEL_ISOLATION_LINES)),
        "QAS01LabelIsolationFXEC←⎕EC 'QAS01LabelIsolationFXResult←⎕FX QAS01LabelIsolationDef'",
        "QAS01TracePV 'LABEL_ISOLATION_GUARD_FX=' , ,⍕QAS01GuardReceiptFXEC",
        "QAS01TracePV 'LABEL_ISOLATION_FX=' , ,⍕QAS01LabelIsolationFXEC",
        "QAS01TracePV ⎕UCS " + _codes(header),
        "QAS01TracePV 'PENDING_SHIM_FX_EC=' , ,⍕QAS01PendingShimFXEC",
        "QAS01TracePV 'ROLLBACK_SHIM_FX_EC=' , ,⍕QAS01RollbackShimFXEC",
        "QAS01TracePV 'PENDING_SHIM_FX_RESULT=' , ,⍕QAS01PendingShimFXResult",
        "QAS01TracePV 'ROLLBACK_SHIM_FX_RESULT=' , ,⍕QAS01RollbackShimFXResult",
        "QAS01TracePV 'PENDING_SHIM_NC=' , ,⍕⎕NC 'QAS01PendingScalarIsEmpty'",
        "QAS01TracePV 'ROLLBACK_SHIM_NC=' , ,⍕⎕NC 'QAS01RollbackScalarIsEmpty'",
        "QAS01TracePV 'PENDING_TARGET_NC=' , ,⍕⎕NC 'MonsterBasePendingIsEmpty'",
        "QAS01TracePV 'ROLLBACK_TARGET_NC=' , ,⍕⎕NC 'MonsterBaseRollbackIsEmpty'",
        "QAS01TracePV 'PENDING_SHIM_APPLIED=' , ,⍕0<⎕NC 'QAS01PendingScalarIsEmpty'",
        "QAS01TracePV 'ROLLBACK_SHIM_APPLIED=' , ,⍕0<⎕NC 'QAS01RollbackScalarIsEmpty'",
    ))


def _apply_trace_rewrites(setup: str, base_receipt: dict) -> tuple[str, list[str], list[tuple[str, str]]]:
    rewrites = [tuple(item) for item in base_receipt.get("scalar_shim_trace_rewrites", [])]
    updated_probe_lines = list(base_receipt.get("ownership_line59_probe_lines", []))
    if not rewrites:
        for index, line in enumerate(updated_probe_lines):
            if " , ⍕" in line:
                updated_probe_lines[index] = line.replace(" , ⍕", " , ,⍕", 1)
                rewrites.append((line, updated_probe_lines[index]))
    for original_line, updated_line in rewrites:
        original_codes = _codes(original_line)
        if setup.count(original_codes) != 1:
            raise ValueError("SCALAR_SHIM_TRACE_REWRITE_ANCHOR_NOT_UNIQUE")
        setup = setup.replace(original_codes, _codes(updated_line), 1)
    return setup, updated_probe_lines, rewrites


def patch_workspace_candidate(
    candidate_bytes: bytes, base_receipt: dict, qa_commit: str
) -> tuple[bytes, dict]:
    """Inject the runtime-only shim into the nested setup expression, with exact reverse-diff."""
    text = candidate_bytes.decode("cp1252")
    lines = text.splitlines(keepends=True)
    long_globals = []
    for index, line in enumerate(lines):
        match = re.fullmatch(r"(:\d+)=V C (\d+) 1 (\d+) '(.*)'(\r\n|\n)?", line)
        if match and len(match.group(4)) > 500000:
            long_globals.append((index, match))
    if len(long_globals) != 1:
        raise ValueError("SCALAR_SHIM_LX_GLOBAL_NOT_UNIQUE")

    line_index, match = long_globals[0]
    global_name = match.group(1)
    serialized = match.group(4)
    ending = match.group(5) or ""
    outer = serialized.replace("{quad}", "⎕").replace("{diamond}", "⋄")
    if outer.replace("⎕", "{quad}").replace("⋄", "{diamond}") != serialized:
        raise ValueError("SCALAR_SHIM_LX_ESCAPE_NOT_REVERSIBLE")
    if len(outer) != int(match.group(2)) or match.group(2) != match.group(3):
        raise ValueError("SCALAR_SHIM_LX_LENGTH_LOCK_FAILED")

    parts = outer.split(" ⋄ ")
    setup_matches = []
    for index, part in enumerate(parts):
        if not part.startswith("⎕EC ⎕UCS "):
            continue
        decoded = _decode_codes(part[len("⎕EC ⎕UCS "):])
        if decoded.startswith(SETUP_PREFIX):
            setup_matches.append((index, decoded))
    if len(setup_matches) != 1:
        raise ValueError("SCALAR_SHIM_SETUP_EXPRESSION_NOT_UNIQUE")

    setup_index, setup_capture = setup_matches[0]
    original_setup = _decode_codes(setup_capture[len(SETUP_PREFIX):])
    setup = original_setup
    old_setup_token = str(base_receipt["setup_success_token"])
    new_setup_token = (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE59_SCALAR_SHIM_SETUP_COMPLETE|SOURCE={SOURCE_COMMIT}"
        "|WRAPPERS=QAS01PendingScalarIsEmpty,QAS01RollbackScalarIsEmpty|TARGETS=MonsterBasePendingIsEmpty,MonsterBaseRollbackIsEmpty|"
    )
    old_setup_codes = _codes(old_setup_token)
    new_setup_codes = _codes(new_setup_token)
    if setup.count(old_setup_codes) != 1:
        raise ValueError("SCALAR_SHIM_SETUP_SUCCESS_TOKEN_NOT_UNIQUE")
    setup = setup.replace(old_setup_codes, new_setup_codes, 1)
    setup, updated_probe_lines, trace_rewrites = _apply_trace_rewrites(setup, base_receipt)

    if setup.count(DIAGNOSTIC_INSERTION_ANCHOR) != 1:
        raise ValueError("SCALAR_SHIM_TRACE_INSERTION_ANCHOR_NOT_UNIQUE")
    if setup.count(SHIM_INSERTION_ANCHOR) != 1:
        raise ValueError("SCALAR_SHIM_PRE_TRACE_ANCHOR_NOT_UNIQUE")
    injected = scalar_shim_program(qa_commit) + " ⋄ " + SHIM_INSERTION_ANCHOR
    setup = setup.replace(SHIM_INSERTION_ANCHOR, injected, 1)

    alt = "QAS01OwnershipTracePart08←" + nested_fx_expression([SCHLUSS_ALT]) + " ⋄ " + VERKETTUNG
    if setup.count(alt) != 1 or setup.count("QAS01OwnershipTracePart08←") != 1 or setup.count(VERKETTUNG) != 1:
        raise ValueError("SCHLUSSANKER_NICHT_EINDEUTIG")
    if not setup.index(alt) < setup.index(injected) < setup.index(DIAGNOSTIC_INSERTION_ANCHOR):
        raise ValueError("SCHLUSS_REIHENFOLGE")
    pfade = dict(base_receipt["evidence_paths"])
    anker = pathlib.PureWindowsPath(pfade["diag_ec"])
    for name in ("trace_tail_97", "trace_tail_98", "trace_tail_99", "diag_structure",
                 "diag_full", "diag_full_ucs", "diag_payload", "diag_payload_ucs"):
        if name in pfade:
            raise ValueError("SCHLUSS_PFADSCHLUESSEL")
        pfade[name] = str(anker.with_name(anker.stem + "_" + name + ".txt"))
    if len(set(map(pathlib.PureWindowsPath, pfade.values()))) != len(pfade):
        raise ValueError("SCHLUSS_PFADKOLLISION")
    neu = " ⋄ ".join([
        "QAS01OwnershipTracePart08←" + nested_fx_expression(list(SCHLUSS)), VERKETTUNG,
        *(base._write_payload_expr(f"⊃QAS01OwnershipTraceDef[⎕IO+{i-1}]", pfade[f"trace_tail_{i}"])
          for i in (97, 98, 99)),
    ])
    # Rückgabe aus genau einem Aufruf, ohne erneute Auswertung des Tests.
    ec = "QAS01OwnershipDiagEC"
    wert = "(⊃" + ec + "[⎕IO+2])"
    struktur = f"(⍴{ec}),(⊃{ec}[⎕IO]),(⊃{ec}[⎕IO+1]),(≢⍴{wert}),(⎕DR {wert}),(≢,{wert}),⍴{wert}"
    belege = [DIAGNOSTIC_INSERTION_ANCHOR, base._write_expr(struktur, pfade["diag_structure"])]
    for name, expr in (("diag_full", ec), ("diag_payload", wert)):
        belege.append(base._write_payload_expr("⍕" + expr, pfade[name]))
        belege.append(base._write_expr(f"(≢,⍕{expr}),⎕UCS ,⍕{expr}", pfade[name+"_ucs"]))
    aufruf = " ⋄ ".join(belege)
    setup = setup.replace(alt, neu, 1).replace(DIAGNOSTIC_INSERTION_ANCHOR, aufruf, 1)
    if setup.count(neu) != 1 or setup.count(aufruf) != 1:
        raise ValueError("SCHLUSS_BELEGE_NICHT_EINDEUTIG")
    reversed_setup = setup.replace(aufruf, DIAGNOSTIC_INSERTION_ANCHOR, 1).replace(neu, alt, 1)
    reversed_setup = reversed_setup.replace(injected, SHIM_INSERTION_ANCHOR, 1)
    for original_line, updated_line in reversed(trace_rewrites):
        updated_codes = _codes(updated_line)
        if reversed_setup.count(updated_codes) != 1:
            raise ValueError("SCALAR_SHIM_TRACE_REVERSE_ANCHOR_INVALID")
        reversed_setup = reversed_setup.replace(updated_codes, _codes(original_line), 1)
    if reversed_setup.count(new_setup_codes) != 1:
        raise ValueError("SCALAR_SHIM_SETUP_TOKEN_REVERSE_ANCHOR_INVALID")
    reversed_setup = reversed_setup.replace(new_setup_codes, old_setup_codes, 1)
    if reversed_setup != original_setup:
        raise ValueError("SCALAR_SHIM_SETUP_REVERSE_DIFF_FAILED")

    new_setup_capture = SETUP_PREFIX + _codes(setup)
    parts[setup_index] = "⎕EC ⎕UCS " + _codes(new_setup_capture)

    old_done_token = str(base_receipt["done_token"])
    new_done_token = (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE59_SCALAR_SHIM_DIAGNOSTIC_DONE|SOURCE={SOURCE_COMMIT}|"
    )
    old_done_codes = _codes(old_done_token)
    new_done_codes = _codes(new_done_token)
    done_matches = 0
    for index, part in enumerate(parts):
        if not part.startswith("⎕EC ⎕UCS "):
            continue
        decoded = _decode_codes(part[len("⎕EC ⎕UCS "):])
        if old_done_codes in decoded:
            if decoded.count(old_done_codes) != 1:
                raise ValueError("SCALAR_SHIM_DONE_TOKEN_NOT_UNIQUE_WITHIN_PROGRAM")
            decoded = decoded.replace(old_done_codes, new_done_codes, 1)
            parts[index] = "⎕EC ⎕UCS " + _codes(decoded)
            done_matches += 1
    if done_matches != 1:
        raise ValueError("SCALAR_SHIM_DONE_TOKEN_OUTER_PROGRAM_NOT_UNIQUE")

    outer_new = " ⋄ ".join(parts)
    serialized_new = outer_new.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if not serialized_new.isascii() or "'" in serialized_new or '"' in serialized_new:
        raise ValueError("SCALAR_SHIM_OUTER_NOT_ASCII_QUOTE_FREE")
    if serialized_new.replace("{quad}", "⎕").replace("{diamond}", "⋄") != outer_new:
        raise ValueError("SCALAR_SHIM_OUTER_REVERSE_ESCAPE_FAILED")

    lines[line_index] = (
        f"{global_name}=V C {len(outer_new)} 1 {len(outer_new)} '{serialized_new}'{ending}"
    )
    patched = "".join(lines).encode("cp1252")
    meta = {
        "evidence_paths": pfade,
        "terminal_reverse_diff_exact": True,
        "terminal_trace_lines": list(SCHLUSS),
        "scalar_shim_header_token": scalar_shim_header(qa_commit),
        "scalar_shim_program_sha256": hashlib.sha256(
            scalar_shim_program(qa_commit).encode("utf-8")
        ).hexdigest(),
        "scalar_shim_functions": [
            "QAS01PendingScalarIsEmpty",
            "QAS01RollbackScalarIsEmpty",
        ],
        "scalar_shim_targets": [
            "MonsterBasePendingIsEmpty",
            "MonsterBaseRollbackIsEmpty",
        ],
        "scalar_shim_definitions": {
            "QAS01PendingScalarIsEmpty": list(PENDING_SHIM_LINES),
            "QAS01RollbackScalarIsEmpty": list(ROLLBACK_SHIM_LINES),
        },
        "scalar_shim_scope": "DIAGNOSTIC_ONLY",
        "scalar_shim_source_unchanged": True,
        "scalar_shim_reverse_diff_exact": True,
        "scalar_shim_insertion_anchor": SHIM_INSERTION_ANCHOR,
        "scalar_shim_insertion_count": 1,
        "scalar_shim_applied_before_trace_compile": True,
        "scalar_shim_applied_after_95_fx": True,
        "scalar_shim_setup_success_token": new_setup_token,
        "scalar_shim_done_token": new_done_token,
        "ownership_line59_probe_lines": updated_probe_lines,
        "ownership_line59_probe_reverse_diff_exact": True,
        "scalar_shim_trace_rewrite_count": len(trace_rewrites),
        "scalar_shim_trace_reverse_diff_exact": True,
        "scalar_shim_trace_assertion_rewrite_count": int(base_receipt.get("scalar_shim_trace_assertion_rewrite_count", 0)),
        "scalar_shim_trace_assertion_rewrite_exact": bool(base_receipt.get("scalar_shim_trace_assertion_rewrite_exact", True)),
        "scalar_shim_trace_probe_ravel_count": int(base_receipt.get("scalar_shim_trace_probe_ravel_count", sum(1 for old, new in trace_rewrites if " , ⍕" in old and " , ,⍕" in new))),
        "scalar_shim_trace_probe_ravel_exact": bool(base_receipt.get("scalar_shim_trace_probe_ravel_exact", True)),
        "setup_success_token": new_setup_token,
        "done_token": new_done_token,
        "outer_lx_chars": len(outer_new),
        "outer_lx_sha256": hashlib.sha256(outer_new.encode("utf-8")).hexdigest(),
        "setup_program_sha256": hashlib.sha256(setup.encode("utf-8")).hexdigest(),
        "candidate_sha256": hashlib.sha256(patched).hexdigest(),
        "candidate_bytes": len(patched),
    }
    return patched, meta


def _source_definition_metadata(root: pathlib.Path) -> dict:
    locked = load_locked_sources(root)
    expected = {
        "MonsterBasePendingIsEmpty": "z←0=⍴⊃ctx[CTX_PENDING]",
        "MonsterBaseRollbackIsEmpty": "z←0=⍴⊃ctx[CTX_ROLLBACK]",
    }
    result = {}
    for name, expression in expected.items():
        matches = [block for block in locked["blocks"] if block["name"] == name]
        if len(matches) != 1:
            raise ValueError(f"SCALAR_SHIM_SOURCE_FUNCTION_NOT_UNIQUE:{name}")
        block = matches[0]
        lines = fx_definition_lines(block)
        if not any(line.strip() == expression for line in lines):
            raise ValueError(f"SCALAR_SHIM_SOURCE_EXPRESSION_CHANGED:{name}")
        result[name] = {
            "path": block["path"],
            "source_lines": [block["start_line"], block["end_line"]],
            "source_definition_sha256": hashlib.sha256(
                "\n".join(lines).encode("utf-8")
            ).hexdigest(),
            "original_expression": expression,
        }
    return result


def _ravel_trace_definition_metadata(root: pathlib.Path, qa_commit: str, base_receipt: dict) -> dict:
    locked = load_locked_sources(root)
    test_block = next(block for block in locked["blocks"] if block["name"] == "RunStage01OwnershipTests")
    traced, tokens, source_map = base.build_ownership_trace_definition(test_block)
    traced, _alias_meta = base.build_ownership_line39_alias_definition(traced, source_map, qa_commit)
    traced, line59_meta = base.build_ownership_line59_probe_definition(traced, source_map, qa_commit)
    if list(line59_meta["ownership_line59_probe_lines"]) != list(base_receipt["ownership_line59_probe_lines"]):
        raise ValueError("SCALAR_SHIM_TRACE_PROBE_BASELINE_MISMATCH")
    if len(traced) != int(base_receipt["ownership_trace_definition_lines"]):
        raise ValueError("SCALAR_SHIM_TRACE_DEFINITION_COUNT_MISMATCH")
    if tokens != base_receipt["ownership_trace_tokens"] or source_map != base_receipt["ownership_trace_source_map"]:
        raise ValueError("SCALAR_SHIM_TRACE_SOURCE_MAP_MISMATCH")
    original_traced = list(traced)
    updated_traced = list(traced)
    rewrite_pairs = []
    pending_assertion_count = 0
    rollback_assertion_count = 0
    capture_assignments = {}
    capture_variables = {59: ('QAS01D59Value', 'QAS01D59Args'), 60: ('QAS01D60Value', 'QAS01D60Args')}
    def rewrite_assertion(source_line: int, target_name: str, wrapper_name: str) -> None:
        nonlocal pending_assertion_count, rollback_assertion_count
        entry = next(item for item in source_map if int(item["source_line"]) == source_line)
        start_marker = entry["start_token"]
        end_marker = entry["end_token"]
        start_indices = [i for i, line in enumerate(original_traced) if start_marker in line]
        end_indices = [i for i, line in enumerate(original_traced) if end_marker in line]
        if len(start_indices) != 1 or len(end_indices) != 1 or start_indices[0] > end_indices[0]:
            raise ValueError("SCALAR_SHIM_TRACE_ASSERTION_MARKER_TARGETS_NOT_UNIQUE")
        statement = entry["statement"]
        candidates = [i for i in range(start_indices[0], end_indices[0] + 1) if statement in original_traced[i]]
        if len(candidates) != 1:
            raise ValueError("SCALAR_SHIM_TRACE_ASSERTION_SOURCE_MAP_TARGETS_NOT_UNIQUE")
        index = candidates[0]
        value_var, args_var = capture_variables[source_line]
        target_call = target_name + " a3"
        if not statement.startswith("AssertTrue ") or statement.count(target_call) != 1:
            raise ValueError("DIRECT_ARGS_ASSERTION_ANCHOR_CHANGED")
        # Measure the wrapper once. Explicit catenation avoids the old
        # doubly nested strand, while retaining both original argument values.
        original_args = statement[len("AssertTrue "):]
        match = re.fullmatch(r"\(⊂" + re.escape(target_call) + r"\) \(⊂('(?:[^']|'')*')\)", original_args)
        if match is None:
            raise ValueError("DIRECT_ARGS_BOXED_CAT_ANCHOR_CHANGED")
        label_literal = match.group(1)
        args_expression = f"(,⊂{value_var}),(,⊂{label_literal})"
        capture_assignments[source_line] = (
            f"{value_var}←{wrapper_name} a3",
            f"{args_var}←{args_expression}",
        )
        assertion = f"QAS01TracePV 'DIRECT_L{source_line}_ASSERT_ABOUT_TO_INVOKE' ⋄ AssertTrue {args_var} ⋄ QAS01TracePV 'DIRECT_L{source_line}_ASSERT_RETURNED'"
        updated = original_traced[index].replace(statement, assertion, 1)
        updated_traced[index] = updated
        if source_line == 59:
            pending_assertion_count += 1
        else:
            rollback_assertion_count += 1

    rewrite_assertion(59, "MonsterBasePendingIsEmpty", "QAS01PendingScalarIsEmpty")
    rewrite_assertion(60, "MonsterBaseRollbackIsEmpty", "QAS01RollbackScalarIsEmpty")
    # Both arguments are prepared before line 59 executes, so line 60's
    # prospective argument is observable even when line 59 fails. The
    # ordinary trace markers distinguish prepared from actually invoked.
    capture_steps = []
    for source_line in (59, 60):
        value_var, args_var = capture_variables[source_line]
        capture_steps.extend(capture_assignments[source_line])
        for suffix, expr in (
            ("VALUE", value_var),
            ("SHAPE", f"⍴{value_var}"),
            ("RANK", f"⍴⍴{value_var}"),
            ("DR", f"⎕DR {value_var}"),
            ("ARGS_SHAPE", f"⍴{args_var}"),
            ("ARGS_RANK", f"⍴⍴{args_var}"),
            ("CONDITION_VALUE", f"⊃{args_var}[1]"),
            ("CONDITION_SHAPE", f"⍴⊃{args_var}[1]"),
            ("CONDITION_RANK", f"⍴⍴⊃{args_var}[1]"),
            ("LABEL_UCS", f"⎕UCS ⊃{args_var}[2]"),
        ):
            if suffix == "LABEL_UCS":
                capture_steps.append(f"'DIRECT_L{source_line}' QAS01LabelIsolation {args_var}")
            else:
                capture_steps.append(f"QAS01TracePV 'DIRECT_L{source_line}_{suffix}=' , ,⍕{expr}")
    probe_slots = [i for i, line in enumerate(original_traced)
                   if line in line59_meta["ownership_line59_probe_lines"] and " , ⍕" in line]
    if len(probe_slots) != 19 or len(capture_steps) != 24:
        raise ValueError("DIRECT_ARGS_PROBE_SLOT_COUNT_CHANGED")
    # Preserve the established FX assembly line count. Insert at most two
    # capture statements before each of the existing probe lines.
    groups = [capture_steps[i:i+2] for i in range(0, len(capture_steps), 2)]
    for slot_index, index in enumerate(probe_slots):
        original_line = original_traced[index]
        updated = original_line.replace(" , ⍕", " , ,⍕", 1)
        if slot_index < len(groups):
            updated = "  " + " ⋄ ".join(groups[slot_index] + [updated.lstrip()])
        updated_traced[index] = updated
    # Örtlicher Flicken: erst im tatsächlichen Zustand r2 messen, keine Vorwegnahme.
    entry73 = next(item for item in source_map if int(item["source_line"]) == 73)
    statement73 = "AssertTrue (⊂MonsterBasePendingIsEmpty r2) (⊂'Auch nach erfolgreicher Wiederholung bleibt kein ausstehender Zustand zurück')"
    if entry73["statement"] != statement73:
        raise ValueError("DIRECT_L73_ANCHOR_CHANGED")
    slots73 = [i for i,line in enumerate(original_traced) if statement73 in line and entry73["start_token"] in line and entry73["end_token"] in line]
    if len(slots73) != 1 or updated_traced[slots73[0]] != original_traced[slots73[0]]:
        raise ValueError("DIRECT_L73_SLOT_NOT_UNIQUE")
    steps73 = ["QAS01D73Raw←MonsterBasePendingIsEmpty r2",
               "QAS01TracePV 'DIRECT_L73_RAW_RANK=' , ,⍕≢⍴QAS01D73Raw",
               "QAS01TracePV 'DIRECT_L73_RAW_DR=' , ,⍕⎕DR QAS01D73Raw",
               "QAS01TracePV 'DIRECT_L73_RAW_COUNT=' , ,⍕≢,QAS01D73Raw",
               "QAS01TracePV 'DIRECT_L73_RAW_SHAPE=' , ,⍕⍴QAS01D73Raw",
               "QAS01TracePV 'DIRECT_L73_RAW_VALUE=' , ,⍕QAS01D73Raw",
               "QAS01D73Value←QAS01PendingScalarIsEmpty r2",
               "QAS01TracePV 'DIRECT_L73_VALUE=' , ,⍕QAS01D73Value",
               "QAS01TracePV 'DIRECT_L73_RANK=' , ,⍕≢⍴QAS01D73Value",
               "QAS01TracePV 'DIRECT_L73_DR=' , ,⍕⎕DR QAS01D73Value",
               "QAS01D73Args←(,⊂QAS01D73Value),(,⊂'Auch nach erfolgreicher Wiederholung bleibt kein ausstehender Zustand zurück')",
               "'DIRECT_L73' QAS01LabelIsolation QAS01D73Args",
               "QAS01TracePV 'DIRECT_L73_ASSERT_ABOUT_TO_INVOKE'",
               "AssertTrue QAS01D73Args",
               "QAS01TracePV 'DIRECT_L73_ASSERT_RETURNED'"]
    updated_traced[slots73[0]] = original_traced[slots73[0]].replace(statement73, " ⋄ ".join(steps73), 1)
    entry74 = next(item for item in source_map if int(item["source_line"]) == 74)
    statement74 = "AssertTrue (⊂MonsterBaseRollbackIsEmpty r2) (⊂'Auch nach erfolgreicher Wiederholung bleibt keine Wiederherstellungskopie zurück')"
    if entry74["statement"] != statement74:
        raise ValueError("DIRECT_L74_ANCHOR_CHANGED")
    slots74 = [i for i,line in enumerate(original_traced) if statement74 in line and entry74["start_token"] in line and entry74["end_token"] in line]
    if len(slots74) != 1 or updated_traced[slots74[0]] != original_traced[slots74[0]]:
        raise ValueError("DIRECT_L74_SLOT_NOT_UNIQUE")
    steps74 = ["QAS01D74Raw←MonsterBaseRollbackIsEmpty r2",
               "QAS01TracePV 'DIRECT_L74_RAW_RANK=' , ,⍕≢⍴QAS01D74Raw",
               "QAS01TracePV 'DIRECT_L74_RAW_DR=' , ,⍕⎕DR QAS01D74Raw",
               "QAS01TracePV 'DIRECT_L74_RAW_COUNT=' , ,⍕≢,QAS01D74Raw",
               "QAS01TracePV 'DIRECT_L74_RAW_SHAPE=' , ,⍕⍴QAS01D74Raw",
               "QAS01TracePV 'DIRECT_L74_RAW_VALUE=' , ,⍕QAS01D74Raw",
               "QAS01D74Value←QAS01RollbackScalarIsEmpty r2",
               "QAS01TracePV 'DIRECT_L74_VALUE=' , ,⍕QAS01D74Value",
               "QAS01TracePV 'DIRECT_L74_RANK=' , ,⍕≢⍴QAS01D74Value",
               "QAS01TracePV 'DIRECT_L74_DR=' , ,⍕⎕DR QAS01D74Value",
               "QAS01D74Args←(,⊂QAS01D74Value),(,⊂'Auch nach erfolgreicher Wiederholung bleibt keine Wiederherstellungskopie zurück')",
               "'DIRECT_L74' QAS01LabelIsolation QAS01D74Args",
               "QAS01TracePV 'DIRECT_L74_ASSERT_ABOUT_TO_INVOKE'",
               "AssertTrue QAS01D74Args",
               "QAS01TracePV 'DIRECT_L74_ASSERT_RETURNED'"]
    updated_traced[slots74[0]] = original_traced[slots74[0]].replace(statement74, " ⋄ ".join(steps74), 1)
    # Nur die zwei übrigen gesperrten Prädikataufrufe im tatsächlichen retryBase-Zustand.
    entry79 = next(item for item in source_map if int(item["source_line"]) == 79)
    statement79 = "AssertTrue (⊂MonsterBasePendingIsEmpty retryBase) (⊂'Ein fehlgeschlagener Wiederholungsversuch kann keinen ausstehenden Zustand in den Aufrufer lecken')"
    if entry79["statement"] != statement79:
        raise ValueError("DIRECT_L79_ANCHOR_CHANGED")
    slots79 = [i for i,line in enumerate(original_traced) if statement79 in line and entry79["start_token"] in line and entry79["end_token"] in line]
    if len(slots79) != 1 or updated_traced[slots79[0]] != original_traced[slots79[0]]:
        raise ValueError("DIRECT_L79_SLOT_NOT_UNIQUE")
    steps79 = ["QAS01D79Raw←MonsterBasePendingIsEmpty retryBase",
               "QAS01TracePV 'DIRECT_L79_RAW_RANK=' , ,⍕≢⍴QAS01D79Raw",
               "QAS01TracePV 'DIRECT_L79_RAW_DR=' , ,⍕⎕DR QAS01D79Raw",
               "QAS01TracePV 'DIRECT_L79_RAW_COUNT=' , ,⍕≢,QAS01D79Raw",
               "QAS01TracePV 'DIRECT_L79_RAW_SHAPE=' , ,⍕⍴QAS01D79Raw",
               "QAS01TracePV 'DIRECT_L79_RAW_VALUE=' , ,⍕QAS01D79Raw",
               "QAS01D79Value←QAS01PendingScalarIsEmpty retryBase",
               "QAS01TracePV 'DIRECT_L79_VALUE=' , ,⍕QAS01D79Value",
               "QAS01TracePV 'DIRECT_L79_RANK=' , ,⍕≢⍴QAS01D79Value",
               "QAS01TracePV 'DIRECT_L79_DR=' , ,⍕⎕DR QAS01D79Value",
               "QAS01D79Args←(,⊂QAS01D79Value),(,⊂'Ein fehlgeschlagener Wiederholungsversuch kann keinen ausstehenden Zustand in den Aufrufer lecken')",
               "'DIRECT_L79' QAS01LabelIsolation QAS01D79Args",
               "QAS01TracePV 'DIRECT_L79_ASSERT_ABOUT_TO_INVOKE'",
               "AssertTrue QAS01D79Args",
               "QAS01TracePV 'DIRECT_L79_ASSERT_RETURNED'"]
    updated_traced[slots79[0]] = original_traced[slots79[0]].replace(statement79, " ⋄ ".join(steps79), 1)
    entry80 = next(item for item in source_map if int(item["source_line"]) == 80)
    statement80 = "AssertTrue (⊂MonsterBaseRollbackIsEmpty retryBase) (⊂'Ein fehlgeschlagener Wiederholungsversuch kann keine Wiederherstellungskopie in den Aufrufer lecken')"
    if entry80["statement"] != statement80:
        raise ValueError("DIRECT_L80_ANCHOR_CHANGED")
    slots80 = [i for i,line in enumerate(original_traced) if statement80 in line and entry80["start_token"] in line and entry80["end_token"] in line]
    if len(slots80) != 1 or updated_traced[slots80[0]] != original_traced[slots80[0]]:
        raise ValueError("DIRECT_L80_SLOT_NOT_UNIQUE")
    steps80 = ["QAS01D80Raw←MonsterBaseRollbackIsEmpty retryBase",
               "QAS01TracePV 'DIRECT_L80_RAW_RANK=' , ,⍕≢⍴QAS01D80Raw",
               "QAS01TracePV 'DIRECT_L80_RAW_DR=' , ,⍕⎕DR QAS01D80Raw",
               "QAS01TracePV 'DIRECT_L80_RAW_COUNT=' , ,⍕≢,QAS01D80Raw",
               "QAS01TracePV 'DIRECT_L80_RAW_SHAPE=' , ,⍕⍴QAS01D80Raw",
               "QAS01TracePV 'DIRECT_L80_RAW_VALUE=' , ,⍕QAS01D80Raw",
               "QAS01D80Value←QAS01RollbackScalarIsEmpty retryBase",
               "QAS01TracePV 'DIRECT_L80_VALUE=' , ,⍕QAS01D80Value",
               "QAS01TracePV 'DIRECT_L80_RANK=' , ,⍕≢⍴QAS01D80Value",
               "QAS01TracePV 'DIRECT_L80_DR=' , ,⍕⎕DR QAS01D80Value",
               "QAS01D80Args←(,⊂QAS01D80Value),(,⊂'Ein fehlgeschlagener Wiederholungsversuch kann keine Wiederherstellungskopie in den Aufrufer lecken')",
               "'DIRECT_L80' QAS01LabelIsolation QAS01D80Args",
               "QAS01TracePV 'DIRECT_L80_ASSERT_ABOUT_TO_INVOKE'",
               "AssertTrue QAS01D80Args",
               "QAS01TracePV 'DIRECT_L80_ASSERT_RETURNED'"]
    updated_traced[slots80[0]] = original_traced[slots80[0]].replace(statement80, " ⋄ ".join(steps80), 1)
    for index, line in enumerate(original_traced):
        updated = updated_traced[index]
        if updated != line:
            rewrite_pairs.append((line, updated))
    if pending_assertion_count != 1 or rollback_assertion_count != 1:
        raise ValueError("SCALAR_SHIM_TRACE_ASSERTION_TARGETS_NOT_UNIQUE")
    original_probe_lines = list(line59_meta["ownership_line59_probe_lines"])
    updated_probe_lines = [updated_traced[original_traced.index(line)] for line in original_probe_lines]
    reverse = list(updated_traced)
    for original_line, updated_line in reversed(rewrite_pairs):
        if reverse.count(updated_line) != 1:
            raise ValueError("SCALAR_SHIM_TRACE_DEFINITION_REVERSE_NOT_UNIQUE")
        reverse[reverse.index(updated_line)] = original_line
    if reverse != original_traced:
        raise ValueError("SCALAR_SHIM_TRACE_DEFINITION_REVERSE_DIFF_FAILED")
    part_size = int(base_receipt["ownership_trace_assembly_part_size"])
    if (part_size != 12 or len(updated_traced) != 97 or updated_traced[-1] != SCHLUSS_ALT
            or len(tokens) != 130 or source_map[-1] != {
                "ordinal": 65, "source_line": 95, "statement": SCHLUSS[1].strip(),
                "start_token": "O065S", "end_token": "O065E"}):
        raise ValueError("SCHLUSS_QUELLSPERRE")
    updated_traced[-1:] = SCHLUSS
    parts = [updated_traced[i:i + part_size] for i in range(0, len(updated_traced), part_size)]
    probe_ravel_count = sum(
        1 for old, new in rewrite_pairs
        if old in original_probe_lines and " , ⍕" in old and " , ,⍕" in new
    )
    if probe_ravel_count != 19:
        raise ValueError("SCALAR_SHIM_TRACE_PROBE_RAVEL_COUNT_INVALID")
    return {
        "ownership_trace_definition_lines": len(updated_traced),
        "ownership_trace_definition_sha256": hashlib.sha256("\n".join(updated_traced).encode("utf-8")).hexdigest(),
        "ownership_trace_tokens": tokens,
        "ownership_trace_source_map": source_map,
        "ownership_trace_part_sizes": [len(part) for part in parts],
        "ownership_line59_probe_lines": updated_probe_lines,
        "ownership_line59_probe_reverse_diff_exact": True,
        "scalar_shim_trace_assertion_rewrite_count": pending_assertion_count + rollback_assertion_count + 4,
        "scalar_shim_trace_assertion_rewrite_exact": True,
        "scalar_shim_trace_probe_ravel_count": probe_ravel_count,
        "scalar_shim_trace_probe_ravel_exact": True,
        "scalar_shim_trace_rewrite_count": len(rewrite_pairs),
        "scalar_shim_trace_rewrite_exact": True,
        "scalar_shim_trace_rewrites": rewrite_pairs,
        "direct_args_capture_steps": capture_steps,
        "line73_capture_steps": steps73,
        "line74_capture_steps": steps74,
        "line79_capture_steps": steps79,
        "line80_capture_steps": steps80,
        "direct_args_capture_before_assertion": True,
        "direct_args_pass_same_value": True,
        "label_isolation_scope": "QA_ONLY_GUARDED_SINGLETON_FIRST_EXPLICIT_CAT",
        "label_isolation_helper_lines": LABEL_ISOLATION_LINES,
        "label_isolation_receipt_lines": GUARD_RECEIPT_LINES,
        "label_isolation_locked_codepoints": {str(n): [ord(ch) for ch in next(x["statement"] for x in source_map if int(x["source_line"]) == n).rsplit("\'", 2)[1]] for n in (59,60,73,74,79,80)},
    }


def _setup_transport_parts(setup: str) -> list[str]:
    """Geordnete Originalanweisungen; Trennzeichen in Zeichenketten bleiben erhalten."""
    parts = []
    start = i = 0
    quoted = False
    while i < len(setup):
        if setup[i] == "'":
            if quoted and i + 1 < len(setup) and setup[i + 1] == "'":
                i += 2
                continue
            quoted = not quoted
        if not quoted and setup.startswith(" ⋄ ", i):
            parts.append(setup[start:i])
            i += 3
            start = i
            continue
        i += 1
    if quoted:
        raise ValueError("SETUP_UNBALANCED_QUOTE")
    parts.append(setup[start:])
    if not all(parts) or " ⋄ ".join(parts) != setup:
        raise ValueError("SETUP_STATEMENT_RECONSTRUCTION_FAILED")
    return parts

def split_setup_transport(candidate: bytes, receipt: dict) -> tuple[bytes, dict]:
    """Nur Transportdiagnose: kurze EC-Ausdrücke und getrennte Rohbelege."""
    lines = candidate.decode("cp1252").splitlines(keepends=True)
    hits = [(i, m) for i, line in enumerate(lines)
            if (m := re.fullmatch(r"(:\d+)=V C (\d+) 1 (\d+) '(.*)'(\r\n|\n)?", line))
            and len(m.group(4)) > 500000]
    if len(hits) != 1:
        raise ValueError("SETUP_LX_NOT_UNIQUE")
    index, match = hits[0]
    outer = match.group(4).replace("{quad}", "⎕").replace("{diamond}", "⋄")
    if len(outer) != int(match.group(2)) or match.group(2) != match.group(3):
        raise ValueError("SETUP_LX_LENGTH")
    prefix = "⎕EC ⎕UCS "
    outer_parts = outer.split(" ⋄ ")
    found = [(i, d) for i, p in enumerate(outer_parts)
             if p.startswith(prefix) and (d := _decode_codes(p[len(prefix):])).startswith(SETUP_PREFIX)]
    if len(found) != 1:
        raise ValueError("SETUP_CAPTURE_NOT_UNIQUE")
    si, capture = found[0]
    setup = _decode_codes(capture[len(SETUP_PREFIX):])
    if hashlib.sha256(setup.encode()).hexdigest() != receipt["setup_program_sha256"]:
        raise ValueError("SETUP_HASH")
    statements = _setup_transport_parts(setup)
    paths = dict(receipt["evidence_paths"])
    if statements[:3] != [
        "95 Stage01ChunkAssert 0",
        base._write_expr("Stage01PrefixCount", paths["load_count"]),
        base._marker_write(receipt["load_gate_token"], paths["load_gate"]),
    ]:
        raise ValueError("SETUP_LOAD_BOUNDARY")
    if si != 23:
        raise ValueError("SETUP_95FX_PREREQUISITE_CHANGED")
    # Erste drei einzeln; übrige Anweisungen in begrenzten Phasen.
    phases = statements[:3]
    group = ""
    for statement in statements[3:]:
        if len(statement) > 16000:
            raise ValueError("SETUP_SINGLE_STATEMENT_TOO_LONG")
        if group and len(group) + 3 + len(statement) > 16000:
            phases.append(group)
            group = ""
        group = (group + " ⋄ " if group else "") + statement
    if group:
        phases.append(group)
    if " ⋄ ".join(phases) != setup or len(phases) < 4:
        raise ValueError("SETUP_PHASE_REVERSE_DIFF")
    if any(len(p) > 16000 for p in phases):
        raise ValueError("SETUP_PHASE_LENGTH")
    marker = pathlib.PureWindowsPath(paths["setup_ec"])
    def new_path(key):
        p = str(marker.with_name(marker.stem + "_" + key + ".txt"))
        if key in paths or p in paths.values():
            raise ValueError("SETUP_PHASE_PATH_COLLISION")
        paths[key] = p
        return p
    def outer_expression(program):
        if len(program) > 65000:
            raise ValueError("SETUP_TRANSPORT_CAPTURE_TOO_LONG")
        return prefix + _codes(program)
    emitted = [outer_expression("QAS01SetupPhaseOK←1")]
    phase_meta = []
    for i, phase in enumerate(phases, 1):
        key = f"setup_phase_{i:02d}"
        ec = f"QAS01SetupPhaseEC{i:02d}"
        pre = new_path(key+"_pre")
        status = new_path(key+"_ec")
        et = new_path(key+"_et")
        payload = new_path(key+"_payload")
        full = new_path(key+"_full")
        post = new_path(key+"_post")
        # Vorheriges Gate bleibt geschlossen; kein erneuter Aufruf bei Fehler.
        emitted.append(outer_expression(base._write_expr("QAS01SetupPhaseOK", pre)))
        # Direkter örtlicher Flicken: altes Gate sichern, vor Auswertung schließen.
        emitted.append(outer_expression("QAS01SetupPhaseWasOK←QAS01SetupPhaseOK ⋄ QAS01SetupPhaseOK←0"))
        invocation = ec+"←⎕EC (QAS01SetupPhaseWasOK)/⎕UCS "+_codes(phase)
        emitted.append(outer_expression(invocation))
        emitted.append(outer_expression(base._write_expr("⊃"+ec+"[⎕IO]", status)))
        emitted.append(outer_expression(base._write_expr("⊃"+ec+"[⎕IO+1]", et)))
        emitted.append(outer_expression(base._write_payload_expr("⍕(⊃"+ec+"[⎕IO+2])", payload)))
        emitted.append(outer_expression(base._write_payload_expr("⍕"+ec, full)))
        # NARS2000: 0 Fehler, 1/2 Ergebnis, 3 kein ausdrückliches Ergebnis.
        # Match liefert Skalare; ein Auswertungsfehler lässt das Gate auf 0.
        rc = "(⊃"+ec+"[⎕IO])"
        event = "(⊃"+ec+"[⎕IO+1])"
        value = "(⊃"+ec+"[⎕IO+2])"
        gate = "QAS01SetupPhaseOK←(1≡QAS01SetupPhaseWasOK)∧((,3)≡⍴"+ec+")∧(0 0≡"+event+")∧"
        if i == 1:
            gate += "((1≡"+rc+")∨(2≡"+rc+"))∧(95≡"+value+")"
        else:
            gate += "((((1≡"+rc+")∨(2≡"+rc+"))∧0<≢,"+value+")∨((3≡"+rc+")∧(0 0⍴0)≡"+value+"))"
        emitted.append(outer_expression(gate))
        emitted.append(outer_expression(base._write_expr("QAS01SetupPhaseOK", post)))
        # Numerische Strukturbelege; Textformatierung ist kein Array-Nachweis.
        structure = new_path(key+"_structure")
        formatted = new_path(key+"_format_ucs")
        full_formatted = new_path(key+"_full_format_ucs")
        structural_expr = "(≢⍴"+value+"),(⎕DR "+value+"),(≢,"+value+"),⍴"+value
        formatted_expr = "(≢,⍕"+value+"),⎕UCS ,⍕"+value
        emitted.append(outer_expression(base._write_expr(structural_expr, structure)))
        emitted.append(outer_expression(base._write_expr(formatted_expr, formatted)))
        emitted.append(outer_expression(base._write_expr("(≢,⍕"+ec+"),⎕UCS ,⍕"+ec, full_formatted)))
        phase_meta.append({"index": i, "chars": len(phase), "sha256": hashlib.sha256(phase.encode()).hexdigest(),
                           "statement_count": len(_setup_transport_parts(phase)),
                           "capture_chars": len(invocation), "expression": phase,
                           "receipt_prefix": key})
    # Altes Summenfeld bleibt verfügbar; einzelne Belege sind maßgeblich.
    emitted.append(outer_expression("QAS01OwnershipSetupEC←"+ec))
    changed_parts = outer_parts[:si] + emitted + outer_parts[si+1:]
    if changed_parts[:si] != outer_parts[:si] or changed_parts[si+len(emitted):] != outer_parts[si+1:]:
        raise ValueError("SETUP_OUTER_REVERSE_DIFF")
    recovered = changed_parts[:si] + [outer_parts[si]] + changed_parts[si+len(emitted):]
    if " ⋄ ".join(recovered) != outer:
        raise ValueError("SETUP_OUTER_RECONSTRUCTION")
    new_outer = " ⋄ ".join(changed_parts)
    serialized = new_outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if not serialized.isascii() or "'" in serialized or '"' in serialized:
        raise ValueError("SETUP_SERIALIZATION")
    lines[index] = f"{match.group(1)}=V C {len(new_outer)} 1 {len(new_outer)} '{serialized}'{match.group(5) or ''}"
    new = "".join(lines).encode("cp1252")
    return new, {"evidence_paths": paths, "setup_transport_reverse_diff_exact": True,
                 "setup_transport_original_sha256": receipt["setup_program_sha256"],
                 "setup_transport_phases": phase_meta, "setup_transport_original_statement_count": len(statements),
                 "setup_transport_old_outer_sha256": hashlib.sha256(outer.encode()).hexdigest(),
                 "outer_lx_chars": len(new_outer), "outer_lx_sha256": hashlib.sha256(new_outer.encode()).hexdigest(),
                 "candidate_sha256": hashlib.sha256(new).hexdigest(), "candidate_bytes": len(new)}

def build_candidate(
    raw_workspace: bytes, root: pathlib.Path, marker: str, qa_commit: str
) -> tuple[bytes, dict]:
    source_metadata = _source_definition_metadata(root)
    candidate, receipt = base.build_stage01_ownership_line39_candidate(
        raw_workspace, root, marker, qa_commit
    )
    trace_meta = _ravel_trace_definition_metadata(root, qa_commit, receipt)
    patch_receipt = dict(receipt)
    patch_receipt.update(trace_meta)
    patched, patch_meta = patch_workspace_candidate(candidate, patch_receipt, qa_commit)
    if trace_meta["ownership_line59_probe_lines"] != patch_meta["ownership_line59_probe_lines"]:
        raise ValueError("SCALAR_SHIM_TRACE_PROBE_PATCH_METADATA_MISMATCH")
    trace_meta.pop("scalar_shim_trace_rewrites", None)
    receipt = dict(receipt)
    receipt.update(patch_meta)
    receipt.update(trace_meta)
    receipt.update({
        "schema": "APL_GERMAN_STAGE01_OWNERSHIP_LINE59_SCALAR_SHIM_CANDIDATE_V1",
        "status": "GENERATED_NOT_NATIVE_VALIDATED",
        "native_executed": False,
        "stage01": "NOT_ACCEPTED",
        "source_commit": SOURCE_COMMIT,
        "qa_commit": qa_commit,
        "scalar_shim_source_definitions": source_metadata,
        "scalar_shim_applied_after_95_fx": True,
        "scalar_shim_applied_after_initializers": True,
        "scalar_shim_applied_before_ownership_trace": True,
        "scalar_shim_unbox_operation": "↑",
        "scalar_shim_reloaded_from_clean_workspace_each_run": True,
        "prior_native_diagnostic_run": 47519215545,
        "prior_native_diagnostic_artifact_sha256": "2d2d8d64ae3df4bdbdbebaba7de555193d6146a01f6d5f83a6a7ea82607d5616",
        "prior_line59_probe_values_sha256": "a79a87125c31d4b7d2cd9872d08771e91c81c70986613fc71228c804f4124fc7",
        "original_suite_invoked": False,
        "a_b_probes_reexecuted": False,
        "helper_diagnostics_reexecuted": False,
        "per_chunk_checkpoint_receipts_generated": 0,
        "final_113_byte_marker_generated": False,
        "candidate_sha256": hashlib.sha256(patched).hexdigest(),
        "candidate_bytes": len(patched),
    })
    patched, transport_meta = split_setup_transport(patched, receipt)
    receipt.update(transport_meta)
    return patched, receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=pathlib.Path, required=True)
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--candidate", type=pathlib.Path, required=True)
    parser.add_argument("--receipt", type=pathlib.Path, required=True)
    parser.add_argument("--marker", required=True)
    parser.add_argument("--qa-commit", required=True)
    args = parser.parse_args()
    try:
        candidate, receipt = build_candidate(
            args.source.read_bytes(), args.repo_root.resolve(), args.marker, args.qa_commit
        )
        args.candidate.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.candidate.write_bytes(candidate)
        args.receipt.write_bytes(
            (json.dumps(receipt, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        )
        print("OWNERSHIP_LINE59_SCALAR_SHIM_CANDIDATE_ONLY", receipt["candidate_sha256"])
        return 0
    except Exception as exc:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        failure = {
            "schema": "APL_GERMAN_STAGE01_OWNERSHIP_LINE59_SCALAR_SHIM_CANDIDATE_V1",
            "status": "GENERATION_FAILED",
            "native_executed": False,
            "stage01": "NOT_ACCEPTED",
            "source_commit": SOURCE_COMMIT,
            "qa_commit": args.qa_commit,
            "error": f"{type(exc).__name__}:{exc}",
        }
        args.receipt.write_bytes(
            (json.dumps(failure, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        )
        print(failure["error"], file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
