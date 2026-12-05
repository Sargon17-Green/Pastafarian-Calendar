#!/usr/bin/env python3
"""Fail-closed Stage 1 candidate: 95 locked APL functions in five-function ⎕EC chunks.

Generation alone NEVER accepts Stage 1; only an independent native runner
can verify the exact locked test marker after all 23 FX chunk receipts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

from chunked_fx_probe import ASSERT_HELPER, marker_write
from lx_workspace_probe import make_canary
from stage01_fx_prefix_probe import PREFIX_HELPER, nested_fx_expression
from stage01_authorized_source import (
    EXPECTED_TOTAL_FUNCTIONS, SOURCE_COMMIT, _codes,
    fx_definition_lines, load_locked_sources,
)

CHUNK_SIZE = 5
TAIL_START = 90
TAIL_CHUNK_SIZE = 1
EXPECTED_CHUNK_BOUNDARIES = tuple(range(CHUNK_SIZE, TAIL_START + 1, CHUNK_SIZE)) + tuple(range(TAIL_START + 1, EXPECTED_TOTAL_FUNCTIONS + 1))
STAGE01_MARKER = (
    "APL_GERMAN_STAGE01_NATIVE_PASS_V1"
    f"|SOURCE={SOURCE_COMMIT}|FILES=5|FX=95|TEST=STAGE01_PASS"
)


# Source-anchored diagnostic only. Each span preserves the original statements,
# including entire control blocks. The three final spans invoke the ORIGINAL
# subtests, so the first unfinished span identifies the next focused probe.
TRACE_GROUPS = (
    (172, 172), (173, 173), (174, 174), (175, 175),
    *((n, n) for n in range(177, 196)),
    (196, 198), (199, 201), (202, 208), (210, 215), (217, 219),
    (221, 223), (225, 228), (230, 230), (231, 231), *((n, n) for n in range(233, 245)), (246, 250),
    (252, 259), (261, 261), (262, 262), (263, 264), (265, 267),
    (269, 276), *((n, n) for n in range(278, 289)), (290, 292), (294, 302), (304, 310),
    *((n, n) for n in range(312, 317)), (318, 321), (323, 323), (324, 324), (325, 325),
    (327, 327),
)
TRACE_HEADER = f"APL_GERMAN_STAGE01_TRACE_V7|SOURCE={SOURCE_COMMIT}|PATCH=TRACE_ONLY_LINE315_316_VECTOR_ALIAS|PRIOR_NATIVE=47441938506|PROBE=NOT_REPEATED|SUBTEST=323_ONE_PER_RUN_EC_ET_RAW_PAYLOAD_CAPTURE_STOP|OWNERSHIP_TRACE=SEPARATE_TIE_STATEMENT_START_END|LOCKED=LINE234+237+280|SPAN=278-288+312-316+323-325|"
PATCH_LINE = 234
PATCH_BEFORE = "  AssertEqual (⊂7) (⊂⍴hidden) (⊂'Die normative Referenz erzeugt genau sieben verborgene Tropfen')"
PATCH_AFTER = "  AssertEqual (⊂,7) (⊂⍴hidden) (⊂'Die normative Referenz erzeugt genau sieben verborgene Tropfen')"
TRACE_HELPER = [
    "QAS01T token;unused",
    "  unused←token ⎕NAPPEND QAS01TraceTie",
]
TRACE_LINE315_HEADER = f"APL_GERMAN_STAGE01_LINE315_PRIOR_EVIDENCE_V1|SOURCE={SOURCE_COMMIT}|RUN=47441938506|PROBE=NOT_REPEATED|LINE=315|"
TRACE_LINE315_ANCHOR = "  AssertEqual (⊂6) (⊂⍴⊃s1[1]) (⊂'Der Sauce-Lauf endet mit genau sechs Schüsseln')"
TRACE_LINE315_ALIAS_PATCHED_LINE = "  AssertEqual (⊂,6) (⊂⍴⊃s1[1]) (⊂'Der Sauce-Lauf endet mit genau sechs Schüsseln')"
TRACE_LINE315_PROBES = (
    "  QAS01TracePV 'S1_SHAPE=' , ⍕⍴s1",
    "  QAS01TracePV 'S1_FIRST_ITEM_SHAPE=' , ⍕⍴s1[1]",
    "  QAS01TracePV 'S1_FIRST_ITEM_CONTENT_SHAPE=' , ⍕⍴⊃s1[1]",
    "  QAS01TracePV 'S1_FIRST_ITEM_CONTENT_SHAPE_RANK=' , ⍕⍴⍴⊃s1[1]",
    "  QAS01TracePV 'S1_FIRST_ITEM_CONTENT_DR=' , ⍕⎕DR⊃s1[1]",
    "  QAS01TracePV 'S1_FIRST_ITEM_CONTENT=' , ⍕⊃s1[1]",
    "  QAS01TracePV 'SCALAR_SHAPE_MATCH=' , ⍕(6≡⍴⊃s1[1])",
    "  QAS01TracePV 'VECTOR_SHAPE_MATCH=' , ⍕((,6)≡⍴⊃s1[1])",
    "  QAS01Line315ScalarEC←⎕EC 'AssertEqual (⊂6) (⊂⍴⊃s1[1]) (⊂''line315 scalar probe'')'",
    "  QAS01TracePV 'SCALAR_ASSERT_STATUS=' , ⍕⊃QAS01Line315ScalarEC[1]",
    "  QAS01TracePV 'SCALAR_ASSERT_TYPE=' , ⍕⊃QAS01Line315ScalarEC[2]",
    "  QAS01Line315VectorEC←⎕EC 'AssertEqual (⊂,6) (⊂⍴⊃s1[1]) (⊂''line315 vector probe'')'",
    "  QAS01TracePV 'VECTOR_ASSERT_STATUS=' , ⍕⊃QAS01Line315VectorEC[1]",
    "  QAS01TracePV 'VECTOR_ASSERT_TYPE=' , ⍕⊃QAS01Line315VectorEC[2]",
)
TRACE_LINE316_HEADER = f"APL_GERMAN_STAGE01_LINE316_PRIOR_EVIDENCE_V1|SOURCE={SOURCE_COMMIT}|RUN=47441938506|PROBE=NOT_REPEATED|LINE=316|"
TRACE_LINE316_ANCHOR = "  AssertEqual (⊂6) (⊂⍴⊃s1[2]) (⊂'Der Sauce-Lauf bewahrt genau die Ordnung von Tropfen 46')"
TRACE_LINE316_ALIAS_PATCHED_LINE = "  AssertEqual (⊂,6) (⊂⍴⊃s1[2]) (⊂'Der Sauce-Lauf bewahrt genau die Ordnung von Tropfen 46')"
TRACE_LINE316_PROBES = (
    "  QAS01TracePV ⎕UCS " + " ".join(str(ord(char)) for char in TRACE_LINE316_HEADER),
    "  QAS01TracePV 'S2_ITEM_SHAPE=' , ⍕⍴s1[2]",
    "  QAS01TracePV 'S2_CONTENT_SHAPE=' , ⍕⍴⊃s1[2]",
    "  QAS01TracePV 'S2_CONTENT_SHAPE_RANK=' , ⍕⍴⍴⊃s1[2]",
    "  QAS01TracePV 'S2_CONTENT_DR=' , ⍕⎕DR⊃s1[2]",
    "  QAS01TracePV 'S2_CONTENT=' , ⍕⊃s1[2]",
    "  QAS01TracePV 'S2_SCALAR_SHAPE_MATCH=' , ⍕(6≡⍴⊃s1[2])",
    "  QAS01TracePV 'S2_VECTOR_SHAPE_MATCH=' , ⍕((,6)≡⍴⊃s1[2])",
    "  QAS01Line316ScalarEC←⎕EC 'AssertEqual (⊂6) (⊂⍴⊃s1[2]) (⊂''line316 scalar probe'')'",
    "  QAS01TracePV 'S2_SCALAR_ASSERT_STATUS=' , ⍕⊃QAS01Line316ScalarEC[1]",
    "  QAS01TracePV 'S2_SCALAR_ASSERT_TYPE=' , ⍕⊃QAS01Line316ScalarEC[2]",
    "  QAS01Line316VectorEC←⎕EC 'AssertEqual (⊂,6) (⊂⍴⊃s1[2]) (⊂''line316 vector probe'')'",
    "  QAS01TracePV 'S2_VECTOR_ASSERT_STATUS=' , ⍕⊃QAS01Line316VectorEC[1]",
    "  QAS01TracePV 'S2_VECTOR_ASSERT_TYPE=' , ⍕⊃QAS01Line316VectorEC[2]",
)
SUBTEST_PROBES = (
    (323, "RunStage01OwnershipTests", "ownership"),
)
SUBTEST_PROBE_HEADER = f"APL_GERMAN_STAGE01_SUBTEST_PROBE_V5|SOURCE={SOURCE_COMMIT}|SCOPE=DIAGNOSTIC_ONLY|LINE=323|CAPTURE=EC_ET_EC3_SHAPE_UCS_VECTOR|OWNERSHIP_TRACE=SEPARATE_TIE_STATEMENT_START_END|STOP=AFTER_SINGLE_CAPTURE|"
OWNERSHIP_TRACE_HEADER = f"APL_GERMAN_STAGE01_OWNERSHIP_TRACE_V1|SOURCE={SOURCE_COMMIT}|FUNCTION=RunStage01OwnershipTests|ALIAS=QAS01OwnershipTraceMain|MODE=STATEMENT_START_END|"
OWNERSHIP_LINE39_HEADER = f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_PROBE_V1|SOURCE={SOURCE_COMMIT}|SCOPE=DIAGNOSTIC_ONLY|LINE=39|MODE=SCALAR_VS_VECTOR_AB|"
OWNERSHIP_LINE39_ANCHOR = "  AssertEqual (⊂2) (⊂⍴MonsterBaseSemanticState ctxB0) (⊂'Ein fremder Aufruf kann den bestätigten Zustand eines anderen Kontexts nicht erweitern')"
OWNERSHIP_LINE39_ALIAS_PATCHED_LINE = "  AssertEqual (⊂,2) (⊂⍴MonsterBaseSemanticState ctxB0) (⊂'Ein fremder Aufruf kann den bestätigten Zustand eines anderen Kontexts nicht erweitern')"


def ownership_line39_alias_header(qa_commit: str) -> str:
    return (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_ALIAS_V1|SOURCE={SOURCE_COMMIT}"
        f"|QA={qa_commit}|SCOPE=DIAGNOSTIC_ONLY|LINE=39|PATCH=BOX_SCALAR_2_TO_BOX_VECTOR_2"
        "|ALIAS=QAS01OwnershipTraceMain|"
    )


OWNERSHIP_LINE39_PROBES = (
    "  QAS01TracePV ⎕UCS " + " ".join(str(ord(char)) for char in OWNERSHIP_LINE39_HEADER),
    "  QAS01TracePV 'OWNERSHIP_CTXB0_SHAPE=' , ⍕⍴ctxB0",
    "  QAS01TracePV 'OWNERSHIP_SEMANTIC_SHAPE=' , ⍕⍴MonsterBaseSemanticState ctxB0",
    "  QAS01TracePV 'OWNERSHIP_SEMANTIC_SHAPE_RANK=' , ⍕⍴⍴MonsterBaseSemanticState ctxB0",
    "  QAS01TracePV 'OWNERSHIP_SEMANTIC_DR=' , ⍕⎕DR MonsterBaseSemanticState ctxB0",
    "  QAS01TracePV 'OWNERSHIP_SEMANTIC_STATE=' , ⍕MonsterBaseSemanticState ctxB0",
    "  QAS01TracePV 'OWNERSHIP_SCALAR_SHAPE_MATCH=' , ⍕(2≡⍴MonsterBaseSemanticState ctxB0)",
    "  QAS01TracePV 'OWNERSHIP_VECTOR_SHAPE_MATCH=' , ⍕((,2)≡⍴MonsterBaseSemanticState ctxB0)",
    "  QAS01OwnershipLine39ScalarEC←⎕EC 'AssertEqual (⊂2) (⊂⍴MonsterBaseSemanticState ctxB0) (⊂''line39 scalar probe'')'",
    "  QAS01TracePV 'OWNERSHIP_SCALAR_ASSERT_STATUS=' , ⍕⊃QAS01OwnershipLine39ScalarEC[1]",
    "  QAS01TracePV 'OWNERSHIP_SCALAR_ASSERT_TYPE=' , ⍕⊃QAS01OwnershipLine39ScalarEC[2]",
    "  QAS01OwnershipLine39VectorEC←⎕EC 'AssertEqual (⊂,2) (⊂⍴MonsterBaseSemanticState ctxB0) (⊂''line39 vector probe'')'",
    "  QAS01TracePV 'OWNERSHIP_VECTOR_ASSERT_STATUS=' , ⍕⊃QAS01OwnershipLine39VectorEC[1]",
    "  QAS01TracePV 'OWNERSHIP_VECTOR_ASSERT_TYPE=' , ⍕⊃QAS01OwnershipLine39VectorEC[2]",
)


OWNERSHIP_LINE59_ANCHOR = "  AssertTrue (⊂MonsterBasePendingIsEmpty a3) (⊂'Nach erfolgreicher Bestätigung bleibt kein ausstehender Zustand zurück')"


def ownership_line59_probe_header(qa_commit: str) -> str:
    return (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE59_PROBE_V1|SOURCE={SOURCE_COMMIT}"
        f"|QA={qa_commit}|SCOPE=DIAGNOSTIC_ONLY|LINE=59|CAPTURE=PENDING_ROLLBACK_STATUS_VALIDATION|"
    )


OWNERSHIP_LINE59_PROBES = (
    "  QAS01TracePV 'A1_PENDING_EMPTY=' , ⍕MonsterBasePendingIsEmpty a1",
    "  QAS01TracePV 'A1_PENDING_SHAPE=' , ⍕⍴⊃a1[CTX_PENDING]",
    "  QAS01TracePV 'A1_PENDING_VALUE=' , ⍕⊃a1[CTX_PENDING]",
    "  QAS01TracePV 'A1_ROLLBACK_EMPTY=' , ⍕MonsterBaseRollbackIsEmpty a1",
    "  QAS01TracePV 'A1_ROLLBACK_SHAPE=' , ⍕⍴⊃a1[CTX_ROLLBACK]",
    "  QAS01TracePV 'A1_ROLLBACK_VALUE=' , ⍕⊃a1[CTX_ROLLBACK]",
    "  QAS01TracePV 'A3_PENDING_EMPTY=' , ⍕MonsterBasePendingIsEmpty a3",
    "  QAS01TracePV 'A3_PENDING_SHAPE=' , ⍕⍴⊃a3[CTX_PENDING]",
    "  QAS01TracePV 'A3_PENDING_VALUE=' , ⍕⊃a3[CTX_PENDING]",
    "  QAS01TracePV 'A3_ROLLBACK_EMPTY=' , ⍕MonsterBaseRollbackIsEmpty a3",
    "  QAS01TracePV 'A3_ROLLBACK_SHAPE=' , ⍕⍴⊃a3[CTX_ROLLBACK]",
    "  QAS01TracePV 'A3_ROLLBACK_VALUE=' , ⍕⊃a3[CTX_ROLLBACK]",
    "  QAS01TracePV 'A3_STATUS=' , ⍕⊃a3[CTX_STATUS]",
    "  QAS01TracePV 'A3_LAST_ERROR_SHAPE=' , ⍕⍴⊃a3[CTX_LAST_ERROR]",
    "  QAS01TracePV 'A3_VALID=' , ⍕MonsterBaseValidate a3",
    "  QAS01TracePV 'A3_PENDING_EMPTY_SHAPE=' , ⍕⍴MonsterBasePendingIsEmpty a3",
    "  QAS01TracePV 'A3_PENDING_EMPTY_DR=' , ⍕⎕DR MonsterBasePendingIsEmpty a3",
    "  QAS01TracePV 'A3_SEMANTIC_SHAPE=' , ⍕⍴MonsterBaseSemanticState a3",
    "  QAS01TracePV 'A1_A3_SEMANTIC_EQUAL=' , ⍕(MonsterBaseSemanticState a1)≡MonsterBaseSemanticState a3",
)


def _marker_write(token: str, path: str) -> str:
    return f"(⎕UCS {_codes(token)}) ⎕NAPPEND ((⎕UCS {_codes(path)}) ⎕NCREATE 0)"


def _write_expr(expr: str, path: str) -> str:
    return f"(⍕({expr})) ⎕NAPPEND ((⎕UCS {_codes(path)}) ⎕NCREATE 0)"


def _write_payload_expr(expr: str, path: str) -> str:
    # EC[3] is ⎕EM: a three-row character matrix on error. Encode its shape
    # and flattened Unicode codepoints as one numeric vector so native-file
    # capture never depends on appending a rank-2 character matrix.
    encoded = f"8000001 , (⍴({expr})) , 8000002 , (⎕UCS , ({expr}))"
    return _write_expr(encoded, path)


def _default_trace_suite_paths() -> dict:
    base = pathlib.PureWindowsPath(r"D:\a\_temp\apl_german_stage01_trace")
    paths = {
        "subtest_probe_header": str(base.with_name(base.stem + "_subtest_probe_header.txt")),
        "ownership_trace": str(base.with_name(base.stem + "_ownership_trace.txt")),
        "ownership_trace_main_fx": str(base.with_name(base.stem + "_ownership_trace_main_fx.txt")),
        "ownership_trace_def_count": str(base.with_name(base.stem + "_ownership_trace_def_count.txt")),
        "ownership_trace_compile_ec": str(base.with_name(base.stem + "_ownership_trace_compile_ec.txt")),
        "ownership_trace_compile_et": str(base.with_name(base.stem + "_ownership_trace_compile_et.txt")),
        "diagnostic_setup_ownership": str(base.with_name(base.stem + "_diagnostic_setup_ownership.txt")),
    }
    for _, _, slug in SUBTEST_PROBES:
        for phase in ("start", "ec", "et", "payload"):
            paths[f"subtest_{slug}_{phase}"] = str(base.with_name(f"{base.stem}_subtest_{slug}_{phase}.txt"))
    return paths


def _subtest_probe_metadata(suite_paths: dict) -> list[dict]:
    records = []
    for line, name, slug in SUBTEST_PROBES:
        records.append({
            "line": line, "name": name, "slug": slug,
            "start_token": f"APL_GERMAN_STAGE01_SUBTEST_V3|SOURCE={SOURCE_COMMIT}|LINE={line}|NAME={name}|PHASE=START",
            "trace_end_token": f"{line:04d}E",
            "start_path": suite_paths[f"subtest_{slug}_start"],
            "ec_path": suite_paths[f"subtest_{slug}_ec"],
            "et_path": suite_paths[f"subtest_{slug}_et"],
            "payload_path": suite_paths[f"subtest_{slug}_payload"],
            "execution_name": "QAS01OwnershipTraceMain",
            "ownership_trace_path": suite_paths["ownership_trace"],
        })
    return records


def _subtest_probe_lines(probe: dict) -> list[str]:
    variable = "QAS01Subtest" + "".join(part.title() for part in probe["slug"].split("_")) + "EC"
    return [
        "  " + _marker_write(probe["start_token"], probe["start_path"]),
        "  QAS01MainTraceTie←QAS01TraceTie",
        "  QAS01TraceTie←QAS01OwnershipTraceTie",
        f"  {variable}←⎕EC '{probe['execution_name']}'",
        "  QAS01TraceTie←QAS01MainTraceTie",
        "  " + _write_expr(f"⊃{variable}[1]", probe["ec_path"]),
        "  " + _write_expr(f"⊃{variable}[2]", probe["et_path"]),
        "  " + _write_payload_expr(f"⊃{variable}[3]", probe["payload_path"]),
        f"  QAS01T '{probe['trace_end_token']}'",
        "  ⎕ERROR 'QAS01_SUBTEST_CAPTURE_STOP'",
    ]


TRACE_VALUE_HELPER = [
    "QAS01TracePV value;unused",
    "  unused←(value,⎕UCS 10) ⎕NAPPEND QAS01TraceValueTie",
]


# Historical anchors: all three corrections are now in the locked suite.
LINE237_ANCHOR = "  AssertEqual (⊂46) (⊂⍴visible) (⊂'Die normative Referenz erzeugt genau 46 sichtbare Tropfen')"
LINE237_AFTER = LINE237_ANCHOR.replace("(⊂46)", "(⊂,46)")
LINE280_ANCHOR = "  w1←WeavingUnrank (⊂1 1 1) 1"
LINE280_AFTER = "  w1←WeavingUnrank ((⊂1 1 1),(⊂1))"
TRACE_PATCHES = ((PATCH_LINE, PATCH_BEFORE, PATCH_AFTER), (237, LINE237_ANCHOR, LINE237_AFTER), (280, LINE280_ANCHOR, LINE280_AFTER))



SAUCE_TRACE_HEADER = f"APL_GERMAN_SAUCE_TRACE_V3|SOURCE={SOURCE_COMMIT}|PATCH=TRACE_ONLY+POSTSTIR_ALIAS+SHAPE_CAPTURE|FUNCTION=Sauce|"
SAUCE_TRACE_SUBSTITUTION = (
    "  final←PostStir12 after",
    "  final←QAS01PostStir12Main after",
    "TRANSIENT_QA_ALIAS_ONLY",
)
SAUCE_TRACE_STEPS = (
    ("  counts←c WorkCounts t", "S001S", "S001E"),
    ("  hidden←BuildHidden counts", "S002S", "S002E"),
    ("  visible←counts BuildVisible hidden", "S003S", "S003E"),
    ("  bowls←InitialBowls counts", "S004S", "S004E"),
    ("  pair←bowls ApplyVisible visible", "S005S", "S005E"),
    ("  after←⊃pair[1]", "S006S", "S006E"),
    ("  order46←⊃pair[2]", "S007S", "S007E"),
    ("  final←PostStir12 after", "S008S", "S008E"),
    ("  z←(⊂final),(⊂order46)", "S009S", "S009E"),
)
SAUCE_TRACE_TOKENS = tuple(
    token for _, start, end in SAUCE_TRACE_STEPS for token in (start, end)
)

POSTSTIR_TRACE_HEADER = f"APL_GERMAN_POSTSTIR_TRACE_V3|SOURCE={SOURCE_COMMIT}|PATCH=TRACE_ONLY+PERMUTATION_ALIAS+SHAPE_CAPTURE|FUNCTION=PostStir12|"
POSTSTIR_TRACE_SUBSTITUTION = (
    "      order←PermutationUnrank1 rank",
    "      order←QAS01PermutationUnrank1Main rank",
    "TRANSIENT_QA_ALIAS_ONLY",
)
POSTSTIR_TRACE_HELPER = [
    "QAS01PT token;unused",
    "  unused←token ⎕NAPPEND QAS01PostStirTie",
]
POSTSTIR_OUTER_STEPS = (
    ("      old←bowls", "P001S", "P001E"),
    ("      saved←PostStirSavedSum (⊂old) stir", "P002S", "P002E"),
    ("      rank←1+(720 RegularMod (saved-1))", "P003S", "P003E"),
    ("      order←PermutationUnrank1 rank", "P004S", "P004E"),
    ("      nextBowls←6⍴0x", "P005S", "P005E"),
)
POSTSTIR_INNER_STEPS = (
    ("          id←order[position]", "P007S", "P007E"),
    ("          prev←order[6 Wrap1 (position-1)]", "P008S", "P008E"),
    ("          next←order[6 Wrap1 (position+1)]", "P009S", "P009E"),
    ("          s←old[id]+(3×old[prev])+(5×old[next])+saved+stir+(position×position)", "P010S", "P010E"),
    ("          nextBowls[id]←Save ((s×s)+(7×old[prev]×old[next]))", "P011S", "P011E"),
)
POSTSTIR_TRACE_STEPS = POSTSTIR_OUTER_STEPS + POSTSTIR_INNER_STEPS + (
    ("      bowls←nextBowls", "P012S", "P012E"),
    ("  z←bowls", "P013S", "P013E"),
)


def _poststir_trace_tokens() -> tuple[str, ...]:
    tokens = ["P000S"]
    for _ in range(12):
        for _, start, end in POSTSTIR_OUTER_STEPS:
            tokens.extend((start, end))
        tokens.append("P006S")
        for _ in range(6):
            for _, start, end in POSTSTIR_INNER_STEPS:
                tokens.extend((start, end))
        tokens.extend(("P006E", "P012S", "P012E"))
    tokens.extend(("P000E", "P013S", "P013E"))
    return tuple(tokens)


POSTSTIR_TRACE_TOKENS = _poststir_trace_tokens()

PERMUTATION_TRACE_HEADER = f"APL_GERMAN_PERMUTATION_TRACE_V1|SOURCE={SOURCE_COMMIT}|PATCH=TRACE_ONLY|FUNCTION=PermutationUnrank1|"
PERMUTATION_VALUE_HEADER = f"APL_GERMAN_PERMUTATION_VALUES_V1|SOURCE={SOURCE_COMMIT}|FUNCTION=PermutationUnrank1|"
SAVED_SUM_AB_INPUT = (
    158647627791824705753458596359979774258,
    53737453411033753933621896344530133343,
    5850566851108052745653019732167070087,
    121053834370018962014234508229559060928,
    77488486037977078204305482951744071156,
    24212665747035624126930420082272675784,
)
SAVED_SUM_AB_HEADER = f"APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE={SOURCE_COMMIT}|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|"


SAVED_SUM_AB_HELPER = [
    "QAS01SavedSumABPV value;unused",
    "  unused←(value,⎕UCS 10) ⎕NAPPEND QAS01SavedSumABTie",
]


def build_saved_sum_ab_definition(values_path: str) -> list[str]:
    old = " ".join(f"{value}x" for value in SAVED_SUM_AB_INPUT)
    return [
        "z←QAS01SavedSumABMain token;old;args;bowlsA;bowlsB;stir;savedA;savedB;expectedA;expectedB;rankA;rankB;aUnrankEC;bUnrankEC",
        f"  QAS01SavedSumABTie←(⎕UCS {_codes(values_path)}) ⎕NCREATE 0",
        "  QAS01SavedSumABPV ⎕UCS " + _codes(SAVED_SUM_AB_HEADER),
        f"  old←{old}",
        "  args←(⊂old) 1",
        "  bowlsA←⊃args[1]",
        "  bowlsB←⊃⊃args[1]",
        "  stir←args[2]",
        "  QAS01SavedSumABPV 'A_BOWLS_SHAPE=' , ⍕⍴bowlsA",
        "  QAS01SavedSumABPV 'A_BOWLS_DR=' , ⍕⎕DR bowlsA",
        "  QAS01SavedSumABPV 'B_BOWLS_SHAPE=' , ⍕⍴bowlsB",
        "  QAS01SavedSumABPV 'B_BOWLS_DR=' , ⍕⎕DR bowlsB",
        "  savedA←Save ((+/bowlsA)+(149×stir))",
        "  savedB←Save ((+/bowlsB)+(149×stir))",
        "  expectedA←old+149",
        "  expectedB←Save ((+/old)+(149×stir))",
        "  QAS01SavedSumABPV 'A_SAVED_SHAPE=' , ⍕⍴savedA",
        "  QAS01SavedSumABPV 'A_SAVED_DR=' , ⍕⎕DR savedA",
        "  QAS01SavedSumABPV 'A_SAVED_CONTENT_SHAPE=' , ⍕⍴⊃savedA",
        "  QAS01SavedSumABPV 'A_SAVED_VALUE=' , ⍕savedA",
        "  QAS01SavedSumABPV 'A_CONTENT_MATCH=' , ⍕(⊃savedA)≡expectedA",
        "  QAS01SavedSumABPV 'B_SAVED_SHAPE=' , ⍕⍴savedB",
        "  QAS01SavedSumABPV 'B_SAVED_DR=' , ⍕⎕DR savedB",
        "  QAS01SavedSumABPV 'B_SAVED_VALUE=' , ⍕savedB",
        "  QAS01SavedSumABPV 'B_SCALAR_MATCH=' , ⍕savedB≡expectedB",
        "  rankA←1+(720 RegularMod (savedA-1))",
        "  rankB←1+(720 RegularMod (savedB-1))",
        "  QAS01SavedSumABPV 'A_RANK_SHAPE=' , ⍕⍴rankA",
        "  QAS01SavedSumABPV 'A_RANK_DR=' , ⍕⎕DR rankA",
        "  QAS01SavedSumABPV 'A_RANK_CONTENT_SHAPE=' , ⍕⍴⊃rankA",
        "  QAS01SavedSumABPV 'A_RANK_VALUE=' , ⍕rankA",
        "  QAS01SavedSumABPV 'B_RANK_SHAPE=' , ⍕⍴rankB",
        "  QAS01SavedSumABPV 'B_RANK_DR=' , ⍕⎕DR rankB",
        "  QAS01SavedSumABPV 'B_RANK_VALUE=' , ⍕rankB",
        "  aUnrankEC←⎕EC 'QAS01OrderA←PermutationUnrank1 rankA'",
        "  bUnrankEC←⎕EC 'QAS01OrderB←PermutationUnrank1 rankB'",
        "  QAS01SavedSumABPV 'A_UNRANK_STATUS=' , ⍕⊃aUnrankEC[1]",
        "  QAS01SavedSumABPV 'A_UNRANK_ET=' , ⍕⊃aUnrankEC[2]",
        "  QAS01SavedSumABPV 'A_UNRANK_PAYLOAD=' , ⍕⊃aUnrankEC[3]",
        "  QAS01SavedSumABPV 'B_UNRANK_STATUS=' , ⍕⊃bUnrankEC[1]",
        "  QAS01SavedSumABPV 'B_UNRANK_ET=' , ⍕⊃bUnrankEC[2]",
        "  QAS01SavedSumABPV 'B_UNRANK_PAYLOAD=' , ⍕⊃bUnrankEC[3]",
        "  :If (⊃bUnrankEC[1])∊1 2",
        "      QAS01SavedSumABPV 'B_ORDER_SHAPE=' , ⍕⍴QAS01OrderB",
        "      QAS01SavedSumABPV 'B_ORDER_DR=' , ⍕⎕DR QAS01OrderB",
        "      QAS01SavedSumABPV 'B_ORDER=' , ⍕QAS01OrderB",
        "  :EndIf",
        "  z←(⊂savedA),(⊂savedB),(⊂rankA),(⊂rankB),(⊂aUnrankEC),(⊂bUnrankEC)",
    ]


PERMUTATION_TRACE_HELPER = [
    "QAS01UT token;unused",
    "  unused←token ⎕NAPPEND QAS01PermutationTie",
]
PERMUTATION_VALUE_HELPER = [
    "QAS01PV value;unused",
    "  unused←(value,⎕UCS 10) ⎕NAPPEND QAS01PermutationValueTie",
]
PERMUTATION_LOOP_STEPS = (
    ("      slots←⍴remaining", "U006S", "U006E"),
    ("      block←Factorial (slots-1)", "U007S", "U007E"),
    ("      q←⌊rank0÷block", "U008S", "U008E"),
    ("      rank0←block RegularMod rank0", "U009S", "U009E"),
    ("      chosen←remaining[q+1]", "U010S", "U010E"),
    ("      result←result,chosen", "U011S", "U011E"),
    ("      remaining←((q+1)≠⍳⍴remaining)/remaining", "U012S", "U012E"),
)
PERMUTATION_TRACE_STEPS = (
    ("  rank0←rank1-1", "U002S", "U002E"),
    ("  remaining←⍳6", "U003S", "U003E"),
    ("  result←⍬", "U004S", "U004E"),
) + PERMUTATION_LOOP_STEPS + (
    ("  z←result", "U013S", "U013E"),
)


def _permutation_trace_tokens() -> tuple[str, ...]:
    tokens = ["U000S", "U001S", "U001E", "U002S", "U002E", "U003S", "U003E",
              "U004S", "U004E", "U005S"]
    for _ in range(6):
        for _, start, end in PERMUTATION_LOOP_STEPS:
            tokens.extend((start, end))
    tokens.extend(("U005E", "U013S", "U013E", "U000E"))
    return tuple(tokens)


PERMUTATION_TRACE_TOKENS = _permutation_trace_tokens()


def build_sauce_trace_definition(block: dict) -> tuple[list[str], list[str]]:
    if (block["name"], block["path"]) != ("Sauce", "src/normative_oracle.apl"):
        raise ValueError("SAUCE_TRACE_SOURCE_ANCHOR_MISMATCH")
    original = fx_definition_lines(block)
    expected_header = "z←c Sauce t;counts;hidden;visible;bowls;pair;after;order46;final"
    if original != [expected_header] + [line for line, _, _ in SAUCE_TRACE_STEPS]:
        raise ValueError("SAUCE_TRACE_SOURCE_ANCHOR_MISMATCH")
    traced = [original[0].replace(" Sauce ", " QAS01SauceMain ", 1)]
    tokens = []
    for line, start, end in SAUCE_TRACE_STEPS:
        rendered = SAUCE_TRACE_SUBSTITUTION[1] if line == SAUCE_TRACE_SUBSTITUTION[0] else line
        traced.extend((f"  QAS01T '{start}'", rendered, f"  QAS01T '{end}'"))
        if line == "  pair←bowls ApplyVisible visible":
            traced.extend((
                "  QAS01PV 'PAIR_SHAPE=' , ⍕⍴pair",
                "  QAS01PV 'PAIR_DR=' , ⍕⎕DR pair",
            ))
        if line == "  after←⊃pair[1]":
            traced.extend((
                "  QAS01PV 'AFTER_SHAPE=' , ⍕⍴after",
                "  QAS01PV 'AFTER_DR=' , ⍕⎕DR after",
                "  QAS01PV 'AFTER_CONTENT_SHAPE=' , ⍕⍴⊃after",
                "  QAS01PV 'AFTER_CONTENT_DR=' , ⍕⎕DR⊃after",
                "  QAS01PV 'AFTER_VALUE=' , ⍕after",
            ))
        tokens.extend((start, end))
    restored = [
        traced[0].replace(" QAS01SauceMain ", " Sauce ", 1)
    ] + [line for line in traced[1:] if not line.startswith("  QAS01T '") and not line.strip().startswith("QAS01PV '")]
    restored = [
        SAUCE_TRACE_SUBSTITUTION[0] if line == SAUCE_TRACE_SUBSTITUTION[1] else line
        for line in restored
    ]
    if restored != original or tokens != list(SAUCE_TRACE_TOKENS):
        raise ValueError("SAUCE_TRACE_REVERSE_DIFF_FAILED")
    return traced, tokens


def build_poststir_trace_definition(block: dict) -> tuple[list[str], list[str]]:
    if (block["name"], block["path"]) != ("PostStir12", "src/normative_oracle.apl"):
        raise ValueError("POSTSTIR_TRACE_SOURCE_ANCHOR_MISMATCH")
    original = fx_definition_lines(block)
    expected_header = "z←PostStir12 bowls;stir;old;saved;rank;order;nextBowls;position;id;prev;next;s"
    expected_body = [
        "  :For stir :In ⍳12",
        "      old←bowls",
        "      saved←PostStirSavedSum (⊂old) stir",
        "      rank←1+(720 RegularMod (saved-1))",
        "      order←PermutationUnrank1 rank",
        "      nextBowls←6⍴0x",
        "      :For position :In ⍳6",
        "          id←order[position]",
        "          prev←order[6 Wrap1 (position-1)]",
        "          next←order[6 Wrap1 (position+1)]",
        "          s←old[id]+(3×old[prev])+(5×old[next])+saved+stir+(position×position)",
        "          nextBowls[id]←Save ((s×s)+(7×old[prev]×old[next]))",
        "      :EndFor",
        "      bowls←nextBowls",
        "  :EndFor",
        "  z←bowls",
    ]
    if original != [expected_header] + expected_body:
        raise ValueError("POSTSTIR_TRACE_SOURCE_ANCHOR_MISMATCH")
    traced = [
        original[0].replace("PostStir12", "QAS01PostStir12Main", 1),
        "  QAS01PV 'BOWLS_SHAPE=' , ⍕⍴bowls",
        "  QAS01PV 'BOWLS_DR=' , ⍕⎕DR bowls",
        "  QAS01PV 'BOWLS_CONTENT_SHAPE=' , ⍕⍴⊃bowls",
        "  QAS01PV 'BOWLS_CONTENT_DR=' , ⍕⎕DR⊃bowls",
        "  QAS01PV 'BOWLS_VALUE=' , ⍕bowls",
    ]
    inner_end_seen = False
    outer_end_seen = False
    for line in original[1:]:
        if line == "  :For stir :In ⍳12":
            traced.extend(("  QAS01PT 'P000S'", line))
        elif line == "      :For position :In ⍳6":
            traced.extend(("      QAS01PT 'P006S'", line))
        elif line == "      :EndFor" and not inner_end_seen:
            traced.extend((line, "      QAS01PT 'P006E'"))
            inner_end_seen = True
        elif line == "  :EndFor" and not outer_end_seen:
            traced.extend((line, "  QAS01PT 'P000E'"))
            outer_end_seen = True
        else:
            step = next((item for item in POSTSTIR_OUTER_STEPS + POSTSTIR_INNER_STEPS
                         if item[0] == line), None)
            if step is None and line == "      bowls←nextBowls":
                step = (line, "P012S", "P012E")
            if step is None and line == "  z←bowls":
                step = (line, "P013S", "P013E")
            if step is None:
                traced.append(line)
            else:
                indent = line[:len(line) - len(line.lstrip())]
                rendered = POSTSTIR_TRACE_SUBSTITUTION[1] if line == POSTSTIR_TRACE_SUBSTITUTION[0] else line
                traced.extend((f"{indent}QAS01PT '{step[1]}'", rendered, f"{indent}QAS01PT '{step[2]}'"))
                captures = {
                    "      old←bowls": (
                        "      QAS01PV 'OLD_SHAPE=' , ⍕⍴old",
                        "      QAS01PV 'OLD_DR=' , ⍕⎕DR old",
                        "      QAS01PV 'OLD_CONTENT_SHAPE=' , ⍕⍴⊃old",
                        "      QAS01PV 'OLD_CONTENT_DR=' , ⍕⎕DR⊃old",
                        "      QAS01PV 'OLD_VALUE=' , ⍕old",
                    ),
                    "      saved←PostStirSavedSum (⊂old) stir": (
                        "      QAS01PV 'SAVED_SHAPE=' , ⍕⍴saved",
                        "      QAS01PV 'SAVED_DR=' , ⍕⎕DR saved",
                        "      QAS01PV 'SAVED_CONTENT_SHAPE=' , ⍕⍴⊃saved",
                        "      QAS01PV 'SAVED_CONTENT_DR=' , ⍕⎕DR⊃saved",
                        "      QAS01PV 'SAVED_VALUE=' , ⍕saved",
                    ),
                    "      rank←1+(720 RegularMod (saved-1))": (
                        "      QAS01PV 'RANK_SHAPE=' , ⍕⍴rank",
                        "      QAS01PV 'RANK_DR=' , ⍕⎕DR rank",
                        "      QAS01PV 'RANK_CONTENT_SHAPE=' , ⍕⍴⊃rank",
                        "      QAS01PV 'RANK_CONTENT_DR=' , ⍕⎕DR⊃rank",
                        "      QAS01PV 'RANK_VALUE=' , ⍕rank",
                    ),
                }
                traced.extend(captures.get(line, ()))
    restored = [traced[0].replace("QAS01PostStir12Main", "PostStir12", 1)]
    restored += [line for line in traced[1:] if not line.strip().startswith("QAS01PT '") and not line.strip().startswith("QAS01PV '")]
    restored = [POSTSTIR_TRACE_SUBSTITUTION[0] if line == POSTSTIR_TRACE_SUBSTITUTION[1] else line for line in restored]
    if restored != original or not inner_end_seen or not outer_end_seen:
        raise ValueError("POSTSTIR_TRACE_REVERSE_DIFF_FAILED")
    return traced, list(POSTSTIR_TRACE_TOKENS)


def build_permutation_trace_definition(block: dict) -> tuple[list[str], list[str]]:
    if (block["name"], block["path"]) != ("PermutationUnrank1", "src/normative_oracle.apl"):
        raise ValueError("PERMUTATION_TRACE_SOURCE_ANCHOR_MISMATCH")
    original = fx_definition_lines(block)
    expected_header = "z←PermutationUnrank1 rank1;rank0;remaining;result;slots;block;q;chosen"
    expected_body = [
        "  :If (rank1<1)∨rank1>720",
        "      ⎕ERROR 'Ein Permutationsrang muss zwischen eins und 720 liegen.'",
        "  :EndIf",
        "  rank0←rank1-1",
        "  remaining←⍳6",
        "  result←⍬",
        "  :While 0<⍴remaining",
        "      slots←⍴remaining",
        "      block←Factorial (slots-1)",
        "      q←⌊rank0÷block",
        "      rank0←block RegularMod rank0",
        "      chosen←remaining[q+1]",
        "      result←result,chosen",
        "      remaining←((q+1)≠⍳⍴remaining)/remaining",
        "  :EndWhile",
        "  z←result",
    ]
    if original != [expected_header] + expected_body:
        raise ValueError("PERMUTATION_TRACE_SOURCE_ANCHOR_MISMATCH")
    traced = [original[0].replace("PermutationUnrank1", "QAS01PermutationUnrank1Main", 1),
              "  QAS01UT 'U000S'",
              "  QAS01PV 'RANK1=' , ⍕rank1",
              "  QAS01PV 'RANK1_SHAPE=' , ⍕⍴rank1",
              "  QAS01PV 'RANK1_DR=' , ⍕⎕DR rank1",
              "  QAS01PV 'RANK1_CONTENT_SHAPE=' , ⍕⍴⊃rank1",
              "  QAS01PV 'RANK1_CONTENT_DR=' , ⍕⎕DR⊃rank1",
              "  QAS01PV 'RANK1_CONTENT_VALUE=' , ⍕⊃rank1",
              "  QAS01PV 'RANGE_OK=' , ⍕(rank1≥1)∧rank1≤720"]
    capture = {
        "  rank0←rank1-1": ("RANK0", "rank0"),
        "  remaining←⍳6": ("REMAINING", "remaining"),
        "  result←⍬": ("RESULT", "result"),
        "      slots←⍴remaining": ("SLOTS", "slots"),
        "      block←Factorial (slots-1)": ("BLOCK", "block"),
        "      q←⌊rank0÷block": ("Q", "q"),
        "      rank0←block RegularMod rank0": ("RANK0", "rank0"),
        "      chosen←remaining[q+1]": ("CHOSEN", "chosen"),
        "      result←result,chosen": ("RESULT", "result"),
        "      remaining←((q+1)≠⍳⍴remaining)/remaining": ("REMAINING", "remaining"),
        "  z←result": ("FINAL_RESULT", "z"),
    }
    while_start_seen = False
    while_end_seen = False
    for line in original[1:]:
        if line == "  :If (rank1<1)∨rank1>720":
            traced.extend(("  QAS01UT 'U001S'", line))
        elif line == "  :EndIf":
            traced.extend((line, "  QAS01UT 'U001E'"))
        elif line == "  :While 0<⍴remaining":
            traced.extend(("  QAS01UT 'U005S'", line))
            while_start_seen = True
        elif line == "  :EndWhile":
            traced.extend((line, "  QAS01UT 'U005E'"))
            while_end_seen = True
        else:
            step = next((item for item in PERMUTATION_TRACE_STEPS if item[0] == line), None)
            if step is None:
                traced.append(line)
            else:
                indent = line[:len(line) - len(line.lstrip())]
                traced.append(f"{indent}QAS01UT '{step[1]}'")
                traced.append(line)
                if line in capture:
                    label, variable = capture[line]
                    traced.append(f"{indent}QAS01PV '{label}=' , ⍕{variable}")
                traced.append(f"{indent}QAS01UT '{step[2]}'")
    traced.append("  QAS01UT 'U000E'")
    restored = [traced[0].replace("QAS01PermutationUnrank1Main", "PermutationUnrank1", 1)]
    restored += [line for line in traced[1:]
                 if not line.strip().startswith("QAS01UT '") and not line.strip().startswith("QAS01PV '")]
    if restored != original or not while_start_seen or not while_end_seen:
        raise ValueError("PERMUTATION_TRACE_REVERSE_DIFF_FAILED")
    return traced, list(PERMUTATION_TRACE_TOKENS)


def build_trace_definition(block: dict, suite_paths: dict | None = None) -> tuple[list[str], list[str]]:
    if (block["name"], block["path"], block["start_line"], block["end_line"]) != (
        "RunStage01Tests", "test/stage01_tests.apl", 171, 328
    ):
        raise ValueError("TRACE_SOURCE_ANCHOR_MISMATCH")
    original = fx_definition_lines(block)
    if not original[0].startswith("RunStage01Tests;"):
        raise ValueError("TRACE_HEADER_MISMATCH")
    if suite_paths is None:
        suite_paths = _default_trace_suite_paths()
    # No transient statement changes: require exact corrected locked anchors.
    for line, before, after in TRACE_PATCHES:
        index = line - block["start_line"]
        if not 0 <= index < len(original) or original[index] != after:
            raise ValueError(f"LINE{line}_LOCKED_ANCHOR_MISMATCH")
    line315_index = 315 - block["start_line"]
    if not 0 <= line315_index < len(original) or original[line315_index] != TRACE_LINE315_ANCHOR:
        raise ValueError("LINE315_PROBE_ANCHOR_MISMATCH")
    line316_index = 316 - block["start_line"]
    if not 0 <= line316_index < len(original) or original[line316_index] != TRACE_LINE316_ANCHOR:
        raise ValueError("LINE316_PROBE_ANCHOR_MISMATCH")
    for line_no, name, _slug in SUBTEST_PROBES:
        index = line_no - block["start_line"]
        if not 0 <= index < len(original) or original[index] != f"  {name}":
            raise ValueError(f"SUBTEST_LINE{line_no}_SOURCE_ANCHOR_MISMATCH")
    probe_records = _subtest_probe_metadata(suite_paths)
    probe_blocks = {probe["line"]: _subtest_probe_lines(probe) for probe in probe_records}
    starts = {a for a, _ in TRACE_GROUPS}
    ends = {b for _, b in TRACE_GROUPS}
    covered = [n for a, b in TRACE_GROUPS for n in range(a, b + 1)]
    actual = [171 + i for i, line in enumerate(original[1:], 1) if line.strip()]
    if sorted(covered) != actual or len(covered) != len(set(covered)):
        raise ValueError("TRACE_SPAN_COVERAGE_MISMATCH")
    traced = ["QAS01TraceMain" + original[0][len("RunStage01Tests"):]]
    tokens = []
    for n, line in enumerate(original[1:], 172):
        if n in starts:
            token = f"{n:04d}S"
            traced.append(f"  QAS01T '{token}'")
            tokens.append(token)
        if n == 315:
            # A/B was independently proved in Native run 47441938506; reuse it.
            traced.append(TRACE_LINE315_ALIAS_PATCHED_LINE)
        elif n == 316:
            # A/B was independently proved in Native run 47441938506; reuse it.
            traced.append(TRACE_LINE316_ALIAS_PATCHED_LINE)
        elif n in probe_blocks:
            traced.extend(probe_blocks[n])
        else:
            traced.append(line)
        if n in ends:
            token = f"{n:04d}E"
            traced.append(f"  QAS01T '{token}'")
            tokens.append(token)
    injected_subtest_lines = {line for lines in probe_blocks.values() for line in lines}
    injected_subtest_first = {
        lines[0]: original[line_no - block["start_line"]]
        for line_no, lines in probe_blocks.items()
    }
    restored = [original[0]]
    for line in traced[1:]:
        if line.startswith("  QAS01T '") or line in TRACE_LINE315_PROBES or line in TRACE_LINE316_PROBES:
            continue
        if line in injected_subtest_first:
            restored.append(injected_subtest_first[line])
            continue
        if line in injected_subtest_lines:
            continue
        if line == TRACE_LINE315_ALIAS_PATCHED_LINE:
            restored.append(TRACE_LINE315_ANCHOR)
        elif line == TRACE_LINE316_ALIAS_PATCHED_LINE:
            restored.append(TRACE_LINE316_ANCHOR)
        else:
            restored.append(line)
    if restored != original:
        raise ValueError("TRACE_UNAUTHORIZED_STATEMENT_CHANGED")
    return traced, tokens


def build_ownership_trace_definition(block: dict) -> tuple[list[str], list[str], list[dict]]:
    if (block["name"], block["path"], block["start_line"], block["end_line"]) != (
        "RunStage01OwnershipTests", "test/stage01_tests.apl", 21, 96
    ):
        raise ValueError("OWNERSHIP_TRACE_SOURCE_ANCHOR_MISMATCH")
    original = fx_definition_lines(block)
    if not original[0].startswith("RunStage01OwnershipTests;"):
        raise ValueError("OWNERSHIP_TRACE_HEADER_MISMATCH")
    traced = [original[0].replace("RunStage01OwnershipTests", "QAS01OwnershipTraceMain", 1)]
    tokens = []
    source_map = []
    for index, line in enumerate(original[1:], 1):
        if not line.strip():
            traced.append(line)
            continue
        ordinal = len(source_map) + 1
        start_token = f"O{ordinal:03d}S"
        end_token = f"O{ordinal:03d}E"
        indent = line[:len(line) - len(line.lstrip())]
        if "⍝" in line:
            traced.extend((f"{indent}QAS01T '{start_token}'", line, f"{indent}QAS01T '{end_token}'"))
        else:
            traced.append(f"{indent}QAS01T '{start_token}' ⋄ {line.lstrip()} ⋄ QAS01T '{end_token}'")
        tokens.extend((start_token, end_token))
        source_map.append({
            "ordinal": ordinal,
            "source_line": block["start_line"] + index,
            "statement": line.strip(),
            "start_token": start_token,
            "end_token": end_token,
        })
    restored = [traced[0].replace("QAS01OwnershipTraceMain", "RunStage01OwnershipTests", 1)]
    for line in traced[1:]:
        stripped = line.lstrip()
        if stripped.startswith("QAS01T 'O") and line.endswith("'") and " ⋄ " not in line:
            continue
        if stripped.startswith("QAS01T 'O") and " ⋄ " in line:
            prefix, remainder = line.split(" ⋄ ", 1)
            statement, suffix = remainder.rsplit(" ⋄ QAS01T '", 1)
            indent = prefix[:len(prefix) - len(prefix.lstrip())]
            if not prefix.strip().endswith("S'") or not suffix.endswith("'"):
                raise ValueError("OWNERSHIP_TRACE_INLINE_MARKER_MALFORMED")
            restored.append(indent + statement)
            continue
        restored.append(line)
    if restored != original or not source_map:
        raise ValueError("OWNERSHIP_TRACE_REVERSE_DIFF_FAILED")
    return traced, tokens, source_map


def build_ownership_line39_probe_definition(traced: list[str], source_map: list[dict]) -> tuple[list[str], dict]:
    matches = [entry for entry in source_map if entry["source_line"] == 39]
    if len(matches) != 1 or matches[0]["statement"] != OWNERSHIP_LINE39_ANCHOR.strip():
        raise ValueError("OWNERSHIP_LINE39_PROBE_SOURCE_ANCHOR_MISMATCH")
    entry = matches[0]
    indent = OWNERSHIP_LINE39_ANCHOR[:len(OWNERSHIP_LINE39_ANCHOR) - len(OWNERSHIP_LINE39_ANCHOR.lstrip())]
    start = f"{indent}QAS01T '{entry['start_token']}'"
    end = f"{indent}QAS01T '{entry['end_token']}'"
    inline = f"{indent}QAS01T '{entry['start_token']}' ⋄ {OWNERSHIP_LINE39_ANCHOR.lstrip()} ⋄ QAS01T '{entry['end_token']}'"
    if traced.count(inline) != 1 or len(OWNERSHIP_LINE39_PROBES) != 14:
        raise ValueError("OWNERSHIP_LINE39_PROBE_INSERTION_ANCHOR_INVALID")

    def reverse(candidate: list[str]) -> list[str]:
        restored = [candidate[0].replace("QAS01OwnershipTraceMain", "RunStage01OwnershipTests", 1)]
        for line in candidate[1:]:
            if line in OWNERSHIP_LINE39_PROBES:
                continue
            stripped = line.lstrip()
            if stripped.startswith("QAS01T 'O") and line.endswith("'") and " ⋄ " not in line:
                continue
            if stripped.startswith("QAS01T 'O") and " ⋄ " in line:
                prefix, remainder = line.split(" ⋄ ", 1)
                statement, suffix = remainder.rsplit(" ⋄ QAS01T '", 1)
                line_indent = prefix[:len(prefix) - len(prefix.lstrip())]
                if not prefix.strip().endswith("S'") or not suffix.endswith("'"):
                    raise ValueError("OWNERSHIP_LINE39_PROBE_REVERSE_MARKER_INVALID")
                restored.append(line_indent + statement)
                continue
            restored.append(line)
        return restored

    patched = list(traced)
    index = patched.index(inline)
    patched[index:index + 1] = [start, *OWNERSHIP_LINE39_PROBES, OWNERSHIP_LINE39_ANCHOR, end]
    if reverse(patched) != reverse(traced):
        raise ValueError("OWNERSHIP_LINE39_PROBE_REVERSE_DIFF_FAILED")
    if patched.count(OWNERSHIP_LINE39_ANCHOR) != 1:
        raise ValueError("OWNERSHIP_LINE39_PROBE_SOURCE_DUPLICATION")
    probe_index = patched.index(start)
    expected_block = [start, *OWNERSHIP_LINE39_PROBES, OWNERSHIP_LINE39_ANCHOR, end]
    if patched[probe_index:probe_index + len(expected_block)] != expected_block:
        raise ValueError("OWNERSHIP_LINE39_PROBE_ORDER_INVALID")
    return patched, {
        "ownership_line39_probe_header": OWNERSHIP_LINE39_HEADER,
        "ownership_line39_probe_source_line": 39,
        "ownership_line39_probe_source_anchor": OWNERSHIP_LINE39_ANCHOR,
        "ownership_line39_probe_lines": list(OWNERSHIP_LINE39_PROBES),
        "ownership_line39_probe_diagnostic_only": True,
        "ownership_line39_probe_source_unchanged": True,
        "ownership_line39_probe_reexecuted": True,
        "ownership_line39_probe_reverse_diff_exact": True,
    }


def build_ownership_line39_alias_definition(
    traced: list[str], source_map: list[dict], qa_commit: str = "LOCAL"
) -> tuple[list[str], dict]:
    matches = [entry for entry in source_map if entry["source_line"] == 39]
    if len(matches) != 1 or matches[0]["statement"] != OWNERSHIP_LINE39_ANCHOR.strip():
        raise ValueError("OWNERSHIP_LINE39_ALIAS_SOURCE_ANCHOR_MISMATCH")
    entry = matches[0]
    indent = OWNERSHIP_LINE39_ANCHOR[:len(OWNERSHIP_LINE39_ANCHOR) - len(OWNERSHIP_LINE39_ANCHOR.lstrip())]
    before = (
        f"{indent}QAS01T '{entry['start_token']}' ⋄ "
        f"{OWNERSHIP_LINE39_ANCHOR.lstrip()} ⋄ QAS01T '{entry['end_token']}'"
    )
    after = (
        f"{indent}QAS01T '{entry['start_token']}' ⋄ "
        f"{OWNERSHIP_LINE39_ALIAS_PATCHED_LINE.lstrip()} ⋄ QAS01T '{entry['end_token']}'"
    )
    if traced.count(before) != 1:
        raise ValueError("OWNERSHIP_LINE39_ALIAS_INSERTION_ANCHOR_INVALID")

    patched = list(traced)
    patched[patched.index(before)] = after

    def reverse(candidate: list[str]) -> list[str]:
        restored = [candidate[0].replace("QAS01OwnershipTraceMain", "RunStage01OwnershipTests", 1)]
        for line in candidate[1:]:
            stripped = line.lstrip()
            if stripped.startswith("QAS01T 'O") and line.endswith("'") and " ⋄ " not in line:
                continue
            if stripped.startswith("QAS01T 'O") and " ⋄ " in line:
                prefix, remainder = line.split(" ⋄ ", 1)
                statement, suffix = remainder.rsplit(" ⋄ QAS01T '", 1)
                line_indent = prefix[:len(prefix) - len(prefix.lstrip())]
                if not prefix.strip().endswith("S'") or not suffix.endswith("'"):
                    raise ValueError("OWNERSHIP_LINE39_ALIAS_REVERSE_MARKER_INVALID")
                if statement == OWNERSHIP_LINE39_ALIAS_PATCHED_LINE.lstrip():
                    statement = OWNERSHIP_LINE39_ANCHOR.lstrip()
                restored.append(line_indent + statement)
                continue
            restored.append(line)
        return restored

    if reverse(patched) != reverse(traced):
        raise ValueError("OWNERSHIP_LINE39_ALIAS_REVERSE_DIFF_FAILED")
    if patched.count(after) != 1 or patched.count(before) != 0:
        raise ValueError("OWNERSHIP_LINE39_ALIAS_PATCH_CARDINALITY_INVALID")
    return patched, {
        "ownership_line39_alias_header": ownership_line39_alias_header(qa_commit),
        "ownership_line39_alias_source_line": 39,
        "ownership_line39_alias_source_anchor": OWNERSHIP_LINE39_ANCHOR,
        "ownership_line39_alias_patched_line": OWNERSHIP_LINE39_ALIAS_PATCHED_LINE,
        "ownership_line39_alias_diagnostic_only": True,
        "ownership_line39_alias_source_unchanged": True,
        "ownership_line39_alias_reverse_diff_exact": True,
        "ownership_line39_alias_ab_probes_reexecuted": False,
    }


def build_stage01_chunked(raw: bytes, root: pathlib.Path, marker: str) -> tuple[bytes, dict]:
    locked = load_locked_sources(root)
    blocks = locked["blocks"]
    manifest = locked["manifest"]
    if len(blocks) != EXPECTED_TOTAL_FUNCTIONS or len(manifest["ordered_files"]) != 5:
        raise ValueError("STAGE01_SOURCE_LOCK_COUNT_INVALID")
    names = [block["name"] for block in blocks]
    if len(set(names)) != EXPECTED_TOTAL_FUNCTIONS or "RunStage01Tests" not in names:
        raise ValueError("STAGE01_LOCKED_FUNCTION_INVENTORY_INVALID")

    base, base_meta = make_canary(raw, marker, mode="display")
    path_obj = pathlib.PureWindowsPath(marker)
    chunk_programs = []
    chunk_records = []
    # The original final five-function expression was 79,231 APL characters.
    # Native evidence confirmed FX=90; it never confirmed FX=95.
    # Isolate each of the final five locked test functions without changing source.
    ranges = [(start, start + CHUNK_SIZE) for start in range(0, TAIL_START, CHUNK_SIZE)]
    ranges.extend((start, start + TAIL_CHUNK_SIZE)
                  for start in range(TAIL_START, EXPECTED_TOTAL_FUNCTIONS, TAIL_CHUNK_SIZE))
    if tuple(after for _, after in ranges) != EXPECTED_CHUNK_BOUNDARIES:
        raise ValueError("STAGE01_CHUNK_BOUNDARIES_CHANGED")
    for start, after in ranges:
        parts = []
        if start == 0:
            parts.extend([
                "⎕FX " + nested_fx_expression(PREFIX_HELPER),
                "⎕FX " + nested_fx_expression(ASSERT_HELPER),
                "Stage01PrefixCount←0",
            ])
        for block in blocks[start:after]:
            parts.append(
                f"(⎕UCS {_codes(block['name'])}) Stage01PrefixFix "
                + nested_fx_expression(fx_definition_lines(block))
            )
        token = (
            f"APL_GERMAN_STAGE01_CHUNK_V1|SOURCE={SOURCE_COMMIT}|FX=95"
            f"|AFTER={after:02d}|NAME={names[after - 1]}"
        )
        path = str(path_obj.with_name(f"{path_obj.stem}_after_{after:02d}.txt"))
        parts.extend([
            f"{after} Stage01ChunkAssert 0",
            marker_write(token, path),
        ])
        inner = " ⋄ ".join(parts)
        chunk_programs.append(inner)
        chunk_records.append({
            "after": after,
            "fx_in_chunk": after - start,
            "name": names[after - 1],
            "marker_path": path,
            "token": token,
            "expected_bytes": len(token.encode("ascii")),
            "token_sha256": hashlib.sha256(token.encode("ascii")).hexdigest(),
            "inner_chars": len(inner),
            "inner_sha256": hashlib.sha256(inner.encode("utf-8")).hexdigest(),
        })

    # Crucial: test execution and final marker must be in the SAME controlled
    # expression. If the original RunStage01Tests signals an APL error, the
    # marker expression that follows it must never execute.
    suite_paths = {name: str(path_obj.with_name(f"{path_obj.stem}_suite_{name}.txt"))
                   for name in ("start", "return", "ec", "et", "payload", "done", "ownership_trace",
                                "ownership_trace_main_fx", "ownership_trace_def_count",
                                "ownership_trace_compile_ec", "ownership_trace_compile_et",
                                "diagnostic_setup_ownership",
                                "trace_helper_fx", "trace_main_fx", "trace_run_fx",
                                "trace", "trace_shape_values",
                                "trace_value_helper_fx", "trace_value_helper_compile_ec",
                                "trace_value_helper_compile_et", "trace_value_helper_compile_payload",
                                "trace_ec", "trace_et", "trace_payload",
                                "trace_def_count", "trace_compile_ec", "trace_compile_et", "trace_compile_payload",
                                "sauce_trace", "sauce_trace_ec", "sauce_trace_et", "sauce_trace_payload",
                                "sauce_trace_def_count", "sauce_trace_compile_ec", "sauce_trace_compile_et",
                                "sauce_trace_compile_payload", "sauce_trace_main_fx",
                                "poststir_trace", "poststir_trace_helper_fx", "poststir_trace_helper_compile_ec",
                                "poststir_trace_helper_compile_et", "poststir_trace_helper_compile_payload",
                                "poststir_trace_main_fx", "poststir_trace_def_count", "poststir_trace_compile_ec",
                                "poststir_trace_compile_et", "poststir_trace_compile_payload",
                                "permutation_trace", "permutation_values",
                                "permutation_trace_helper_fx", "permutation_trace_helper_compile_ec",
                                "permutation_trace_helper_compile_et", "permutation_trace_helper_compile_payload",
                                "permutation_value_helper_fx", "permutation_value_helper_compile_ec",
                                "permutation_value_helper_compile_et", "permutation_value_helper_compile_payload",
                                "permutation_trace_main_fx", "permutation_trace_def_count",
                                "permutation_trace_compile_ec", "permutation_trace_compile_et",
                                "permutation_trace_compile_payload",
                                "diagnostic_setup_helpers", "diagnostic_setup_permutation",
                                "diagnostic_setup_poststir", "diagnostic_setup_sauce",
                                "saved_sum_ab_helper_fx", "saved_sum_ab_values", "saved_sum_ab_fx", "saved_sum_ab_compile_ec", "saved_sum_ab_compile_et",
                                "saved_sum_ab_compile_payload", "saved_sum_ab_diag_ec",
                                "saved_sum_ab_ec", "saved_sum_ab_et", "saved_sum_ab_payload") }
    suite_paths["subtest_probe_header"] = str(path_obj.with_name(f"{path_obj.stem}_suite_subtest_probe_header.txt"))
    for _line, _name, _slug in SUBTEST_PROBES:
        for _phase in ("start", "ec", "et", "payload"):
            suite_paths[f"subtest_{_slug}_{_phase}"] = str(
                path_obj.with_name(f"{path_obj.stem}_suite_subtest_{_slug}_{_phase}.txt")
            )
    start_token = f"APL_GERMAN_STAGE01_START|SOURCE={SOURCE_COMMIT}"
    final_program = ("95 Stage01ChunkAssert 0 ⋄ "
                     + marker_write(start_token, suite_paths["start"])
                     + " ⋄ RunStage01Tests ⋄ "
                     + marker_write(f"APL_GERMAN_STAGE01_RETURN|SOURCE={SOURCE_COMMIT}", suite_paths["return"])
                     + " ⋄ " + marker_write(STAGE01_MARKER, marker))
    def write_expr(expr, path):
        return f"(⍕({expr})) ⎕NAPPEND ((⎕UCS {_codes(path)}) ⎕NCREATE 0)"
    # EC[1] is status, EC[2] error type, EC[3] result OR error payload.
    # Archive the payload as display text, never interpret a successful result as an error.
    # Each receipt is separately controlled: a payload conversion/write error
    # must not suppress the EC status or the final receipt-attempt marker.
    receipt_programs = [
        write_expr("⊃QAS01FinalEC[1]", suite_paths["ec"]),
        write_expr("⊃QAS01FinalEC[2]", suite_paths["et"]),
        write_expr("⊃QAS01FinalEC[3]", suite_paths["payload"]),
    ]
    # Original function stays untouched. After original EC=0, FX a separately
    # named diagnostic copy with exactly the two authorized shape corrections.
    # Its initializers run again; it can never serve as acceptance evidence.
    traced, trace_tokens = build_trace_definition(next(b for b in blocks if b["name"] == "RunStage01Tests"), suite_paths)
    subtest_probe_records = _subtest_probe_metadata(suite_paths)
    ownership_traced, ownership_tokens, ownership_source_map = build_ownership_trace_definition(
        next(b for b in blocks if b["name"] == "RunStage01OwnershipTests")
    )
    ownership_traced, ownership_line39_probe = build_ownership_line39_probe_definition(
        ownership_traced, ownership_source_map
    )
    sauce_traced, sauce_tokens = build_sauce_trace_definition(next(b for b in blocks if b["name"] == "Sauce"))
    poststir_traced, poststir_tokens = build_poststir_trace_definition(next(b for b in blocks if b["name"] == "PostStir12"))
    permutation_traced, permutation_tokens = build_permutation_trace_definition(next(b for b in blocks if b["name"] == "PermutationUnrank1"))
    # Assemble the exact nested vector in bounded fragments. Compile with a
    # short expression and capture compiler EC separately from invocation EC.
    trace_parts = []
    for i in range(0, len(traced), 16):
        lines = traced[i:i + 16]
        expr = nested_fx_expression(lines)
        if len(lines) == 1:
            expr = "(⊂" + expr + ")"
        trace_parts.append(("QAS01TraceDef←" if i == 0 else
                            "QAS01TraceDef←QAS01TraceDef,") + expr)
    trace_runner = [
        "QAS01TraceRun",
        "  QAS01DiagEC←(⊂¯1),(⊂0),(⊂'NOT_RUN')",
        "  QAS01SauceDiagEC←(⊂¯1),(⊂0),(⊂'NOT_RUN')",
        "  QAS01SavedSumABDiagEC←(⊂¯1),(⊂0),(⊂'NOT_RUN')",
        "  :If 0=⊃QAS01FinalEC[1]",
        f"      QAS01TraceTie←(⎕UCS {_codes(suite_paths['trace'])}) ⎕NCREATE 0",
        f"      QAS01OwnershipTraceTie←(⎕UCS {_codes(suite_paths['ownership_trace'])}) ⎕NCREATE 0",
        f"      (⎕UCS {_codes(OWNERSHIP_TRACE_HEADER)}) ⎕NAPPEND QAS01OwnershipTraceTie",
        f"      QAS01TraceValueTie←(⎕UCS {_codes(suite_paths['trace_shape_values'])}) ⎕NCREATE 0",
        f"      (⎕UCS {_codes(SUBTEST_PROBE_HEADER)}) ⎕NAPPEND ((⎕UCS {_codes(suite_paths['subtest_probe_header'])}) ⎕NCREATE 0)",
        f"      QAS01TracePV ⎕UCS {_codes(TRACE_LINE315_HEADER)}",
        f"      QAS01T ⎕UCS {_codes(TRACE_HEADER)}",
        "      :If 'QAS01TraceMain'≡QAS01TraceName",
        "          QAS01DiagEC←⎕EC 'QAS01TraceMain'",
        "      :EndIf",
        "  :EndIf",
    ]
    ownership_trace_assembly_part_size = 12
    ownership_trace_parts = [
        ownership_traced[i:i + ownership_trace_assembly_part_size]
        for i in range(0, len(ownership_traced), ownership_trace_assembly_part_size)
    ]
    ownership_trace_part_programs = [
        f"QAS01OwnershipTracePart{index:02d}←{nested_fx_expression(part)}"
        for index, part in enumerate(ownership_trace_parts)
    ]
    ownership_trace_part_names = [f"QAS01OwnershipTracePart{index:02d}" for index in range(len(ownership_trace_parts))]
    ownership_trace_assembly_program = write_expr(
        "QAS01SetupOwnershipEC←⎕EC ⎕UCS " + _codes(
            "QAS01OwnershipTraceDef←" + ",".join(ownership_trace_part_names)
            + " ⋄ QAS01OwnershipTraceName←'' ⋄ QAS01OwnershipTraceCompileEC←⎕EC 'QAS01OwnershipTraceName←⎕FX QAS01OwnershipTraceDef'"
            + " ⋄ " + _write_expr("QAS01OwnershipTraceName", suite_paths["ownership_trace_main_fx"])
            + " ⋄ " + _write_expr("⍴QAS01OwnershipTraceDef", suite_paths["ownership_trace_def_count"])
            + " ⋄ " + _write_expr("⊃QAS01OwnershipTraceCompileEC[1]", suite_paths["ownership_trace_compile_ec"])
            + " ⋄ " + _write_expr("⊃QAS01OwnershipTraceCompileEC[2]", suite_paths["ownership_trace_compile_et"])
        ),
        suite_paths["diagnostic_setup_ownership"],
    )
    diagnostic_programs = [
        write_expr("⎕FX " + nested_fx_expression(TRACE_HELPER), suite_paths["trace_helper_fx"]),
        "QAS01TraceName←''",
        *trace_parts,
        write_expr("⍴QAS01TraceDef", suite_paths["trace_def_count"]),
        "QAS01TraceCompileEC←⎕EC 'QAS01TraceName←⎕FX QAS01TraceDef'",
        write_expr("⊃QAS01TraceCompileEC[1]", suite_paths["trace_compile_ec"]),
        write_expr("⊃QAS01TraceCompileEC[2]", suite_paths["trace_compile_et"]),
        write_expr("⊃QAS01TraceCompileEC[3]", suite_paths["trace_compile_payload"]),
        write_expr("QAS01TraceName", suite_paths["trace_main_fx"]),
        write_expr(
            "QAS01SetupHelpersEC←⎕EC ⎕UCS " + _codes(
                "QAS01PostStirHelperName←'' ⋄ QAS01PostStirHelperDef←" + nested_fx_expression(POSTSTIR_TRACE_HELPER)
                + " ⋄ QAS01PostStirHelperCompileEC←⎕EC 'QAS01PostStirHelperName←⎕FX QAS01PostStirHelperDef'"
                + " ⋄ QAS01PermutationTraceHelperName←'' ⋄ QAS01PermutationTraceHelperDef←" + nested_fx_expression(PERMUTATION_TRACE_HELPER)
                + " ⋄ QAS01PermutationTraceHelperCompileEC←⎕EC 'QAS01PermutationTraceHelperName←⎕FX QAS01PermutationTraceHelperDef'"
                + " ⋄ QAS01PermutationValueHelperName←'' ⋄ QAS01PermutationValueHelperDef←" + nested_fx_expression(PERMUTATION_VALUE_HELPER)
                + " ⋄ QAS01PermutationValueHelperCompileEC←⎕EC 'QAS01PermutationValueHelperName←⎕FX QAS01PermutationValueHelperDef'"
                + " ⋄ QAS01TraceValueName←'' ⋄ QAS01TraceValueDef←" + nested_fx_expression(TRACE_VALUE_HELPER)
                + " ⋄ QAS01TraceValueCompileEC←⎕EC 'QAS01TraceValueName←⎕FX QAS01TraceValueDef'"
            ),
            suite_paths["diagnostic_setup_helpers"],
        ),
        *ownership_trace_part_programs,
        ownership_trace_assembly_program,
        write_expr(
            "QAS01SetupPermutationEC←⎕EC ⎕UCS " + _codes(
                "QAS01PermutationName←'' ⋄ QAS01PermutationDef←" + nested_fx_expression(permutation_traced)
                + " ⋄ QAS01PermutationCompileEC←⎕EC 'QAS01PermutationName←⎕FX QAS01PermutationDef'"
            ),
            suite_paths["diagnostic_setup_permutation"],
        ),
        write_expr("⎕FX " + nested_fx_expression(SAVED_SUM_AB_HELPER), suite_paths["saved_sum_ab_helper_fx"]),
        write_expr(
            "QAS01SetupPostStirEC←⎕EC ⎕UCS " + _codes(
                "QAS01PostStirName←'' ⋄ QAS01PostStirDef←" + nested_fx_expression(poststir_traced)
                + " ⋄ QAS01PostStirCompileEC←⎕EC 'QAS01PostStirName←⎕FX QAS01PostStirDef'"
                + " ⋄ QAS01SavedSumABName←'' ⋄ QAS01SavedSumABDef←" + nested_fx_expression(build_saved_sum_ab_definition(suite_paths["saved_sum_ab_values"]))
                + " ⋄ QAS01SavedSumABCompileEC←⎕EC 'QAS01SavedSumABName←⎕FX QAS01SavedSumABDef'"
            ),
            suite_paths["diagnostic_setup_poststir"],
        ),
        write_expr(
            "QAS01SetupSauceEC←⎕EC ⎕UCS " + _codes(
                "QAS01SauceName←'' ⋄ QAS01SauceDef←" + nested_fx_expression(sauce_traced)
                + " ⋄ QAS01SauceCompileEC←⎕EC 'QAS01SauceName←⎕FX QAS01SauceDef'"
            ),
            suite_paths["diagnostic_setup_sauce"],
        ),
        write_expr("⎕FX " + nested_fx_expression(trace_runner), suite_paths["trace_run_fx"]),
        "QAS01TraceRun",
        write_expr("⊃QAS01DiagEC[1]", suite_paths["trace_ec"]),
        write_expr("⊃QAS01DiagEC[2]", suite_paths["trace_et"]),
        write_expr("⊃QAS01DiagEC[3]", suite_paths["trace_payload"]),
        write_expr("QAS01SauceName", suite_paths["sauce_trace_main_fx"]),
        write_expr("⍴QAS01SauceDef", suite_paths["sauce_trace_def_count"]),
        write_expr("⊃QAS01SauceCompileEC[1]", suite_paths["sauce_trace_compile_ec"]),
        write_expr("⊃QAS01SauceCompileEC[2]", suite_paths["sauce_trace_compile_et"]),
        write_expr("⊃QAS01SauceCompileEC[3]", suite_paths["sauce_trace_compile_payload"]),
        write_expr("⊃QAS01SauceDiagEC[1]", suite_paths["sauce_trace_ec"]),
        write_expr("⊃QAS01SauceDiagEC[2]", suite_paths["sauce_trace_et"]),
        write_expr("⊃QAS01SauceDiagEC[3]", suite_paths["sauce_trace_payload"]),
        write_expr("QAS01PostStirHelperName", suite_paths["poststir_trace_helper_fx"]),
        write_expr("⊃QAS01PostStirHelperCompileEC[1]", suite_paths["poststir_trace_helper_compile_ec"]),
        write_expr("⊃QAS01PostStirHelperCompileEC[2]", suite_paths["poststir_trace_helper_compile_et"]),
        write_expr("⊃QAS01PostStirHelperCompileEC[3]", suite_paths["poststir_trace_helper_compile_payload"]),
        write_expr("QAS01PostStirName", suite_paths["poststir_trace_main_fx"]),
        write_expr("⍴QAS01PostStirDef", suite_paths["poststir_trace_def_count"]),
        write_expr("⊃QAS01PostStirCompileEC[1]", suite_paths["poststir_trace_compile_ec"]),
        write_expr("⊃QAS01PostStirCompileEC[2]", suite_paths["poststir_trace_compile_et"]),
        write_expr("⊃QAS01PostStirCompileEC[3]", suite_paths["poststir_trace_compile_payload"]),
        write_expr("QAS01PermutationTraceHelperName", suite_paths["permutation_trace_helper_fx"]),
        write_expr("⊃QAS01PermutationTraceHelperCompileEC[1]", suite_paths["permutation_trace_helper_compile_ec"]),
        write_expr("⊃QAS01PermutationTraceHelperCompileEC[2]", suite_paths["permutation_trace_helper_compile_et"]),
        write_expr("⊃QAS01PermutationTraceHelperCompileEC[3]", suite_paths["permutation_trace_helper_compile_payload"]),
        write_expr("QAS01PermutationValueHelperName", suite_paths["permutation_value_helper_fx"]),
        write_expr("⊃QAS01PermutationValueHelperCompileEC[1]", suite_paths["permutation_value_helper_compile_ec"]),
        write_expr("⊃QAS01PermutationValueHelperCompileEC[2]", suite_paths["permutation_value_helper_compile_et"]),
        write_expr("⊃QAS01PermutationValueHelperCompileEC[3]", suite_paths["permutation_value_helper_compile_payload"]),
        write_expr("QAS01PermutationName", suite_paths["permutation_trace_main_fx"]),
        write_expr("⍴QAS01PermutationDef", suite_paths["permutation_trace_def_count"]),
        write_expr("⊃QAS01PermutationCompileEC[1]", suite_paths["permutation_trace_compile_ec"]),
        write_expr("⊃QAS01PermutationCompileEC[2]", suite_paths["permutation_trace_compile_et"]),
        write_expr("⊃QAS01PermutationCompileEC[3]", suite_paths["permutation_trace_compile_payload"]),
        write_expr("QAS01SavedSumABName", suite_paths["saved_sum_ab_fx"]),
        write_expr("⊃QAS01SavedSumABCompileEC[1]", suite_paths["saved_sum_ab_compile_ec"]),
        write_expr("⊃QAS01SavedSumABCompileEC[2]", suite_paths["saved_sum_ab_compile_et"]),
        write_expr("⊃QAS01SavedSumABCompileEC[3]", suite_paths["saved_sum_ab_compile_payload"]),
        write_expr("⍴QAS01SavedSumABDiagEC", suite_paths["saved_sum_ab_diag_ec"]),
        write_expr("⊃QAS01SavedSumABDiagEC[1]", suite_paths["saved_sum_ab_ec"]),
        write_expr("⊃QAS01SavedSumABDiagEC[2]", suite_paths["saved_sum_ab_et"]),
        write_expr("⊃QAS01SavedSumABDiagEC[3]", suite_paths["saved_sum_ab_payload"]),
        write_expr("QAS01TraceValueName", suite_paths["trace_value_helper_fx"]),
        write_expr("⊃QAS01TraceValueCompileEC[1]", suite_paths["trace_value_helper_compile_ec"]),
        write_expr("⊃QAS01TraceValueCompileEC[2]", suite_paths["trace_value_helper_compile_et"]),
        write_expr("⊃QAS01TraceValueCompileEC[3]", suite_paths["trace_value_helper_compile_payload"]),
    ]
    # Prior line237 and line280 A/B witnesses are archived; do not repeat them.
    # Historical SavedSum A/B is not invoked; retained metadata is diagnostic only.
    receipt_programs += diagnostic_programs + [
        marker_write(f"APL_GERMAN_STAGE01_RECEIPTS_ATTEMPTED|SOURCE={SOURCE_COMMIT}", suite_paths["done"]),
    ]
    programs = chunk_programs + [final_program] + receipt_programs
    if any(len(program) >= 65000 for program in programs):
        raise ValueError("TRACE_OR_IMPORT_PROGRAM_TOO_LONG")
    # Keep assignment inside a code-point-encoded controlled expression.
    # Only quad and diamond may appear as non-ASCII glyphs in the workspace LX.
    # The original test and final marker remain in the SAME inner EC.
    capture_program = "QAS01FinalEC←⎕EC ⎕UCS " + _codes(final_program)
    outer = " ⋄ ".join(["⎕EC ⎕UCS " + _codes(p) for p in chunk_programs]
                        + ["⎕EC ⎕UCS " + _codes(capture_program)]
                        + ["⎕EC ⎕UCS " + _codes(p) for p in receipt_programs])
    serialized = outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if serialized.replace("{diamond}", "⋄").replace("{quad}", "⎕") != outer:
        raise ValueError("STAGE01_LX_ESCAPE_NOT_REVERSIBLE")
    if not serialized.isascii() or "'" in serialized or '"' in serialized:
        raise ValueError("STAGE01_LX_NOT_ASCII_QUOTE_FREE")

    gid = base_meta["lx_new_global"]
    prefix = f":{gid}=V C "
    lines = base.decode("cp1252").splitlines(keepends=True)
    hits = 0
    for i, line in enumerate(lines):
        if line.startswith(prefix):
            ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
            lines[i] = f":{gid}=V C {len(outer)} 1 {len(outer)} '{serialized}'" + ending
            hits += 1
    if hits != 1:
        raise ValueError("STAGE01_LX_GLOBAL_NOT_UNIQUE")
    candidate = "".join(lines).encode("cp1252")
    receipt = {
        "schema": "APL_GERMAN_STAGE01_CHUNKED_CANDIDATE_V1",
        "status": "GENERATED_NOT_NATIVE_VALIDATED",
        "native_executed": False,
        "stage01": "NOT_ACCEPTED",
        "source_commit": SOURCE_COMMIT,
        "source_file_count": 5,
        "source_manifest_sha256": manifest["manifest_sha256"],
        "function_count": EXPECTED_TOTAL_FUNCTIONS,
        "unique_function_count": len(set(names)),
        "function_names": names,
        "chunk_size": CHUNK_SIZE,
        "tail_start": TAIL_START,
        "tail_chunk_size": TAIL_CHUNK_SIZE,
        "chunk_count": len(chunk_records),
        "chunk_boundaries": list(EXPECTED_CHUNK_BOUNDARIES),
        "chunk_records": chunk_records,
        "test_entrypoint": "RunStage01Tests",
        "final_expression": "SAME_EC_AFTER_TEST",
        "marker_path": marker,
        "marker_token": STAGE01_MARKER,
        "suite_paths": suite_paths,
        "suite_start_token": start_token,
        "trace_header": TRACE_HEADER,
        "trace_tokens": trace_tokens,
        "trace_groups": [list(pair) for pair in TRACE_GROUPS],
        "trace_definition_lines": len(traced),
        "trace_assembly_chunks": len(trace_parts),
        "trace_definition_sha256": hashlib.sha256("\n".join(traced).encode("utf-8")).hexdigest(),
        "trace_line315_probe_header": TRACE_LINE315_HEADER,
        "trace_line315_probe_source_line": 315,
        "trace_line315_probe_source_anchor": TRACE_LINE315_ANCHOR,
        "trace_line315_probe_lines": list(TRACE_LINE315_PROBES),
        "trace_line315_probe_diagnostic_only": True,
        "trace_line315_alias_patch_diagnostic_only": True,
        "trace_line315_alias_patch_source_unchanged": True,
        "trace_line315_alias_patch_source_anchor": TRACE_LINE315_ANCHOR,
        "trace_line315_alias_patch_line": TRACE_LINE315_ALIAS_PATCHED_LINE,
        "trace_line316_probe_header": TRACE_LINE316_HEADER,
        "trace_line316_probe_source_line": 316,
        "trace_line316_probe_source_anchor": TRACE_LINE316_ANCHOR,
        "trace_line316_probe_lines": list(TRACE_LINE316_PROBES),
        "trace_line316_probe_diagnostic_only": True,
        "trace_line316_probe_source_unchanged": True,
        "trace_line316_alias_patch_diagnostic_only": True,
        "trace_line316_alias_patch_source_unchanged": True,
        "trace_line316_alias_patch_source_anchor": TRACE_LINE316_ANCHOR,
        "trace_line316_alias_patch_line": TRACE_LINE316_ALIAS_PATCHED_LINE,
        "ownership_trace_header": OWNERSHIP_TRACE_HEADER,
        "ownership_trace_alias": "QAS01OwnershipTraceMain",
        "ownership_trace_tokens": ownership_tokens,
        "ownership_trace_definition_lines": len(ownership_traced),
        "ownership_trace_definition_sha256": hashlib.sha256("\n".join(ownership_traced).encode("utf-8")).hexdigest(),
        "ownership_trace_statement_count": len(ownership_source_map),
        "ownership_trace_source_map": ownership_source_map,
        "ownership_trace_assembly_chunks": len(ownership_trace_parts),
        "ownership_trace_assembly_part_size": ownership_trace_assembly_part_size,
        "ownership_trace_part_sizes": [len(part) for part in ownership_trace_parts],
        "ownership_trace_diagnostic_only": True,
        "ownership_trace_source_unchanged": True,
        **ownership_line39_probe,
        "ownership_trace_path": suite_paths["ownership_trace"],
        "trace_line315_probe_reused_from_run": 47441938506,
        "trace_line315_probe_reexecuted": False,
        "trace_line316_probe_reused_from_run": 47441938506,
        "trace_line316_probe_reexecuted": False,
        "subtest_probe_header": SUBTEST_PROBE_HEADER,
        "subtest_probe_payload_encoding": "EC3_UCS_SHAPE_SENTINEL_V1",
        "subtest_probe_ownership_trace_alias": "QAS01OwnershipTraceMain",
        "subtest_probe_ownership_trace_separate_tie": True,
        "subtest_probe_header_path": suite_paths["subtest_probe_header"],
        "subtest_probe_lines": subtest_probe_records,
        "subtest_probe_count": len(SUBTEST_PROBES),
        "subtest_probe_diagnostic_only": True,
        "subtest_probe_one_per_run": True,
        "subtest_probe_stop_after_capture": True,
        "subtest_probe_original_source_unchanged": True,
        "trace_value_helper_definition_lines": len(TRACE_VALUE_HELPER),
        "trace_value_helper_definition_sha256": hashlib.sha256("\n".join(TRACE_VALUE_HELPER).encode("utf-8")).hexdigest(),
        "trace_diagnostic_only": True,
        "sauce_trace_header": SAUCE_TRACE_HEADER,
        "sauce_trace_tokens": sauce_tokens,
        "sauce_trace_definition_lines": len(sauce_traced),
        "sauce_trace_definition_sha256": hashlib.sha256("\n".join(sauce_traced).encode("utf-8")).hexdigest(),
        "sauce_trace_diagnostic_only": True,
        "sauce_trace_value_capture": True,
        "sauce_trace_substitution": {"before": SAUCE_TRACE_SUBSTITUTION[0],
                                     "after": SAUCE_TRACE_SUBSTITUTION[1],
                                     "scope": SAUCE_TRACE_SUBSTITUTION[2]},
        "poststir_trace_header": POSTSTIR_TRACE_HEADER,
        "poststir_trace_tokens": poststir_tokens,
        "poststir_trace_definition_lines": len(poststir_traced),
        "poststir_trace_definition_sha256": hashlib.sha256("\n".join(poststir_traced).encode("utf-8")).hexdigest(),
        "poststir_trace_diagnostic_only": True,
        "poststir_trace_value_capture": True,
        "poststir_trace_substitution": {"before": POSTSTIR_TRACE_SUBSTITUTION[0],
                                        "after": POSTSTIR_TRACE_SUBSTITUTION[1],
                                        "scope": POSTSTIR_TRACE_SUBSTITUTION[2]},
        "permutation_trace_header": PERMUTATION_TRACE_HEADER,
        "permutation_trace_tokens": permutation_tokens,
        "permutation_trace_definition_lines": len(permutation_traced),
        "permutation_trace_definition_sha256": hashlib.sha256("\n".join(permutation_traced).encode("utf-8")).hexdigest(),
        "permutation_trace_diagnostic_only": True,
        "permutation_trace_value_capture": True,
        "permutation_value_header": PERMUTATION_VALUE_HEADER,
        "permutation_value_diagnostic_only": True,
        "saved_sum_ab_header": SAVED_SUM_AB_HEADER,
        "saved_sum_ab_values_header": SAVED_SUM_AB_HEADER,
        "saved_sum_ab_input_values": [str(value) for value in SAVED_SUM_AB_INPUT],
        "saved_sum_ab_a_extraction": "bowlsA←⊃args[1]",
        "saved_sum_ab_b_extraction": "bowlsB←⊃⊃args[1]",
        "saved_sum_ab_diagnostic_only": True,
        "saved_sum_ab_execution_scope": "QAS01SavedSumABMain_OWN_VALUE_TIE",
        "trace_monkey_patch": {"patches": [{"line": line, "before": before, "after": after}
                                              for line, before, after in TRACE_PATCHES],
                               "scope": "OWNER_AUTHORIZED_LOCKED_SOURCE_ONLY",
                               "original_acceptance_unchanged": True},
        "candidate_sha256": hashlib.sha256(candidate).hexdigest(),
        "workspace_source_sha256": base_meta["input_sha256"],
        "outer_lx_chars": len(outer),
        "outer_lx_sha256": hashlib.sha256(outer.encode("utf-8")).hexdigest(),
        "max_chunk_inner_chars": max(len(p) for p in programs),
        "final_inner_sha256": hashlib.sha256(final_program.encode("utf-8")).hexdigest(),
    }
    return candidate, receipt


def build_ownership_line59_probe_definition(
    traced: str, source_map: list[dict], qa_commit: str
) -> tuple[str, dict]:
    entry = next((item for item in source_map if item["source_line"] == 59), None)
    if entry is None or entry["statement"] != OWNERSHIP_LINE59_ANCHOR.strip():
        raise ValueError("OWNERSHIP_LINE59_SOURCE_ANCHOR_MISMATCH")
    header = ownership_line59_probe_header(qa_commit)
    probes = (
        "  QAS01TracePV ⎕UCS " + _codes(header),
        *OWNERSHIP_LINE59_PROBES,
    )
    start_line = f"  QAS01T '{entry['start_token']}' ⋄ {OWNERSHIP_LINE59_ANCHOR.strip()} ⋄ QAS01T '{entry['end_token']}'"
    if traced.count(start_line) != 1:
        raise ValueError("OWNERSHIP_LINE59_TRACE_ANCHOR_NOT_UNIQUE")
    lines = traced.splitlines()
    index = lines.index(start_line)
    replacement = [
        f"  QAS01T '{entry['start_token']}'",
        *probes,
        OWNERSHIP_LINE59_ANCHOR,
        f"  QAS01T '{entry['end_token']}'",
    ]
    lines[index:index + 1] = replacement
    candidate = "\n".join(lines)

    reverse_lines = candidate.splitlines()
    for probe in probes:
        if reverse_lines.count(probe) != 1:
            raise ValueError("OWNERSHIP_LINE59_PROBE_NOT_UNIQUE")
        reverse_lines.remove(probe)
    start_token_line = f"  QAS01T '{entry['start_token']}'"
    end_token_line = f"  QAS01T '{entry['end_token']}'"
    start_index = reverse_lines.index(start_token_line)
    anchor_index = reverse_lines.index(OWNERSHIP_LINE59_ANCHOR, start_index + 1)
    end_index = reverse_lines.index(end_token_line, anchor_index + 1)
    if anchor_index != start_index + 1 or end_index != anchor_index + 1:
        raise ValueError("OWNERSHIP_LINE59_PROBE_REVERSE_ORDER_INVALID")
    reverse_lines[start_index:end_index + 1] = [start_line]
    reverse_diff_exact = "\n".join(reverse_lines) == traced
    if not reverse_diff_exact:
        raise ValueError("OWNERSHIP_LINE59_PROBE_REVERSE_DIFF_MISMATCH")
    return candidate, {
        "ownership_line59_probe_source_line": 59,
        "ownership_line59_probe_anchor": OWNERSHIP_LINE59_ANCHOR,
        "ownership_line59_probe_header": header,
        "ownership_line59_probe_lines": list(probes),
        "ownership_line59_probe_diagnostic_only": True,
        "ownership_line59_probe_source_unchanged": True,
        "ownership_line59_probe_reverse_diff_exact": reverse_diff_exact,
    }


def build_stage01_ownership_line39_candidate(
    raw: bytes, root: pathlib.Path, marker: str, qa_commit: str = "LOCAL"
) -> tuple[bytes, dict]:
    locked = load_locked_sources(root)
    blocks = locked["blocks"]
    manifest = locked["manifest"]
    if len(blocks) != EXPECTED_TOTAL_FUNCTIONS or len(manifest["ordered_files"]) != 5:
        raise ValueError("OWNERSHIP_LINE39_SOURCE_LOCK_COUNT_INVALID")
    names = [block["name"] for block in blocks]
    if len(set(names)) != EXPECTED_TOTAL_FUNCTIONS:
        raise ValueError("OWNERSHIP_LINE39_LOCKED_FUNCTION_INVENTORY_INVALID")
    required = {
        "SourceLanguageCatalogInit", "MonsterBootstrapInit", "OracleInit",
        "Stage01FixturesInit", "RunStage01OwnershipTests",
    }
    if not required.issubset(set(names)):
        raise ValueError("OWNERSHIP_LINE39_REQUIRED_ENTRYPOINT_MISSING")

    base, base_meta = make_canary(raw, marker, mode="display")
    path_obj = pathlib.PureWindowsPath(marker)
    evidence_paths = {
        "load_count": str(path_obj.with_name(path_obj.stem + "_load_count.txt")),
        "load_gate": str(path_obj.with_name(path_obj.stem + "_load_gate.txt")),
        "trace": str(path_obj.with_name(path_obj.stem + "_ownership_trace.txt")),
        "trace_values": str(path_obj.with_name(path_obj.stem + "_ownership_values.txt")),
        "trace_value_helper_fx": str(path_obj.with_name(path_obj.stem + "_trace_value_helper_fx.txt")),
        "trace_header_written": str(path_obj.with_name(path_obj.stem + "_trace_header_written.txt")),
        "trace_helper_fx": str(path_obj.with_name(path_obj.stem + "_trace_helper_fx.txt")),
        "trace_main_fx": str(path_obj.with_name(path_obj.stem + "_trace_main_fx.txt")),
        "trace_def_count": str(path_obj.with_name(path_obj.stem + "_trace_def_count.txt")),
        "trace_compile_ec": str(path_obj.with_name(path_obj.stem + "_trace_compile_ec.txt")),
        "trace_compile_et": str(path_obj.with_name(path_obj.stem + "_trace_compile_et.txt")),
        "diag_ec": str(path_obj.with_name(path_obj.stem + "_diag_ec.txt")),
        "diag_et": str(path_obj.with_name(path_obj.stem + "_diag_et.txt")),
        "setup_ec": str(path_obj.with_name(path_obj.stem + "_setup_ec.txt")),
        "setup_et": str(path_obj.with_name(path_obj.stem + "_setup_et.txt")),
        "setup_ec_full": str(path_obj.with_name(path_obj.stem + "_setup_ec_full.txt")),
        "setup_success": str(path_obj.with_name(path_obj.stem + "_setup_success.txt")),
        "done": str(path_obj.with_name(path_obj.stem + "_done.txt")),
    }
    load_gate_token = f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_LOAD_95_OK|SOURCE={SOURCE_COMMIT}|COUNT=95"
    trace_header_token = f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_TRACE_HEADER_WRITTEN|SOURCE={SOURCE_COMMIT}"
    trace_values_header_token = ownership_line59_probe_header(qa_commit)
    setup_success_token = (
        f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_SETUP_COMPLETE|SOURCE={SOURCE_COMMIT}"
        "|ALIAS=QAS01OwnershipTraceMain|LINE59_PROBE=TRUE"
    )
    if len(set(evidence_paths.values())) != len(evidence_paths):
        raise ValueError("OWNERSHIP_LINE39_EVIDENCE_PATH_COLLISION")

    ranges = [(start, start + CHUNK_SIZE) for start in range(0, TAIL_START, CHUNK_SIZE)]
    ranges.extend(
        (start, start + TAIL_CHUNK_SIZE)
        for start in range(TAIL_START, EXPECTED_TOTAL_FUNCTIONS, TAIL_CHUNK_SIZE)
    )
    if tuple(after for _, after in ranges) != EXPECTED_CHUNK_BOUNDARIES:
        raise ValueError("OWNERSHIP_LINE39_CHUNK_BOUNDARIES_CHANGED")

    chunk_programs = []
    for start, after in ranges:
        parts = []
        if start == 0:
            parts.extend([
                "⎕FX " + nested_fx_expression(PREFIX_HELPER),
                "⎕FX " + nested_fx_expression(ASSERT_HELPER),
                "Stage01PrefixCount←0",
            ])
        for block in blocks[start:after]:
            parts.append(
                f"(⎕UCS {_codes(block['name'])}) Stage01PrefixFix "
                + nested_fx_expression(fx_definition_lines(block))
            )
        chunk_programs.append(" ⋄ ".join(parts))

    ownership_traced, ownership_tokens, ownership_source_map = build_ownership_trace_definition(
        next(block for block in blocks if block["name"] == "RunStage01OwnershipTests")
    )
    ownership_traced, alias_meta = build_ownership_line39_alias_definition(
        ownership_traced, ownership_source_map, qa_commit
    )
    ownership_traced, line59_meta = build_ownership_line59_probe_definition(
        ownership_traced, ownership_source_map, qa_commit
    )
    part_size = 12
    ownership_parts = [
        ownership_traced[i:i + part_size]
        for i in range(0, len(ownership_traced), part_size)
    ]
    part_names = [f"QAS01OwnershipTracePart{index:02d}" for index in range(len(ownership_parts))]
    part_programs = [
        f"{name}←{nested_fx_expression(part)}"
        for name, part in zip(part_names, ownership_parts)
    ]

    setup_parts = [
        "95 Stage01ChunkAssert 0",
        _write_expr("Stage01PrefixCount", evidence_paths["load_count"]),
        _marker_write(load_gate_token, evidence_paths["load_gate"]),
        "SourceLanguageCatalogInit",
        "MonsterBootstrapInit",
        "OracleInit",
        "Stage01FixturesInit",
        f"QAS01TraceTie←(⎕UCS {_codes(evidence_paths['trace'])}) ⎕NCREATE 0",
        f"(⎕UCS {_codes(alias_meta['ownership_line39_alias_header'])}) ⎕NAPPEND QAS01TraceTie",
        _marker_write(trace_header_token, evidence_paths["trace_header_written"]),
        "QAS01TraceHelperName←⎕FX " + nested_fx_expression(TRACE_HELPER),
        f"QAS01TraceValueTie←(⎕UCS {_codes(evidence_paths['trace_values'])}) ⎕NCREATE 0",
        "QAS01TraceValueName←''",
        "QAS01TraceValueDef←" + nested_fx_expression(TRACE_VALUE_HELPER),
        "QAS01TraceValueCompileEC←⎕EC 'QAS01TraceValueName←⎕FX QAS01TraceValueDef'",
        f"QAS01TracePV ⎕UCS {_codes(trace_values_header_token)}",
        _write_expr("QAS01TraceValueName", evidence_paths["trace_value_helper_fx"]),
        *part_programs,
        "QAS01OwnershipTraceDef←" + ",".join(part_names),
        "QAS01OwnershipTraceName←''",
        "QAS01OwnershipTraceCompileEC←⎕EC 'QAS01OwnershipTraceName←⎕FX QAS01OwnershipTraceDef'",
        "QAS01OwnershipDiagEC←⎕EC 'QAS01OwnershipTraceMain'",
        _write_expr("QAS01TraceHelperName", evidence_paths["trace_helper_fx"]),
        _write_expr("QAS01OwnershipTraceName", evidence_paths["trace_main_fx"]),
        _write_expr("⍴QAS01OwnershipTraceDef", evidence_paths["trace_def_count"]),
        _write_expr("⊃QAS01OwnershipTraceCompileEC[1]", evidence_paths["trace_compile_ec"]),
        _write_expr("⊃QAS01OwnershipTraceCompileEC[2]", evidence_paths["trace_compile_et"]),
        _write_expr("⊃QAS01OwnershipDiagEC[1]", evidence_paths["diag_ec"]),
        _write_expr("⊃QAS01OwnershipDiagEC[2]", evidence_paths["diag_et"]),
        _marker_write(setup_success_token, evidence_paths["setup_success"]),
    ]
    setup_program = " ⋄ ".join(setup_parts)
    programs = chunk_programs + [setup_program]
    if any(len(program) >= 65000 for program in programs):
        raise ValueError("OWNERSHIP_LINE39_PROGRAM_TOO_LONG")

    setup_capture_program = "QAS01OwnershipSetupEC←⎕EC ⎕UCS " + _codes(setup_program)
    receipt_programs = [
        _write_expr("⊃QAS01OwnershipSetupEC[1]", evidence_paths["setup_ec"]),
        _write_expr("⊃QAS01OwnershipSetupEC[2]", evidence_paths["setup_et"]),
        _write_expr("QAS01OwnershipSetupEC", evidence_paths["setup_ec_full"]),
        _marker_write(
            f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_DIAGNOSTIC_DONE|SOURCE={SOURCE_COMMIT}",
            evidence_paths["done"],
        ),
    ]
    outer_programs = (
        ["⎕EC ⎕UCS " + _codes(program) for program in chunk_programs]
        + ["⎕EC ⎕UCS " + _codes(setup_capture_program)]
        + ["⎕EC ⎕UCS " + _codes(program) for program in receipt_programs]
    )
    outer = " ⋄ ".join(outer_programs)
    serialized = outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    if serialized.replace("{diamond}", "⋄").replace("{quad}", "⎕") != outer:
        raise ValueError("OWNERSHIP_LINE39_LX_ESCAPE_NOT_REVERSIBLE")
    if not serialized.isascii() or "'" in serialized or '"' in serialized:
        raise ValueError("OWNERSHIP_LINE39_LX_NOT_ASCII_QUOTE_FREE")

    gid = base_meta["lx_new_global"]
    prefix = f":{gid}=V C "
    lines = base.decode("cp1252").splitlines(keepends=True)
    hits = 0
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
            lines[index] = f":{gid}=V C {len(outer)} 1 {len(outer)} '{serialized}'" + ending
            hits += 1
    if hits != 1:
        raise ValueError("OWNERSHIP_LINE39_LX_GLOBAL_NOT_UNIQUE")
    candidate = "".join(lines).encode("cp1252")
    done_token = f"APL_GERMAN_STAGE01_OWNERSHIP_LINE39_DIAGNOSTIC_DONE|SOURCE={SOURCE_COMMIT}"
    receipt = {
        "schema": "APL_GERMAN_STAGE01_OWNERSHIP_LINE39_CANDIDATE_V1",
        "status": "GENERATED_NOT_NATIVE_VALIDATED",
        "native_executed": False,
        "stage01": "NOT_ACCEPTED",
        "source_commit": SOURCE_COMMIT,
        "qa_commit": qa_commit,
        "source_file_count": 5,
        "source_manifest_sha256": manifest["manifest_sha256"],
        "function_count": EXPECTED_TOTAL_FUNCTIONS,
        "unique_function_count": len(set(names)),
        "function_names": names,
        "chunk_count": len(chunk_programs),
        "chunk_boundaries": list(EXPECTED_CHUNK_BOUNDARIES),
        "chunk_inner_sha256": [hashlib.sha256(program.encode("utf-8")).hexdigest() for program in chunk_programs],
        "runtime_import_mode": "CLEAN_WORKSPACE_RUNTIME_PREREQUISITE_ONLY",
        "prior_95_fx_load_receipt_run": 47507877278,
        "per_chunk_checkpoint_receipts_generated": 0,
        "original_suite_invoked": False,
        "a_b_probes_reexecuted": False,
        "helper_diagnostics_reexecuted": False,
        "final_113_byte_marker_generated": False,
        "invoked_entrypoints": [
            "SourceLanguageCatalogInit", "MonsterBootstrapInit", "OracleInit",
            "Stage01FixturesInit", "QAS01TracePV", "QAS01OwnershipTraceMain",
        ],
        "ownership_trace_alias": "QAS01OwnershipTraceMain",
        "ownership_trace_header": alias_meta["ownership_line39_alias_header"],
        "ownership_trace_tokens": ownership_tokens,
        "ownership_trace_definition_lines": len(ownership_traced),
        "ownership_trace_definition_sha256": hashlib.sha256(
            "\n".join(ownership_traced).encode("utf-8")
        ).hexdigest(),
        "ownership_trace_statement_count": len(ownership_source_map),
        "ownership_trace_source_map": ownership_source_map,
        "ownership_trace_assembly_part_size": part_size,
        "ownership_trace_part_sizes": [len(part) for part in ownership_parts],
        "ownership_trace_diagnostic_only": True,
        "ownership_trace_source_unchanged": True,
        **alias_meta,
        **line59_meta,
        "evidence_paths": evidence_paths,
        "load_gate_token": load_gate_token,
        "trace_header_token": trace_header_token,
        "trace_values_header_token": trace_values_header_token,
        "setup_success_token": setup_success_token,
        "done_token": done_token,
        "candidate_sha256": hashlib.sha256(candidate).hexdigest(),
        "workspace_source_sha256": base_meta["input_sha256"],
        "outer_lx_chars": len(outer),
        "outer_lx_sha256": hashlib.sha256(outer.encode("utf-8")).hexdigest(),
        "max_chunk_inner_chars": max(len(program) for program in programs),
        "setup_program_sha256": hashlib.sha256(setup_program.encode("utf-8")).hexdigest(),
    }
    return candidate, receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=pathlib.Path, required=True)
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--candidate", type=pathlib.Path, required=True)
    parser.add_argument("--receipt", type=pathlib.Path, required=True)
    parser.add_argument("--marker", required=True)
    parser.add_argument("--ownership-line39-diagnostic", action="store_true")
    parser.add_argument("--qa-commit", default="LOCAL")
    args = parser.parse_args()
    try:
        if args.ownership_line39_diagnostic:
            candidate, receipt = build_stage01_ownership_line39_candidate(
                args.source.read_bytes(), args.repo_root.resolve(), args.marker, args.qa_commit
            )
        else:
            candidate, receipt = build_stage01_chunked(
                args.source.read_bytes(), args.repo_root.resolve(), args.marker
            )
        args.candidate.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.candidate.write_bytes(candidate)
        args.receipt.write_bytes((json.dumps(receipt, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        print(
            "OWNERSHIP_LINE39_DIAGNOSTIC_CANDIDATE_ONLY" if args.ownership_line39_diagnostic
            else "STAGE01_CHUNKED_CANDIDATE_ONLY",
            receipt["candidate_sha256"],
        )
        return 0
    except Exception as exc:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        failure = {
            "schema": (
                "APL_GERMAN_STAGE01_OWNERSHIP_LINE39_CANDIDATE_V1"
                if args.ownership_line39_diagnostic
                else "APL_GERMAN_STAGE01_CHUNKED_CANDIDATE_V1"
            ),
            "status": "GENERATION_FAILED",
            "native_executed": False,
            "stage01": "NOT_ACCEPTED",
            "error": f"{type(exc).__name__}:{exc}",
        }
        args.receipt.write_bytes((json.dumps(failure, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        print(failure["error"], file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
