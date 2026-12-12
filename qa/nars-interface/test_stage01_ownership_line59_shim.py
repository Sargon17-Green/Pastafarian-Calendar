#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import pathlib
import re
import unittest

from stage01_authorized_source import fx_definition_lines, load_locked_sources
from stage01_ownership_line59_shim import (
    DIAGNOSTIC_INSERTION_ANCHOR,
    SHIM_INSERTION_ANCHOR,
    PENDING_SHIM_LINES,
    ROLLBACK_SHIM_LINES,
    _codes,
    _decode_codes,
    decode_transport_text,
    patch_workspace_candidate,
    scalar_shim_header,
    _ravel_trace_definition_metadata,
)
import stage01_authorized_import as base


def synthetic_candidate(trace_anchor: str = DIAGNOSTIC_INSERTION_ANCHOR,
                        ende: str = "O065E", anzahl: int = 1) -> tuple[bytes, dict]:
    setup_token = "OLD_SETUP_TOKEN|SOURCE=b93ba0b9e4e15ba8fa7903b8bff827763b39507c|"
    done_token = "OLD_DONE_TOKEN|SOURCE=b93ba0b9e4e15ba8fa7903b8bff827763b39507c|"
    probe_line = "  QAS01TracePV 'A3_PENDING_EMPTY=' , ⍕MonsterBasePendingIsEmpty a3"
    zeile = f"  QAS01T 'O065S' ⋄ ⎕←'BESITZTESTS PASS' ⋄ QAS01T '{ende}'"
    teil = "QAS01OwnershipTracePart08←((⎕UCS " + _codes(zeile) + ")) ⋄ "
    kette = "QAS01OwnershipTraceDef←" + ",".join(f"QAS01OwnershipTracePart{i:02d}" for i in range(9))
    setup_program = (
        "QAS01TracePV ⎕UCS " + _codes(setup_token) + " ⋄ "
        + "QAS01ProbeDef←⎕UCS " + _codes(probe_line) + " ⋄ "
        + teil * anzahl + kette + " ⋄ "
        + SHIM_INSERTION_ANCHOR + " ⋄ "
        + trace_anchor
    )
    setup_capture = "QAS01OwnershipSetupEC←⎕EC ⎕UCS " + _codes(setup_program)
    setup_part = "⎕EC ⎕UCS " + _codes(setup_capture)
    done_program = "QAS01Done←(⎕UCS " + _codes(done_token) + ")"
    done_part = "⎕EC ⎕UCS " + _codes(done_program)
    outer = setup_part + " ⋄ " + done_part + " ⋄ " + ("X" * 510000)
    serialized = outer.replace("⎕", "{quad}").replace("⋄", "{diamond}")
    line = f":433=V C {len(outer)} 1 {len(outer)} '{serialized}'\r\n"
    candidate = ("HEADER\r\n" + line + "TRAILER\r\n").encode("cp1252")
    receipt = {
        "setup_success_token": setup_token,
        "done_token": done_token,
        "ownership_line59_probe_lines": [probe_line],
        "evidence_paths": {"diag_ec": r"D:\Test\diag_ec.txt"},
    }
    return candidate, receipt

def extract_outer_and_setup(candidate: bytes) -> tuple[str, str]:
    text = candidate.decode("cp1252")
    lines = text.splitlines()
    found = []
    for line in lines:
        match = re.fullmatch(r":\d+=V C \d+ 1 \d+ '(.*)'", line)
        if match and len(match.group(1)) > 500000:
            found.append(match.group(1))
    if len(found) != 1:
        raise AssertionError("synthetic candidate global not unique")
    outer = found[0].replace("{quad}", "⎕").replace("{diamond}", "⋄")
    for part in outer.split(" ⋄ "):
        if part.startswith("⎕EC ⎕UCS "):
            decoded = _decode_codes(part[len("⎕EC ⎕UCS "):])
            if decoded.startswith("QAS01OwnershipSetupEC←⎕EC ⎕UCS "):
                setup_prefix = "QAS01OwnershipSetupEC←⎕EC ⎕UCS "
                return outer, _decode_codes(decoded[len(setup_prefix):])
    raise AssertionError("setup expression not found")


class OwnershipLine59ScalarShimTests(unittest.TestCase):
    def test_shim_definitions_only_unbox_the_existing_singleton_boolean(self):
        for lines, name, target in (
            (PENDING_SHIM_LINES, "QAS01PendingScalarIsEmpty", "MonsterBasePendingIsEmpty"),
            (ROLLBACK_SHIM_LINES, "QAS01RollbackScalarIsEmpty", "MonsterBaseRollbackIsEmpty"),
        ):
            self.assertEqual(lines[0], f"z←{name} ctx;raw")
            self.assertEqual(lines.count(f"  raw←{target} ctx"), 1)
            for guard in ("1≠≢⍴raw", "~(,1)≡⍴raw", "110≠⎕DR raw", "~∧/raw∊0 1"):
                self.assertTrue(any(guard in line for line in lines[:lines.index("  z←↑raw")]))
            self.assertEqual(lines.count("  z←↑raw"), 1)
            self.assertIn("  :If ~(,z)≡raw", lines)
            self.assertNotIn(f"z←⊃{target} ctx", lines)

    def test_locked_source_expressions_are_exact_and_unchanged(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        locked = load_locked_sources(root)
        expected = {
            "MonsterBasePendingIsEmpty": "z←0=⍴⊃ctx[CTX_PENDING]",
            "MonsterBaseRollbackIsEmpty": "z←0=⍴⊃ctx[CTX_ROLLBACK]",
        }
        for name, expression in expected.items():
            blocks = [block for block in locked["blocks"] if block["name"] == name]
            self.assertEqual(len(blocks), 1)
            self.assertIn(expression, [line.strip() for line in fx_definition_lines(blocks[0])])

    def test_workspace_patch_is_unique_reversible_and_diagnostic_only(self):
        candidate, receipt = synthetic_candidate()
        original = bytes(candidate)
        patched, meta = patch_workspace_candidate(candidate, receipt, "qa-test")
        self.assertEqual(candidate, original)
        self.assertNotEqual(patched, original)
        self.assertTrue(meta["scalar_shim_reverse_diff_exact"])
        self.assertTrue(meta["scalar_shim_source_unchanged"])
        self.assertEqual(meta["scalar_shim_scope"], "DIAGNOSTIC_ONLY")
        self.assertEqual(meta["scalar_shim_insertion_count"], 1)
        self.assertEqual(
            meta["scalar_shim_functions"],
            ["QAS01PendingScalarIsEmpty", "QAS01RollbackScalarIsEmpty"],
        )
        self.assertEqual(
            meta["scalar_shim_targets"],
            ["MonsterBasePendingIsEmpty", "MonsterBaseRollbackIsEmpty"],
        )
        outer, setup = extract_outer_and_setup(patched)
        self.assertIn("QAS01PendingShimDef←", setup)
        self.assertIn("QAS01PendingShimFXEC←⎕EC", setup)
        self.assertIn("PENDING_SHIM_FX_RESULT=", setup)
        self.assertIn("PENDING_SHIM_NC=", setup)
        self.assertIn("PENDING_TARGET_NC=", setup)
        self.assertIn("QAS01RollbackShimDef←", setup)
        self.assertIn("QAS01RollbackShimFXEC←⎕EC", setup)
        self.assertIn(_codes(scalar_shim_header("qa-test")), setup)
        self.assertLess(setup.index("QAS01PendingShimFXEC←⎕EC"), setup.index(SHIM_INSERTION_ANCHOR))
        self.assertLess(setup.index(SHIM_INSERTION_ANCHOR), setup.index(DIAGNOSTIC_INSERTION_ANCHOR))
        self.assertEqual(setup.count(SHIM_INSERTION_ANCHOR), 1)
        self.assertEqual(setup.count(DIAGNOSTIC_INSERTION_ANCHOR), 1)
        self.assertTrue(meta["scalar_shim_applied_before_trace_compile"])
        self.assertIn(_codes("  QAS01TracePV 'A3_PENDING_EMPTY=' , ,⍕MonsterBasePendingIsEmpty a3"), setup)
        self.assertEqual(meta["scalar_shim_trace_probe_ravel_count"], 1)
        self.assertTrue(meta["scalar_shim_trace_probe_ravel_exact"])
        self.assertEqual(meta["scalar_shim_trace_rewrite_count"], 1)
        self.assertTrue(meta["scalar_shim_trace_reverse_diff_exact"])
        self.assertEqual(meta["ownership_line59_probe_lines"][0], "  QAS01TracePV 'A3_PENDING_EMPTY=' , ,⍕MonsterBasePendingIsEmpty a3")
        self.assertIn(_codes(meta["scalar_shim_setup_success_token"]), setup)
        self.assertEqual(meta["setup_success_token"], meta["scalar_shim_setup_success_token"])
        self.assertEqual(meta["done_token"], meta["scalar_shim_done_token"])
        decoded_outer_parts = [
            _decode_codes(part[len("⎕EC ⎕UCS "):])
            for part in outer.split(" ⋄ ")
            if part.startswith("⎕EC ⎕UCS ")
        ]
        self.assertTrue(any(_codes(meta["scalar_shim_done_token"]) in part for part in decoded_outer_parts))
        self.assertEqual(meta["candidate_sha256"], hashlib.sha256(patched).hexdigest())

    def test_trace_overlay_routes_only_the_two_assertions_and_ravels_probe_text(self):
        root = pathlib.Path(__file__).resolve().parents[2]
        locked = load_locked_sources(root)
        block = next(item for item in locked["blocks"] if item["name"] == "RunStage01OwnershipTests")
        traced, tokens, source_map = base.build_ownership_trace_definition(block)
        traced, _ = base.build_ownership_line39_alias_definition(traced, source_map, "qa-test")
        traced, line59_meta = base.build_ownership_line59_probe_definition(traced, source_map, "qa-test")
        receipt = {
            "ownership_line59_probe_lines": line59_meta["ownership_line59_probe_lines"],
            "ownership_trace_definition_lines": len(traced),
            "ownership_trace_tokens": tokens,
            "ownership_trace_source_map": source_map,
            "ownership_trace_assembly_part_size": 12,
        }
        meta = _ravel_trace_definition_metadata(root, "qa-test", receipt)
        rewrites = meta["scalar_shim_trace_rewrites"]
        self.assertEqual(meta["scalar_shim_trace_assertion_rewrite_count"], 6)
        self.assertTrue(meta["scalar_shim_trace_assertion_rewrite_exact"])
        self.assertEqual(meta["scalar_shim_trace_probe_ravel_count"], 19)
        self.assertTrue(meta["scalar_shim_trace_probe_ravel_exact"])
        self.assertEqual(meta["scalar_shim_trace_rewrite_count"], 25)
        self.assertEqual(meta["ownership_trace_part_sizes"], [12]*8+[3])
        self.assertEqual(meta["ownership_trace_definition_lines"], 99)
        self.assertEqual(meta["ownership_trace_tokens"], [f"O{i:03d}{j}" for i in range(1,66) for j in "SE"])
        self.assertTrue(any("AssertTrue QAS01D59Args" in new for _, new in rewrites))
        self.assertTrue(any("AssertTrue QAS01D60Args" in new for _, new in rewrites))
        steps = meta["direct_args_capture_steps"]
        self.assertEqual(len(steps), 24)
        self.assertTrue(meta["direct_args_capture_before_assertion"])
        self.assertTrue(meta["direct_args_pass_same_value"])
        for n, variable, wrapper, target in (
            (59, "QAS01D59", "QAS01PendingScalarIsEmpty", "MonsterBasePendingIsEmpty"),
            (60, "QAS01D60", "QAS01RollbackScalarIsEmpty", "MonsterBaseRollbackIsEmpty"),
        ):
            self.assertEqual(steps.count(f"{variable}Value←{wrapper} a3"), 1)
            original = next(x["statement"] for x in source_map if x["source_line"] == n)
            m = re.fullmatch(r"AssertTrue \(⊂" + re.escape(target + " a3") + r"\) \(⊂('(?:[^']|'')*')\)", original)
            self.assertIsNotNone(m)
            self.assertIn(f"{variable}Args←(,⊂{variable}Value),(,⊂{m.group(1)})", steps)
            for suffix in ("VALUE", "SHAPE", "RANK", "DR", "ARGS_SHAPE", "ARGS_RANK",
                           "CONDITION_VALUE", "CONDITION_SHAPE", "CONDITION_RANK", "LABEL_UCS"):
                if suffix == "LABEL_UCS":
                    self.assertEqual(steps.count(f"'DIRECT_L{n}' QAS01LabelIsolation QAS01D{n}Args"), 1)
                else:
                    self.assertEqual(sum(f"DIRECT_L{n}_{suffix}=" in step for step in steps), 1)
            self.assertEqual(len(meta["label_isolation_locked_codepoints"][str(n)]), {59:70,60:74}[n])
            self.assertTrue(any(f"DIRECT_L{n}_ASSERT_ABOUT_TO_INVOKE" in new and f"AssertTrue QAS01D{n}Args" in new and f"DIRECT_L{n}_ASSERT_RETURNED" in new for _,new in rewrites))
        helper="\n".join(meta["label_isolation_helper_lines"])
        for operation in ("CONDITION_EXTRACT","CONDITION_DEPTH","CONDITION_DR","LABEL_EXTRACT","LABEL_DEPTH","LABEL_DR","LABEL_RANK","LABEL_SHAPE","LABEL_CONVERT","LABEL_FORMAT","LABEL_APPEND"):
            self.assertIn(f"_{operation}_BEGIN",helper)
            self.assertIn(f"_{operation}') QAS01GuardReceipt ec",helper)
        self.assertIn("_CAPTURE_COMPLETE",helper)
        self.assertLess(helper.index("_SIMPLE_ARGS_VERIFIED"), helper.index("_CAPTURE_COMPLETE"))
        self.assertIn("110≠⎕DR cond", helper)
        self.assertIn("1611≠⎕DR label", helper)
        self.assertIn("~ucs≡⎕UCS label", helper)
        # Each measurement must be encoded in the candidate's rewritten trace
        # before the first captured-argument assertion, in exact order.
        combined = "\\n".join(new for _, new in rewrites)
        cursor = -1
        for step in steps:
            position = combined.index(step, cursor + 1)
            self.assertGreater(position, cursor)
            cursor = position
        self.assertGreater(combined.index("AssertTrue QAS01D59Args"), cursor)
        self.assertEqual(len(meta["label_isolation_locked_codepoints"]["73"]), 76)
        steps73=meta["line73_capture_steps"]
        self.assertEqual(len(steps73),15)
        self.assertEqual(steps73[0],"QAS01D73Raw←MonsterBasePendingIsEmpty r2")
        self.assertEqual(steps73[-2],"AssertTrue QAS01D73Args")
        matching=[new for _,new in rewrites if "AssertTrue QAS01D73Args" in new]
        self.assertEqual(len(matching),1)
        self.assertIn(" ⋄ ".join(steps73),matching[0])
        self.assertLess(matching[0].index("O046S"),matching[0].index(steps73[0]))
        self.assertLess(matching[0].index(steps73[-1]),matching[0].index("O046E"))
        self.assertEqual(len(meta["label_isolation_locked_codepoints"]["74"]), 80)
        steps74=meta["line74_capture_steps"]
        self.assertEqual(len(steps74),15)
        self.assertEqual(steps74[0],"QAS01D74Raw←MonsterBaseRollbackIsEmpty r2")
        self.assertEqual(steps74[-2],"AssertTrue QAS01D74Args")
        matching74=[new for _,new in rewrites if "AssertTrue QAS01D74Args" in new]
        self.assertEqual(len(matching74),1)
        self.assertIn(" ⋄ ".join(steps74),matching74[0])
        self.assertLess(matching74[0].index("O047S"),matching74[0].index(steps74[0]))
        self.assertLess(matching74[0].index(steps74[-1]),matching74[0].index("O047E"))
        self.assertEqual(meta["label_isolation_locked_codepoints"]["79"], [ord(ch) for ch in next(x["statement"] for x in source_map if x["source_line"] == 79).rsplit("'", 2)[1]])
        self.assertEqual(len(meta["label_isolation_locked_codepoints"]["79"]), 97)
        steps79=meta["line79_capture_steps"]
        self.assertEqual(len(steps79),15)
        self.assertEqual(steps79[0],"QAS01D79Raw←MonsterBasePendingIsEmpty retryBase")
        self.assertEqual(steps79[6],"QAS01D79Value←QAS01PendingScalarIsEmpty retryBase")
        self.assertEqual(steps79[-2],"AssertTrue QAS01D79Args")
        matching79=[new for _,new in rewrites if "AssertTrue QAS01D79Args" in new]
        self.assertEqual(len(matching79),1)
        self.assertIn(" ⋄ ".join(steps79),matching79[0])
        self.assertLess(matching79[0].index("O051S"),matching79[0].index(steps79[0]))
        self.assertLess(matching79[0].index(steps79[-1]),matching79[0].index("O051E"))
        self.assertEqual(meta["label_isolation_locked_codepoints"]["80"], [ord(ch) for ch in next(x["statement"] for x in source_map if x["source_line"] == 80).rsplit("'", 2)[1]])
        self.assertEqual(len(meta["label_isolation_locked_codepoints"]["80"]), 99)
        steps80=meta["line80_capture_steps"]
        self.assertEqual(len(steps80),15)
        self.assertEqual(steps80[0],"QAS01D80Raw←MonsterBaseRollbackIsEmpty retryBase")
        self.assertEqual(steps80[6],"QAS01D80Value←QAS01RollbackScalarIsEmpty retryBase")
        self.assertEqual(steps80[-2],"AssertTrue QAS01D80Args")
        matching80=[new for _,new in rewrites if "AssertTrue QAS01D80Args" in new]
        self.assertEqual(len(matching80),1)
        self.assertIn(" ⋄ ".join(steps80),matching80[0])
        self.assertLess(matching80[0].index("O052S"),matching80[0].index(steps80[0]))
        self.assertLess(matching80[0].index(steps80[-1]),matching80[0].index("O052E"))
        self.assertEqual([x["source_line"] for x in source_map if re.search(r"AssertTrue \(⊂MonsterBase(?:Pending|Rollback)IsEmpty ", x["statement"])], [59,60,73,74,79,80])
        self.assertFalse(any("AssertTrue (⊂MonsterBasePendingIsEmpty" in new for _, new in rewrites))
        self.assertFalse(any("AssertTrue (⊂MonsterBaseRollbackIsEmpty" in new for _, new in rewrites))

    def test_schlusszeilen_und_rueckgabe(self):
        roh, beleg = synthetic_candidate()
        neu, meta = patch_workspace_candidate(roh, beleg, "qa-test")
        _, setup = extract_outer_and_setup(neu)
        teil = setup.split("QAS01OwnershipTracePart08←")[1].split(" ⋄ ")[0]
        zeilen = ["".join(map(chr, map(int, x.split()))) for x in re.findall(r"\(⎕UCS ([0-9 ]+)\)", teil)]
        self.assertEqual(zeilen, ["  QAS01T 'O065S'", "  ⎕←'BESITZTESTS PASS'", "  QAS01T 'O065E'"])
        self.assertEqual(teil, "("+" ".join("(⎕UCS "+_codes(z)+")" for z in zeilen)+")")
        self.assertTrue(meta["terminal_reverse_diff_exact"])
        self.assertEqual(set(meta["evidence_paths"])-set(beleg["evidence_paths"]),
                         {"trace_tail_97", "trace_tail_98", "trace_tail_99", "diag_structure",
                          "diag_full", "diag_full_ucs", "diag_payload", "diag_payload_ucs"})
        for i in (96,97,98):
            self.assertLess(setup.index(f"⊃QAS01OwnershipTraceDef[⎕IO+{i}]"),setup.index(SHIM_INSERTION_ANCHOR))
        self.assertEqual(setup.count(DIAGNOSTIC_INSERTION_ANCHOR), 1)
        for name in ("diag_structure", "diag_full", "diag_payload", "diag_full_ucs", "diag_payload_ucs"):
            self.assertIn(_codes(meta["evidence_paths"][name]), setup.split(DIAGNOSTIC_INSERTION_ANCHOR)[1])

    def test_schlussanker_und_pfadfehler(self):
        for fall in ({"ende":"O064E"}, {"anzahl":0}, {"anzahl":2}):
            with self.subTest(fall=fall), self.assertRaisesRegex(ValueError, "SCHLUSSANKER"):
                patch_workspace_candidate(*synthetic_candidate(**fall), "qa-test")
        roh, beleg = synthetic_candidate()
        beleg["evidence_paths"]["anderer"] = r"d:\test\DIAG_EC_TRACE_TAIL_98.txt"
        with self.assertRaisesRegex(ValueError, "SCHLUSS_PFADKOLLISION"):
            patch_workspace_candidate(roh, beleg, "qa-test")

    def test_missing_trace_anchor_fails_closed(self):
        candidate, receipt = synthetic_candidate("WRONG_ANCHOR")
        with self.assertRaises(ValueError):
            patch_workspace_candidate(candidate, receipt, "qa-test")

    def test_ambiguous_workspace_global_fails_closed(self):
        candidate, receipt = synthetic_candidate()
        line = next(line for line in candidate.decode("cp1252").splitlines(keepends=True)
                    if line.startswith(":433=V C "))
        duplicated = (candidate.decode("cp1252") + line).encode("cp1252")
        with self.assertRaises(ValueError):
            patch_workspace_candidate(duplicated, receipt, "qa-test")



class SetupTransportTests(unittest.TestCase):
    def test_statement_partition(self):
        from stage01_ownership_line59_shim import _setup_transport_parts
        p = "A←1 ⋄ B←'x ⋄ y' ⋄ C←'a''b' ⋄ D←''"
        self.assertEqual(_setup_transport_parts(p), ["A←1", "B←'x ⋄ y'", "C←'a''b'", "D←''"])
        with self.assertRaises(ValueError):
            _setup_transport_parts("A←'unclosed")

    def test_transport_reconstruction(self):
        from stage01_ownership_line59_shim import split_setup_transport, _codes, _decode_codes
        import stage01_authorized_import as base
        paths = {"load_count": r"C:\qa\count.txt", "load_gate": r"C:\qa\gate.txt",
                 "setup_ec": r"C:\qa\setup_ec.txt"}
        token = "LOAD95"
        stmts = ["95 Stage01ChunkAssert 0", base._write_expr("Stage01PrefixCount", paths["load_count"]),
                 base._marker_write(token, paths["load_gate"]), "A←1", "B←2"]
        setup = " ⋄ ".join(stmts)
        parts = ["⎕EC ⎕UCS "+_codes("A←1")]*23
        parts += ["⎕EC ⎕UCS "+_codes("QAS01OwnershipSetupEC←⎕EC ⎕UCS "+_codes(setup))]
        parts += ["X"*510000]
        outer = " ⋄ ".join(parts)
        ser = outer.replace("⎕","{quad}").replace("⋄","{diamond}")
        candidate = f":123=V C {len(outer)} 1 {len(outer)} '{ser}'\r\n".encode("cp1252")
        receipt = {"evidence_paths":paths,"load_gate_token":token,
                   "setup_program_sha256":hashlib.sha256(setup.encode()).hexdigest()}
        new, meta = split_setup_transport(candidate, receipt)
        self.assertEqual(" ⋄ ".join(x["expression"] for x in meta["setup_transport_phases"]), setup)
        self.assertEqual(len(meta["setup_transport_phases"]),4)
        # Unabhängiger Pfadvertrag: drei Grundpfade und neun Belege je Phase.
        # Keine Ableitung aus dem Generator, den Phasenmetadaten oder der Istmenge.
        erwartet = {
            "load_count": r"C:\qa\count.txt",
            "load_gate": r"C:\qa\gate.txt",
            "setup_ec": r"C:\qa\setup_ec.txt",
        }
        for phase in (1, 2, 3, 4):
            for suffix in ("pre", "ec", "et", "payload", "full", "post",
                           "structure", "format_ucs", "full_format_ucs"):
                key = f"setup_phase_{phase:02d}_{suffix}"
                erwartet[key] = r"C:\qa\setup_ec_" + key + ".txt"
        pfade = meta["evidence_paths"]
        self.assertEqual(len(erwartet), 39)
        self.assertEqual(len(pfade), 39)
        self.assertEqual(set(pfade), set(erwartet))
        self.assertEqual(pfade, erwartet)
        # Windows-Pfade auch ohne Beachtung der Groß-/Kleinschreibung eindeutig.
        self.assertEqual(len({pathlib.PureWindowsPath(p) for p in pfade.values()}), 39)
        self.assertEqual(receipt["evidence_paths"], {
            "load_count": r"C:\qa\count.txt",
            "load_gate": r"C:\qa\gate.txt",
            "setup_ec": r"C:\qa\setup_ec.txt",
        })
        self.assertTrue(meta["setup_transport_reverse_diff_exact"])
        self.assertNotEqual(candidate,new)
        self.assertEqual(meta["candidate_sha256"],hashlib.sha256(new).hexdigest())
        line = new.decode("cp1252").splitlines()[0]
        emitted_outer = line.split("'", 1)[1].rsplit("'", 1)[0].replace("{quad}","⎕").replace("{diamond}","⋄")
        programs = [_decode_codes(x[len("⎕EC ⎕UCS "):]) for x in emitted_outer.split(" ⋄ ") if x.startswith("⎕EC ⎕UCS ")]
        for i in range(1,5):
            ec = f"QAS01SetupPhaseEC{i:02d}"
            invocation = next(j for j,x in enumerate(programs) if x.startswith(ec+"←⎕EC "))
            self.assertEqual(programs[invocation-1], "QAS01SetupPhaseWasOK←QAS01SetupPhaseOK ⋄ QAS01SetupPhaseOK←0")
            self.assertIn("(QAS01SetupPhaseWasOK)/⎕UCS", programs[invocation])
            for offset, field in enumerate(("[⎕IO]","[⎕IO+1]","[⎕IO+2]"),1):
                self.assertIn("⊃"+ec+field, programs[invocation+offset])
            gate = programs[invocation+5]
            self.assertTrue(gate.startswith("QAS01SetupPhaseOK←(1≡QAS01SetupPhaseWasOK)"))
            self.assertIn("(0 0≡(⊃"+ec+"[⎕IO+1]))",gate)
            self.assertNotIn("0 1 2",gate)
            self.assertIn("(≢⍴(⊃"+ec+"[⎕IO+2]))",programs[invocation+7])
            self.assertIn("(⎕DR (⊃"+ec+"[⎕IO+2]))",programs[invocation+7])
            self.assertIn("(≢,(⊃"+ec+"[⎕IO+2]))",programs[invocation+7])
            self.assertIn("⎕UCS ,⍕(⊃"+ec+"[⎕IO+2])",programs[invocation+8])
            self.assertIn("8000001",programs[invocation+3])
            self.assertIn("8000002",programs[invocation+3])
            self.assertIn("8000001",programs[invocation+4])
            self.assertIn("8000002",programs[invocation+4])
            self.assertIn("⎕UCS ,⍕"+ec,programs[invocation+9])
            if i == 1:
                self.assertIn("(95≡(⊃"+ec+"[⎕IO+2]))",gate)
                self.assertNotIn("(3≡",gate)
            else:
                self.assertIn("(3≡",gate)
        # Unabhängiges Modell der ersten Phase, keine Behauptung über Native.
        for origin in (0,1):
            for previous, response, expected in (
                (1,[1,[0,0],95],True),(1,[2,[0,0],95],True),
                (1,[0,[0,0],95],False),(1,[3,[0,0],[]],False),
                (1,[],False),(1,[1,[0,0],96],False),
                (1,[[1],[0,0],95],False),(1,[1,[0,1],95],False),
                (1,[1,[0,0],[95]],False),(0,[1,[0,0],95],False)):
                got = False
                if len(response)==3:
                    indexed=dict(enumerate(response,origin))
                    code,event,payload=(indexed[origin+k] for k in range(3))
                    got=(previous==1 and type(code) is int and code in (1,2)
                         and event==[0,0] and type(payload) is int and payload==95)
                self.assertIs(got,expected)
        with self.assertRaises(ValueError):
            split_setup_transport(candidate,dict(receipt,load_gate_token="wrong"))

    def test_transport_envelope_and_independent_witness(self):
        self.assertEqual(decode_transport_text("8000001 2 2 8000002 65 32 66 32", "4 65 32 66 32"), ([2,2], [65,32,66,32]))
        self.assertEqual(decode_transport_text("8000001 0 0 8000002", "0"), ([0,0], []))
        for raw, witness in (
            ("", "0"),
            ("8000001 2 2 8000002 65", "1 65"),
            ("8000001 1 8000002 65", "1 66"),
            ("8000001 1 8000002 65", "2 65"),
            ("8000001 1 8000002 8000002", "1 8000002"),
            ("8000001 1 8000002 55296", "1 55296"),
            ("8000001 -1 8000002", "0"),
            ("8000001 1 8000002 1114112", "1 1114112"),
        ):
            with self.subTest(raw=raw, witness=witness):
                with self.assertRaises(ValueError):
                    decode_transport_text(raw, witness)


if __name__ == "__main__":
    unittest.main()
