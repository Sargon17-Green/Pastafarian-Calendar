import hashlib
import pathlib
import unittest

from stage01_authorized_import import (
    PATCH_LINE, PATCH_BEFORE, PATCH_AFTER, LINE237_ANCHOR, LINE237_AFTER, TRACE_PATCHES, LINE280_ANCHOR, LINE280_AFTER,
    CHUNK_SIZE, TAIL_START, TAIL_CHUNK_SIZE, EXPECTED_CHUNK_BOUNDARIES,
    STAGE01_MARKER, TRACE_HEADER, TRACE_GROUPS, OWNERSHIP_TRACE_HEADER, TRACE_LINE315_HEADER, TRACE_LINE315_ANCHOR,
    TRACE_LINE315_PROBES, TRACE_LINE315_ALIAS_PATCHED_LINE, TRACE_LINE316_HEADER,
    TRACE_LINE316_ANCHOR, TRACE_LINE316_ALIAS_PATCHED_LINE, TRACE_LINE316_PROBES, TRACE_VALUE_HELPER,
    OWNERSHIP_LINE39_ANCHOR, OWNERSHIP_LINE39_ALIAS_PATCHED_LINE,
    OWNERSHIP_LINE59_ANCHOR, OWNERSHIP_LINE59_PROBES, build_ownership_line59_probe_definition,
    SUBTEST_PROBES, SUBTEST_PROBE_HEADER, _default_trace_suite_paths, _subtest_probe_metadata, _subtest_probe_lines,
    build_stage01_chunked, build_trace_definition, build_ownership_trace_definition,
    build_ownership_line39_alias_definition, build_stage01_ownership_line39_candidate,
    SAUCE_TRACE_HEADER, SAUCE_TRACE_STEPS, SAUCE_TRACE_TOKENS, SAUCE_TRACE_SUBSTITUTION, build_sauce_trace_definition,
    POSTSTIR_TRACE_HEADER, POSTSTIR_TRACE_HELPER, POSTSTIR_TRACE_STEPS, POSTSTIR_TRACE_TOKENS, POSTSTIR_TRACE_SUBSTITUTION, build_poststir_trace_definition,
    PERMUTATION_TRACE_HEADER, PERMUTATION_TRACE_HELPER, PERMUTATION_VALUE_HELPER, PERMUTATION_TRACE_STEPS,
    PERMUTATION_TRACE_TOKENS, build_permutation_trace_definition,
)
from stage01_authorized_source import (
    EXPECTED_TOTAL_FUNCTIONS, SOURCE_COMMIT, load_locked_sources, fx_definition_lines, _codes,
)

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = """[General]
Version=1
[Globals]
:0=V C 0 1 0 ''
:3=V C 0 1 0 ''
[Vars.0]
5={quad}lx=:3
[Fcns.0]
0=foo=:3
""".encode("cp1252")
MARKER = r"D:\a\_temp\stage01_chunked_native.txt"


class Stage01ChunkedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locked = load_locked_sources(ROOT)

    @classmethod
    def decode(cls, candidate):
        line = next(s for s in candidate.decode("cp1252").splitlines() if s.startswith(":4=V C "))
        serialized = line.split("'", 2)[1]
        selfcheck = serialized.replace("{diamond}", "⋄").replace("{quad}", "⎕")
        fragments = selfcheck.split(" ⋄ ")
        result = []
        for fragment in fragments:
            if not fragment.startswith("⎕EC ⎕UCS "):
                raise AssertionError("OUTER_FRAGMENT_MISSING_EC")
            result.append("".join(chr(int(n)) for n in fragment[len("⎕EC ⎕UCS "):].split()))
        capture = result[23]
        prefix = "QAS01FinalEC←⎕EC ⎕UCS "
        if not capture.startswith(prefix):
            raise AssertionError("FINAL_CAPTURE_WRAPPER_MISSING")
        result[23] = "".join(chr(int(n)) for n in capture[len(prefix):].split())
        return serialized, selfcheck, result

    def test_five_files_and_all_95_unique_source_locked_functions(self):
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["source_commit"], SOURCE_COMMIT)
        self.assertEqual(receipt["source_file_count"], 5)
        self.assertEqual(receipt["source_manifest_sha256"], self.locked["manifest"]["manifest_sha256"])
        self.assertEqual(receipt["function_count"], EXPECTED_TOTAL_FUNCTIONS)
        self.assertEqual(receipt["unique_function_count"], EXPECTED_TOTAL_FUNCTIONS)
        self.assertEqual(receipt["function_names"], [b["name"] for b in self.locked["blocks"]])
        self.assertEqual(receipt["chunk_size"], CHUNK_SIZE)
        self.assertEqual(receipt["chunk_count"], 23)
        self.assertEqual(receipt["tail_start"], 90)
        self.assertEqual(receipt["tail_chunk_size"], 1)
        self.assertEqual(receipt["chunk_boundaries"], list(EXPECTED_CHUNK_BOUNDARIES))
        self.assertEqual([x["after"] for x in receipt["chunk_records"]], list(EXPECTED_CHUNK_BOUNDARIES))
        self.assertEqual([x["fx_in_chunk"] for x in receipt["chunk_records"]], [5] * 18 + [1] * 5)
        self.assertLess(receipt["max_chunk_inner_chars"], 65000)
        self.assertEqual(receipt["candidate_sha256"], hashlib.sha256(candidate).hexdigest())
        self.assertFalse(receipt["native_executed"])
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")
        self.assertEqual(receipt["status"], "GENERATED_NOT_NATIVE_VALIDATED")

    def test_runner_metadata_and_terminal_token_contract(self):
        _, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        runner = (ROOT / "qa/nars-interface/bounded_stage01_authorized.ps1").read_text(encoding="utf-8-sig")
        ownership_runner = (ROOT / "qa/nars-interface/bounded_stage01_ownership_line39.ps1").read_text(encoding="utf-8-sig")
        workflow = (ROOT / ".github/workflows/apl-german-stage01-chunked-native.yml").read_text(encoding="utf-8")
        expected_header = receipt["saved_sum_ab_header"]
        self.assertEqual(expected_header, "APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE=" + SOURCE_COMMIT
                         + "|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|")
        self.assertIn("$savedSumABHeader=('APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V2|SOURCE='+$source+'|PATCH=DIAGNOSTIC_ONLY|A=ONE_DISCLOSE|B=TWO_DISCLOSE|STIR=1|')", runner)
        self.assertNotIn("APL_GERMAN_POSTSTIR_SAVED_SUM_AB_V1|SOURCE=", runner)
        self.assertIn("$meta.saved_sum_ab_header -cne $savedSumABHeader", runner)
        self.assertIn("$acceptToken='" + STAGE01_MARKER + "'", runner)
        self.assertIn("$want=[Text.Encoding]::ASCII.GetBytes($acceptToken)", runner)
        self.assertIn("if($want.Length -ne 113)", runner)
        self.assertEqual(len(STAGE01_MARKER.encode("ascii")), 113)
        self.assertIn("$actualFinal.Length -eq $want.Length", runner)
        self.assertIn("$want.Length -ne 113", runner)
        self.assertIn("DIAGNOSTIC_WORKFLOW_MUST_NOT_CLAIM_STAGE01_ACCEPTANCE", workflow)
        self.assertIn("NATIVE_DIAGNOSTIC_COMPLETE_NOT_ACCEPTED", workflow)
        self.assertIn("trace_values_header_exact", ownership_runner)
        self.assertIn("ownership_line59_probe_values_captured", ownership_runner)
        self.assertIn("ownership_line59_probe_values_captured", workflow)
        self.assertNotIn("$token='" + STAGE01_MARKER + "'", workflow)
        self.assertNotEqual(receipt["stage01"], "ACCEPTED")

    def test_exact_native_marker_after_original_stage01_test_in_same_ec(self):
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["marker_token"], "APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE="
                         + SOURCE_COMMIT + "|FILES=5|FX=95|TEST=STAGE01_PASS")
        self.assertEqual(receipt["marker_token"], STAGE01_MARKER)
        self.assertEqual(receipt["test_entrypoint"], "RunStage01Tests")
        self.assertEqual(receipt["final_expression"], "SAME_EC_AFTER_TEST")
        _, outer, programs = self.decode(candidate)
        self.assertEqual(len(programs), 89 + receipt["trace_assembly_chunks"] + receipt["ownership_trace_assembly_chunks"])
        self.assertEqual(outer.count("⎕EC ⎕UCS "), len(programs))
        self.assertNotIn("←", outer)
        self.assertNotIn("QAS01FinalEC", outer)
        capture_fragment = outer.split(" ⋄ ")[23]
        capture = "".join(chr(int(n)) for n in capture_fragment[len("⎕EC ⎕UCS "):].split())
        self.assertTrue(capture.startswith("QAS01FinalEC←⎕EC ⎕UCS "))
        self.assertEqual(capture.count("QAS01FinalEC←"), 1)
        final = programs[23]
        self.assertEqual(final.count("RunStage01Tests"), 1)
        self.assertEqual(final.count("⎕NAPPEND"), 3)
        self.assertTrue(final.startswith("95 Stage01ChunkAssert 0 ⋄ "))
        self.assertLess(final.index("⎕NAPPEND"), final.index("RunStage01Tests"))
        self.assertLess(final.index("RunStage01Tests"), final.rindex("⎕NAPPEND"))
        for index, slot in enumerate((1, 2, 3), 24):
            self.assertIn(f"QAS01FinalEC[{slot}]", programs[index])
            self.assertEqual(programs[index].count("⎕NAPPEND"), 1)
            self.assertEqual(programs[index].count("QAS01FinalEC["), 1)
        self.assertNotIn("QAS01FinalEC", programs[-1])
        self.assertEqual(programs[-1].count("⎕NAPPEND"), 1)
        self.assertEqual(set(receipt["suite_paths"]), {"start", "return", "ec", "et", "payload", "done",
            "trace_helper_fx", "trace_main_fx", "trace_run_fx", "trace", "trace_shape_values",
            "trace_value_helper_fx", "trace_value_helper_compile_ec", "trace_value_helper_compile_et",
            "trace_value_helper_compile_payload", "trace_ec", "trace_et", "trace_payload",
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
            "saved_sum_ab_compile_payload", "saved_sum_ab_diag_ec", "saved_sum_ab_ec",
            "saved_sum_ab_et", "saved_sum_ab_payload",
            "subtest_probe_header",
            "subtest_ownership_start", "subtest_ownership_ec", "subtest_ownership_et", "subtest_ownership_payload",
            "ownership_trace", "ownership_trace_main_fx", "ownership_trace_def_count",
            "ownership_trace_compile_ec", "ownership_trace_compile_et", "diagnostic_setup_ownership"})
        self.assertEqual(len(STAGE01_MARKER.encode("ascii")), 113)
        self.assertEqual(receipt["final_inner_sha256"], hashlib.sha256(final.encode("utf-8")).hexdigest())
        self.assertEqual(sum(program.count(" Stage01PrefixFix ") for program in programs), 95)
        self.assertEqual(programs[-1].count(" Stage01PrefixFix "), 0)

    def test_trace_alias_preserves_all_locked_statements_and_subtests(self):
        from stage01_fx_prefix_probe import nested_fx_expression
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01Tests")
        source = fx_definition_lines(block)
        traced, tokens = build_trace_definition(block)
        self.assertEqual(traced[0], "QAS01TraceMain" + source[0][len("RunStage01Tests"):])
        for line, before, after in TRACE_PATCHES:
            self.assertEqual(source[line - 171], after)
        probe_records = _subtest_probe_metadata(_default_trace_suite_paths())
        probe_blocks = {p["line"]: _subtest_probe_lines(p) for p in probe_records}
        injected_lines = {line for lines in probe_blocks.values() for line in lines}
        injected_first = {lines[0]: source[line_no - 171] for line_no, lines in probe_blocks.items()}
        restored = []
        for line in traced[1:]:
            if line.startswith("  QAS01T '") or line in TRACE_LINE315_PROBES or line in TRACE_LINE316_PROBES:
                continue
            if line in injected_first:
                restored.append(injected_first[line])
                continue
            if line in injected_lines:
                continue
            if line == TRACE_LINE315_ALIAS_PATCHED_LINE:
                restored.append(TRACE_LINE315_ANCHOR)
            elif line == TRACE_LINE316_ALIAS_PATCHED_LINE:
                restored.append(TRACE_LINE316_ANCHOR)
            else:
                restored.append(line)
        self.assertEqual(restored, source[1:])
        self.assertEqual(tokens, [token for a,b in TRACE_GROUPS for token in (f"{a:04d}S", f"{b:04d}E")])
        self.assertEqual(len(tokens), 150)
        for n in (230, 231, *range(233, 245), *range(278, 289), *range(312, 317)):
            self.assertIn((n, n), TRACE_GROUPS)
            statement = (TRACE_LINE315_ALIAS_PATCHED_LINE if n == 315 else
                         TRACE_LINE316_ALIAS_PATCHED_LINE if n == 316 else source[n - 171])
            idx = traced.index(statement)
            self.assertEqual(traced[idx-1], f"  QAS01T '{n:04d}S'")
            if n == 315:
                self.assertFalse(any(probe_line in traced for probe_line in TRACE_LINE315_PROBES))
            elif n == 316:
                self.assertFalse(any(probe_line in traced for probe_line in TRACE_LINE316_PROBES))
            self.assertEqual(traced[idx+1], f"  QAS01T '{n:04d}E'")
        for probe in probe_records:
            block_lines = probe_blocks[probe["line"]]
            idx = traced.index(block_lines[0])
            self.assertEqual(traced[idx-1], f"  QAS01T '{probe['line']:04d}S'")
            self.assertEqual(traced[idx:idx+len(block_lines)], block_lines)
            self.assertEqual(traced[idx+len(block_lines)], f"  QAS01T '{probe['line']:04d}E'")
            variable = "QAS01Subtest" + "".join(part.title() for part in probe["slug"].split("_")) + "EC"
            self.assertIn("  QAS01MainTraceTie←QAS01TraceTie", block_lines)
            self.assertIn("  QAS01TraceTie←QAS01OwnershipTraceTie", block_lines)
            self.assertIn(f"  {variable}←⎕EC '{probe['execution_name']}'", block_lines)
            self.assertIn("  QAS01TraceTie←QAS01MainTraceTie", block_lines)
            self.assertTrue(any(_codes(probe["start_path"]) in line for line in block_lines))
            self.assertTrue(any(_codes(probe["ec_path"]) in line for line in block_lines))
            self.assertTrue(any(_codes(probe["et_path"]) in line for line in block_lines))
            self.assertTrue(any(_codes(probe["payload_path"]) in line for line in block_lines))
            self.assertTrue(any("8000001" in line and "8000002" in line and "⎕UCS" in line and "⍴(" in line and "⎕NAPPEND" in line for line in block_lines))
            self.assertFalse(any("'P:'" in line for line in block_lines))
            self.assertIn(f"  QAS01T '{probe['trace_end_token']}'", block_lines)
            self.assertIn("  ⎕ERROR 'QAS01_SUBTEST_CAPTURE_STOP'", block_lines)
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        traced, tokens = build_trace_definition(block, receipt["suite_paths"])
        _, _, programs = self.decode(candidate)
        self.assertTrue(receipt["trace_diagnostic_only"])
        self.assertEqual(receipt["trace_line315_probe_header"], TRACE_LINE315_HEADER)
        self.assertEqual(receipt["trace_line315_probe_source_line"], 315)
        self.assertEqual(receipt["trace_line315_probe_source_anchor"], TRACE_LINE315_ANCHOR)
        self.assertEqual(receipt["trace_line315_probe_lines"], list(TRACE_LINE315_PROBES))
        self.assertEqual(len(TRACE_LINE315_PROBES), 14)
        self.assertTrue(receipt["trace_line315_probe_diagnostic_only"])
        self.assertTrue(receipt["trace_line315_alias_patch_diagnostic_only"])
        self.assertTrue(receipt["trace_line315_alias_patch_source_unchanged"])
        self.assertEqual(receipt["trace_line315_alias_patch_source_anchor"], TRACE_LINE315_ANCHOR)
        self.assertEqual(receipt["trace_line315_alias_patch_line"], TRACE_LINE315_ALIAS_PATCHED_LINE)
        self.assertEqual(receipt["trace_value_helper_definition_lines"], len(TRACE_VALUE_HELPER))
        self.assertEqual(receipt["trace_monkey_patch"], {"patches": [
            {"line": 234, "before": PATCH_BEFORE, "after": PATCH_AFTER},
            {"line": 237, "before": LINE237_ANCHOR, "after": LINE237_AFTER},
            {"line": 280, "before": LINE280_ANCHOR, "after": LINE280_AFTER}],
            "scope": "OWNER_AUTHORIZED_LOCKED_SOURCE_ONLY", "original_acceptance_unchanged": True})
        import copy
        for line, before, after in TRACE_PATCHES:
            invalid = copy.deepcopy(block)
            invalid["lines"][line - 171] = before
            with self.assertRaisesRegex(ValueError, f"LINE{line}_LOCKED_ANCHOR_MISMATCH"):
                build_trace_definition(invalid)
        self.assertEqual(receipt["trace_tokens"], tokens)
        self.assertEqual(receipt["trace_header"], TRACE_HEADER)
        self.assertEqual(receipt["trace_definition_lines"], len(traced))
        self.assertEqual(receipt["trace_assembly_chunks"], (len(traced) + 15) // 16)
        self.assertEqual(programs[28], "QAS01TraceName←''")
        for k, i in enumerate(range(0, len(traced), 16)):
            lines = traced[i:i + 16]
            expr = nested_fx_expression(lines)
            if len(lines) == 1:
                expr = "(⊂" + expr + ")"
            self.assertEqual(programs[29 + k],
                ("QAS01TraceDef←" if i == 0 else "QAS01TraceDef←QAS01TraceDef,") + expr)
        end = 29 + receipt["trace_assembly_chunks"]
        self.assertIn("⍴QAS01TraceDef", programs[end])
        self.assertEqual(programs[end + 1], "QAS01TraceCompileEC←⎕EC 'QAS01TraceName←⎕FX QAS01TraceDef'")
        for index, slot in enumerate((1, 2, 3), end + 2):
            self.assertIn(f"QAS01TraceCompileEC[{slot}]", programs[index])
        self.assertIn("QAS01TraceName", programs[end + 5])
        run = programs.index("QAS01TraceRun")
        self.assertEqual(run, end + 13 + receipt["ownership_trace_assembly_chunks"])
        for index, slot in enumerate((1, 2, 3), run + 1):
            self.assertIn(f"QAS01DiagEC[{slot}]", programs[index])
        self.assertNotIn(STAGE01_MARKER, "".join(programs[27:]))
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")

    def test_line315_probe_is_source_anchored_and_diagnostic_only(self):
        import copy
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01Tests")
        source = fx_definition_lines(block)
        traced, _ = build_trace_definition(block)
        idx = traced.index(TRACE_LINE315_ALIAS_PATCHED_LINE)
        self.assertEqual(traced[idx-1], "  QAS01T '0315S'")
        self.assertEqual(traced[idx+1], "  QAS01T '0315E'")
        self.assertFalse(any(probe_line in traced for probe_line in TRACE_LINE315_PROBES))
        self.assertEqual(source[315-171], TRACE_LINE315_ANCHOR)
        idx316 = traced.index(TRACE_LINE316_ALIAS_PATCHED_LINE)
        self.assertEqual(traced[idx316-1], "  QAS01T '0316S'")
        self.assertEqual(traced[idx316+1], "  QAS01T '0316E'")
        self.assertFalse(any(probe_line in traced for probe_line in TRACE_LINE316_PROBES))
        self.assertEqual(source[316-171], TRACE_LINE316_ANCHOR)
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["trace_line316_alias_patch_line"], TRACE_LINE316_ALIAS_PATCHED_LINE)
        self.assertTrue(receipt["trace_line316_alias_patch_diagnostic_only"])
        self.assertEqual(receipt["subtest_probe_header"], SUBTEST_PROBE_HEADER)
        self.assertEqual(receipt["subtest_probe_payload_encoding"], "EC3_UCS_SHAPE_SENTINEL_V1")
        self.assertEqual(receipt["subtest_probe_ownership_trace_alias"], "QAS01OwnershipTraceMain")
        self.assertTrue(receipt["subtest_probe_ownership_trace_separate_tie"])
        self.assertEqual(receipt["subtest_probe_lines"], _subtest_probe_metadata(receipt["suite_paths"]))
        self.assertEqual(receipt["subtest_probe_count"], 1)
        self.assertTrue(receipt["subtest_probe_diagnostic_only"])
        self.assertTrue(receipt["subtest_probe_one_per_run"])
        self.assertTrue(receipt["subtest_probe_stop_after_capture"])
        self.assertTrue(receipt["subtest_probe_original_source_unchanged"])
        self.assertTrue(receipt["trace_line316_alias_patch_source_unchanged"])
        self.assertTrue(receipt["trace_line315_probe_diagnostic_only"])
        self.assertEqual(receipt["trace_line315_probe_header"], TRACE_LINE315_HEADER)
        self.assertEqual(receipt["trace_line315_probe_lines"], list(TRACE_LINE315_PROBES))
        self.assertEqual(receipt["trace_line315_alias_patch_line"], TRACE_LINE315_ALIAS_PATCHED_LINE)
        self.assertTrue(receipt["trace_line315_alias_patch_source_unchanged"])
        self.assertEqual(receipt["trace_line316_probe_header"], TRACE_LINE316_HEADER)
        self.assertEqual(receipt["trace_line316_probe_source_line"], 316)
        self.assertEqual(receipt["trace_line316_probe_source_anchor"], TRACE_LINE316_ANCHOR)
        self.assertEqual(receipt["trace_line316_probe_lines"], list(TRACE_LINE316_PROBES))
        self.assertEqual(len(TRACE_LINE316_PROBES), 14)
        self.assertTrue(receipt["trace_line316_probe_diagnostic_only"])
        self.assertTrue(receipt["trace_line316_probe_source_unchanged"])
        self.assertEqual(receipt["trace_line315_probe_reused_from_run"], 47441938506)
        self.assertEqual(receipt["trace_line316_probe_reused_from_run"], 47441938506)
        self.assertIs(receipt["trace_line315_probe_reexecuted"], False)
        self.assertIs(receipt["trace_line316_probe_reexecuted"], False)
        self.assertEqual(receipt["trace_value_helper_definition_lines"], len(TRACE_VALUE_HELPER))
        self.assertIn("PRIOR_NATIVE=47441938506|PROBE=NOT_REPEATED", receipt["trace_header"])
        self.assertEqual(receipt["ownership_trace_header"], OWNERSHIP_TRACE_HEADER)
        self.assertEqual(receipt["ownership_trace_alias"], "QAS01OwnershipTraceMain")
        self.assertTrue(receipt["ownership_trace_diagnostic_only"])
        self.assertTrue(receipt["ownership_trace_source_unchanged"])
        self.assertEqual(receipt["ownership_trace_statement_count"], len(receipt["ownership_trace_source_map"]))
        self.assertGreater(receipt["ownership_trace_assembly_chunks"], 1)
        self.assertEqual(sum(receipt["ownership_trace_part_sizes"]), receipt["ownership_trace_definition_lines"])
        self.assertTrue(all(size <= receipt["ownership_trace_assembly_part_size"] for size in receipt["ownership_trace_part_sizes"]))
        self.assertEqual(receipt["ownership_trace_tokens"], [token for i in range(1, receipt["ownership_trace_statement_count"]+1) for token in (f"O{i:03d}S", f"O{i:03d}E")])
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")
        invalid = copy.deepcopy(block)
        invalid["lines"][315-171] = TRACE_LINE315_ANCHOR.replace("(⊂6)", "(⊂,6)", 1)
        with self.assertRaisesRegex(ValueError, "LINE315_PROBE_ANCHOR_MISMATCH"):
            build_trace_definition(invalid)
        invalid316 = copy.deepcopy(block)
        invalid316["lines"][316-171] = TRACE_LINE316_ANCHOR.replace("(⊂6)", "(⊂,6)", 1)
        with self.assertRaisesRegex(ValueError, "LINE316_PROBE_ANCHOR_MISMATCH"):
            build_trace_definition(invalid316)

    def test_ownership_trace_definition_is_source_anchored_and_reversible(self):
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01OwnershipTests")
        source = fx_definition_lines(block)
        traced, tokens, source_map = build_ownership_trace_definition(block)
        self.assertEqual(traced[0], source[0].replace("RunStage01OwnershipTests", "QAS01OwnershipTraceMain", 1))
        expected = [(block["start_line"] + i, line.strip())
                    for i, line in enumerate(source[1:], 1) if line.strip()]
        self.assertEqual([(item["source_line"], item["statement"]) for item in source_map], expected)
        self.assertEqual(len(tokens), 2 * len(source_map))
        self.assertEqual(tokens, [token for i in range(1, len(source_map)+1)
                                  for token in (f"O{i:03d}S", f"O{i:03d}E")])
        for item in source_map:
            original_line = source[item["source_line"] - block["start_line"]]
            indent = original_line[:len(original_line) - len(original_line.lstrip())]
            if "⍝" in item["statement"]:
                start = traced.index(f"{indent}QAS01T '{item['start_token']}'")
                self.assertEqual(traced[start+1].strip(), item["statement"])
                self.assertEqual(traced[start+2], f"{indent}QAS01T '{item['end_token']}'")
            else:
                inline = f"{indent}QAS01T '{item['start_token']}' ⋄ {original_line.lstrip()} ⋄ QAS01T '{item['end_token']}'"
                self.assertIn(inline, traced)
        restored = [traced[0].replace("QAS01OwnershipTraceMain", "RunStage01OwnershipTests", 1)]
        for line in traced[1:]:
            stripped = line.lstrip()
            if stripped.startswith("QAS01T 'O") and line.endswith("'") and " ⋄ " not in line:
                continue
            if stripped.startswith("QAS01T 'O") and " ⋄ " in line:
                prefix, remainder = line.split(" ⋄ ", 1)
                statement, suffix = remainder.rsplit(" ⋄ QAS01T '", 1)
                indent = prefix[:len(prefix) - len(prefix.lstrip())]
                self.assertTrue(prefix.strip().endswith("S'"))
                self.assertTrue(suffix.endswith("'"))
                restored.append(indent + statement)
            else:
                restored.append(line)
        self.assertEqual(restored, source)
        _, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["ownership_trace_header"], OWNERSHIP_TRACE_HEADER)
        self.assertEqual(receipt["ownership_trace_tokens"], tokens)
        self.assertEqual(receipt["ownership_trace_source_map"], source_map)
        self.assertTrue(receipt["ownership_trace_source_unchanged"])

    def test_sauce_trace_alias_preserves_the_locked_sauce_statements(self):
        from stage01_fx_prefix_probe import nested_fx_expression
        block = next(b for b in self.locked["blocks"] if b["name"] == "Sauce")
        source = fx_definition_lines(block)
        traced, tokens = build_sauce_trace_definition(block)
        self.assertEqual(traced[0], source[0].replace(" Sauce ", " QAS01SauceMain ", 1))
        self.assertEqual(tokens, list(SAUCE_TRACE_TOKENS))
        self.assertEqual(len(tokens), 18)
        restored = [traced[0].replace(" QAS01SauceMain ", " Sauce ", 1)]
        restored += [line for line in traced[1:] if not line.startswith("  QAS01T '") and not line.strip().startswith("QAS01PV '")]
        restored = [SAUCE_TRACE_SUBSTITUTION[0] if line == SAUCE_TRACE_SUBSTITUTION[1] else line for line in restored]
        self.assertEqual(restored, source)
        self.assertEqual(SAUCE_TRACE_SUBSTITUTION[2], "TRANSIENT_QA_ALIAS_ONLY")
        self.assertIn(SAUCE_TRACE_SUBSTITUTION[1], traced)
        self.assertIn("  QAS01PV 'PAIR_SHAPE=' , ⍕⍴pair", traced)
        self.assertIn("  QAS01PV 'AFTER_SHAPE=' , ⍕⍴after", traced)
        self.assertIn("  QAS01PV 'AFTER_CONTENT_SHAPE=' , ⍕⍴⊃after", traced)
        for line, start, end in SAUCE_TRACE_STEPS:
            rendered = SAUCE_TRACE_SUBSTITUTION[1] if line == SAUCE_TRACE_SUBSTITUTION[0] else line
            index = traced.index(rendered)
            self.assertEqual(traced[index - 1], f"  QAS01T '{start}'")
            self.assertEqual(traced[index + 1], f"  QAS01T '{end}'")
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["sauce_trace_header"], SAUCE_TRACE_HEADER)
        self.assertEqual(receipt["sauce_trace_tokens"], list(SAUCE_TRACE_TOKENS))
        self.assertEqual(receipt["sauce_trace_definition_lines"], len(traced))
        self.assertTrue(receipt["sauce_trace_diagnostic_only"])
        self.assertTrue(receipt["sauce_trace_value_capture"])
        _, _, programs = self.decode(candidate)
        setup_line = "QAS01SauceDef←" + nested_fx_expression(traced)
        setup_codes = " ".join(str(ord(char)) for char in setup_line)
        self.assertTrue(any(setup_codes in program for program in programs))
        self.assertTrue(any("QAS01SetupSauceEC←⎕EC ⎕UCS" in program for program in programs))
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")

    def test_poststir_trace_alias_preserves_locked_loop_and_statement_order(self):
        from stage01_fx_prefix_probe import nested_fx_expression
        from stage01_authorized_import import build_saved_sum_ab_definition, SAVED_SUM_AB_HEADER, SAVED_SUM_AB_INPUT, SAVED_SUM_AB_HELPER
        block = next(b for b in self.locked["blocks"] if b["name"] == "PostStir12")
        source = fx_definition_lines(block)
        traced, tokens = build_poststir_trace_definition(block)
        self.assertEqual(traced[0], source[0].replace("PostStir12", "QAS01PostStir12Main", 1))
        self.assertEqual(tokens, list(POSTSTIR_TRACE_TOKENS))
        self.assertEqual(len(tokens), 892)
        restored = [traced[0].replace("QAS01PostStir12Main", "PostStir12", 1)]
        restored += [line for line in traced[1:] if not line.strip().startswith("QAS01PT '") and not line.strip().startswith("QAS01PV '")]
        restored = [POSTSTIR_TRACE_SUBSTITUTION[0] if line == POSTSTIR_TRACE_SUBSTITUTION[1] else line for line in restored]
        self.assertEqual(restored, source)
        self.assertEqual(POSTSTIR_TRACE_SUBSTITUTION[2], "TRANSIENT_QA_ALIAS_ONLY")
        self.assertIn("  QAS01PV 'BOWLS_SHAPE=' , ⍕⍴bowls", traced)
        self.assertIn("      QAS01PV 'OLD_SHAPE=' , ⍕⍴old", traced)
        self.assertIn("      QAS01PV 'SAVED_SHAPE=' , ⍕⍴saved", traced)
        self.assertIn("      QAS01PV 'RANK_SHAPE=' , ⍕⍴rank", traced)
        self.assertIn("  QAS01PT 'P000S'", traced)
        self.assertIn("      QAS01PT 'P006S'", traced)
        self.assertIn("      QAS01PT 'P006E'", traced)
        self.assertIn("  QAS01PT 'P000E'", traced)
        for line, start, end in POSTSTIR_TRACE_STEPS:
            rendered = POSTSTIR_TRACE_SUBSTITUTION[1] if line == POSTSTIR_TRACE_SUBSTITUTION[0] else line
            index = traced.index(rendered)
            indent = line[:len(line) - len(line.lstrip())]
            self.assertEqual(traced[index - 1], f"{indent}QAS01PT '{start}'")
            self.assertEqual(traced[index + 1], f"{indent}QAS01PT '{end}'")
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["poststir_trace_header"], POSTSTIR_TRACE_HEADER)
        self.assertEqual(receipt["poststir_trace_tokens"], list(POSTSTIR_TRACE_TOKENS))
        self.assertEqual(receipt["poststir_trace_definition_lines"], len(traced))
        self.assertTrue(receipt["poststir_trace_diagnostic_only"])
        self.assertTrue(receipt["poststir_trace_value_capture"])
        _, _, programs = self.decode(candidate)
        sauce_traced, _ = build_sauce_trace_definition(next(b for b in self.locked["blocks"] if b["name"] == "Sauce"))
        # Match the fixture marker, not the production runner marker basename.
        marker_path = pathlib.Path(MARKER)
        saved_sum_ab_values_path = str(marker_path.with_name(f"{marker_path.stem}_suite_saved_sum_ab_values.txt"))
        self.assertEqual(receipt["suite_paths"]["saved_sum_ab_values"], saved_sum_ab_values_path)
        saved_sum_ab = build_saved_sum_ab_definition(saved_sum_ab_values_path)
        self.assertTrue(saved_sum_ab[0].startswith("z←QAS01SavedSumABMain token;"))
        self.assertFalse(any(line.strip().startswith("∇") for line in saved_sum_ab))
        self.assertEqual(saved_sum_ab[-1], "  z←(⊂savedA),(⊂savedB),(⊂rankA),(⊂rankB),(⊂aUnrankEC),(⊂bUnrankEC)")
        self.assertIn("  bowlsA←⊃args[1]", saved_sum_ab)
        self.assertIn("  bowlsB←⊃⊃args[1]", saved_sum_ab)
        self.assertTrue(any("QAS01SavedSumABTie←(⎕UCS " in line for line in saved_sum_ab))
        self.assertTrue(all("QAS01PV" not in line for line in saved_sum_ab))
        self.assertEqual(SAVED_SUM_AB_HELPER, [
            "QAS01SavedSumABPV value;unused",
            "  unused←(value,⎕UCS 10) ⎕NAPPEND QAS01SavedSumABTie",
        ])
        self.assertEqual(receipt["saved_sum_ab_header"], SAVED_SUM_AB_HEADER)
        self.assertEqual(receipt["saved_sum_ab_values_header"], SAVED_SUM_AB_HEADER)
        self.assertEqual(receipt["saved_sum_ab_input_values"], [str(value) for value in SAVED_SUM_AB_INPUT])
        self.assertTrue(receipt["saved_sum_ab_diagnostic_only"])
        self.assertEqual(receipt["saved_sum_ab_execution_scope"], "QAS01SavedSumABMain_OWN_VALUE_TIE")
        embedded = [
            "QAS01PostStirHelperDef←" + nested_fx_expression(POSTSTIR_TRACE_HELPER),
            "QAS01PostStirDef←" + nested_fx_expression(traced),
            "QAS01SauceDef←" + nested_fx_expression(sauce_traced),
            "QAS01PermutationTraceHelperDef←" + nested_fx_expression(PERMUTATION_TRACE_HELPER),
            "QAS01PermutationValueHelperDef←" + nested_fx_expression(PERMUTATION_VALUE_HELPER),
            "QAS01PermutationDef←" + nested_fx_expression(build_permutation_trace_definition(next(b for b in self.locked["blocks"] if b["name"] == "PermutationUnrank1"))[0]),
        ]
        for line in embedded:
            needle = " ".join(str(ord(char)) for char in line)
            self.assertTrue(any(needle in program for program in programs))
        saved_sum_ab_def_needle = " ".join(str(ord(char)) for char in "QAS01SavedSumABDef←")
        self.assertTrue(any(saved_sum_ab_def_needle in program for program in programs))
        full_ab_def = " ".join(str(ord(char)) for char in "QAS01SavedSumABDef←" + nested_fx_expression(saved_sum_ab))
        self.assertTrue(any(full_ab_def in program for program in programs))
        self.assertTrue(any("QAS01SetupHelpersEC←⎕EC ⎕UCS" in program for program in programs))
        self.assertTrue(any("QAS01SetupPostStirEC←⎕EC ⎕UCS" in program for program in programs))
        self.assertTrue(any("QAS01SetupSauceEC←⎕EC ⎕UCS" in program for program in programs))
        embedded_ab_call = " ".join(str(ord(char)) for char in "QAS01SavedSumABDiagEC←⎕EC 'QAS01SavedSumABMain 0'")
        self.assertFalse(any(embedded_ab_call in program for program in programs))
        self.assertFalse(any("QAS01SavedSumABMain 0" in program for program in programs))
        self.assertTrue(any("QAS01SavedSumABDiagEC" in program and "⎕NAPPEND" in program for program in programs))
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")

    def test_poststir_saved_sum_calls_runtime_helper_without_direct_double_disclose(self):
        oracle = next(b for b in self.locked["blocks"] if b["name"] == "OracleInit")
        saved = next(b for b in self.locked["blocks"] if b["name"] == "PostStirSavedSum")
        oracle_lines = fx_definition_lines(oracle)
        saved_lines = fx_definition_lines(saved)
        self.assertIn("  postStirSavedTotalName←⎕FX (⊂'z←PostStirSavedTotal x'),(⊂'  z←+/⊃x')", oracle_lines)
        self.assertIn("  :If ~'PostStirSavedTotal'≡postStirSavedTotalName", oracle_lines)
        self.assertIn("  bowls←⊃args[1] ⋄ stir←args[2]", saved_lines)
        self.assertIn("  z←Save ((⍎'PostStirSavedTotal bowls')+(149×stir))", saved_lines)
        self.assertNotIn("bowls←⊃⊃args[1]", saved_lines)

    def test_permutation_unrank_trace_alias_captures_rank_and_loop_state(self):
        from stage01_fx_prefix_probe import nested_fx_expression
        block = next(b for b in self.locked["blocks"] if b["name"] == "PermutationUnrank1")
        source = fx_definition_lines(block)
        traced, tokens = build_permutation_trace_definition(block)
        self.assertEqual(traced[0], source[0].replace("PermutationUnrank1", "QAS01PermutationUnrank1Main", 1))
        self.assertEqual(tokens, list(PERMUTATION_TRACE_TOKENS))
        self.assertEqual(len(tokens), 98)
        restored = [traced[0].replace("QAS01PermutationUnrank1Main", "PermutationUnrank1", 1)]
        restored += [line for line in traced[1:] if not line.strip().startswith("QAS01UT '") and not line.strip().startswith("QAS01PV '")]
        self.assertEqual(restored, source)
        self.assertIn("  QAS01UT 'U001S'", traced)
        self.assertIn("  QAS01UT 'U005S'", traced)
        self.assertIn("  QAS01UT 'U005E'", traced)
        self.assertIn("  QAS01PV 'RANK1=' , ⍕rank1", traced)
        self.assertIn("  QAS01PV 'RANK1_CONTENT_SHAPE=' , ⍕⍴⊃rank1", traced)
        self.assertIn("  QAS01PV 'RANK1_CONTENT_VALUE=' , ⍕⊃rank1", traced)
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(receipt["permutation_trace_header"], PERMUTATION_TRACE_HEADER)
        self.assertEqual(receipt["permutation_trace_tokens"], list(PERMUTATION_TRACE_TOKENS))
        self.assertEqual(receipt["permutation_trace_definition_lines"], len(traced))
        self.assertTrue(receipt["permutation_trace_diagnostic_only"])
        self.assertTrue(receipt["permutation_trace_value_capture"])
        self.assertTrue(receipt["permutation_value_diagnostic_only"])
        _, _, programs = self.decode(candidate)
        embedded = [
            "QAS01PermutationTraceHelperDef←" + nested_fx_expression(PERMUTATION_TRACE_HELPER),
            "QAS01PermutationValueHelperDef←" + nested_fx_expression(PERMUTATION_VALUE_HELPER),
            "QAS01PermutationDef←" + nested_fx_expression(traced),
        ]
        for line in embedded:
            needle = " ".join(str(ord(char)) for char in line)
            self.assertTrue(any(needle in program for program in programs))
        self.assertTrue(any("QAS01SetupPermutationEC←⎕EC ⎕UCS" in program for program in programs))
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")

    def test_three_line_reverse_diff_and_no_repeated_witnesses(self):
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01Tests")
        source = fx_definition_lines(block)
        traced, _ = build_trace_definition(block)
        probe_records = _subtest_probe_metadata(_default_trace_suite_paths())
        probe_blocks = {p["line"]: _subtest_probe_lines(p) for p in probe_records}
        injected_lines = {line for lines in probe_blocks.values() for line in lines}
        injected_first = {lines[0]: source[line_no - 171] for line_no, lines in probe_blocks.items()}
        restored = [source[0]]
        for line in traced[1:]:
            if line.startswith("  QAS01T '") or line in TRACE_LINE315_PROBES or line in TRACE_LINE316_PROBES:
                continue
            if line in injected_first:
                restored.append(injected_first[line])
                continue
            if line in injected_lines:
                continue
            if line == TRACE_LINE315_ALIAS_PATCHED_LINE:
                restored.append(TRACE_LINE315_ANCHOR)
            elif line == TRACE_LINE316_ALIAS_PATCHED_LINE:
                restored.append(TRACE_LINE316_ANCHOR)
            else:
                restored.append(line)
        for line, before, after in TRACE_PATCHES:
            self.assertEqual(restored[line - 171], after)
        self.assertEqual(restored, source)
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        _, _, programs = self.decode(candidate)
        self.assertNotIn("line237_probes", receipt)
        self.assertNotIn("line280_probes", receipt)
        self.assertFalse(any(key.startswith("probe_") for key in receipt["suite_paths"]))
        self.assertNotIn("QAS01Probe280_", "".join(programs))
        self.assertNotIn("QAS01Probe237_", "".join(programs))
        self.assertIn("PATCH=TRACE_ONLY_LINE315_316_VECTOR_ALIAS|PRIOR_NATIVE=47441938506|PROBE=NOT_REPEATED|SUBTEST=323_ONE_PER_RUN_EC_ET_RAW_PAYLOAD_CAPTURE_STOP|OWNERSHIP_TRACE=SEPARATE_TIE_STATEMENT_START_END|LOCKED=LINE234+237+280|SPAN=278-288+312-316+323-325|", receipt["trace_header"])
        self.assertIn("STOP=AFTER_SINGLE_CAPTURE", SUBTEST_PROBE_HEADER)
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")

    def test_every_chunk_has_source_count_and_separate_exact_receipt(self):
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        _, _, programs = self.decode(candidate)
        for index, record in enumerate(receipt["chunk_records"]):
            n = EXPECTED_CHUNK_BOUNDARIES[index]
            previous = EXPECTED_CHUNK_BOUNDARIES[index - 1] if index else 0
            fx_count = n - previous
            with self.subTest(after=n):
                self.assertEqual(record["after"], n)
                self.assertEqual(record["name"], receipt["function_names"][n - 1])
                self.assertEqual(record["token_sha256"], hashlib.sha256(record["token"].encode("ascii")).hexdigest())
                self.assertEqual(record["expected_bytes"], len(record["token"].encode("ascii")))
                self.assertIn("SOURCE=" + SOURCE_COMMIT, record["token"])
                self.assertTrue(record["marker_path"].endswith("_after_" + f"{n:02d}" + ".txt"))
                self.assertEqual(record["inner_sha256"], hashlib.sha256(programs[index].encode("utf-8")).hexdigest())
                self.assertEqual(record["fx_in_chunk"], fx_count)
                self.assertEqual(programs[index].count(" Stage01PrefixFix "), fx_count)
                self.assertIn(f"{n} Stage01ChunkAssert 0", programs[index])
                self.assertEqual(programs[index].count("⎕NAPPEND"), 1)
        self.assertNotIn(MARKER, [r["marker_path"] for r in receipt["chunk_records"]])

    def test_workspace_encoding_reversible_and_ascii_only(self):
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        serialized, outer, _ = self.decode(candidate)
        self.assertTrue(serialized.isascii())
        self.assertNotIn("⋄", serialized)
        self.assertEqual(serialized.count("{diamond}"), 88 + receipt["trace_assembly_chunks"] + receipt["ownership_trace_assembly_chunks"])
        self.assertEqual(receipt["outer_lx_chars"], len(outer))
        self.assertEqual(receipt["outer_lx_sha256"], hashlib.sha256(outer.encode("utf-8")).hexdigest())
        self.assertIn("0=foo=:3", candidate.decode("cp1252"))
        self.assertNotIn(b"\r\n", candidate)

    def test_last_five_functions_each_have_isolated_native_checkpoint(self):
        candidate, receipt = build_stage01_chunked(BASE, ROOT, MARKER)
        _, _, programs = self.decode(candidate)
        last_five = [r["name"] for r in receipt["chunk_records"][-5:]]
        self.assertEqual(last_five, [
            "AssertTrue", "RunStage01OwnershipTests",
            "RunStage01OracleStateTests", "RunStage01YearTests",
            "RunStage01Tests",
        ])
        self.assertEqual([r["after"] for r in receipt["chunk_records"][-5:]], [91, 92, 93, 94, 95])
        for idx in range(18, 23):
            self.assertEqual(programs[idx].count(" Stage01PrefixFix "), 1)
            self.assertEqual(programs[idx].count("⎕NAPPEND"), 1)
        self.assertTrue(all(len(p) < 65000 for p in programs))

    def test_reproducible_and_original_line_endings_preserved(self):
        a, ra = build_stage01_chunked(BASE, ROOT, MARKER)
        b, rb = build_stage01_chunked(BASE, ROOT, MARKER)
        self.assertEqual(a, b)
        self.assertEqual(ra, rb)
        c, _ = build_stage01_chunked(BASE.replace(b"\n", b"\r\n"), ROOT, MARKER)
        self.assertNotIn(b"\n", c.replace(b"\r\n", b""))



    def test_ownership_line39_alias_patch_is_exact_and_reversible(self):
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01OwnershipTests")
        traced, tokens, source_map = build_ownership_trace_definition(block)
        patched, meta = build_ownership_line39_alias_definition(traced, source_map, "qa-test")
        entry = next(item for item in source_map if item["source_line"] == 39)
        expected = (
            f"  QAS01T '{entry['start_token']}' ⋄ "
            f"{OWNERSHIP_LINE39_ALIAS_PATCHED_LINE.lstrip()} ⋄ "
            f"QAS01T '{entry['end_token']}'"
        )
        self.assertEqual(entry["statement"], OWNERSHIP_LINE39_ANCHOR.strip())
        self.assertEqual(patched.count(expected), 1)
        self.assertEqual(tokens[28:30], ["O015S", "O015E"])
        self.assertIn("|QA=qa-test|SCOPE=DIAGNOSTIC_ONLY|LINE=39|PATCH=BOX_SCALAR_2_TO_BOX_VECTOR_2|", meta["ownership_line39_alias_header"])
        self.assertTrue(meta["ownership_line39_alias_header"].isascii())
        self.assertTrue(meta["ownership_line39_alias_diagnostic_only"])
        self.assertTrue(meta["ownership_line39_alias_source_unchanged"])
        self.assertTrue(meta["ownership_line39_alias_reverse_diff_exact"])
        self.assertFalse(meta["ownership_line39_alias_ab_probes_reexecuted"])

    def test_ownership_line59_probe_is_diagnostic_only_and_reversible(self):
        block = next(b for b in self.locked["blocks"] if b["name"] == "RunStage01OwnershipTests")
        traced, tokens, source_map = build_ownership_trace_definition(block)
        line39_patched, _ = build_ownership_line39_alias_definition(traced, source_map, "qa-test")
        probed, meta = build_ownership_line59_probe_definition(line39_patched, source_map, "qa-test")
        entry = next(item for item in source_map if item["source_line"] == 59)
        expected = (
            f"  QAS01T '{entry['start_token']}' ⋄ "
            f"{OWNERSHIP_LINE59_ANCHOR.lstrip()} ⋄ "
            f"QAS01T '{entry['end_token']}'"
        )
        self.assertEqual(entry["statement"], OWNERSHIP_LINE59_ANCHOR.strip())
        self.assertEqual(line39_patched.count(expected), 1)
        self.assertIn(OWNERSHIP_LINE59_PROBES[6], probed)
        self.assertIn(OWNERSHIP_LINE59_ANCHOR, probed)
        self.assertEqual(meta["ownership_line59_probe_source_line"], 59)
        self.assertTrue(meta["ownership_line59_probe_diagnostic_only"])
        self.assertTrue(meta["ownership_line59_probe_source_unchanged"])
        self.assertTrue(meta["ownership_line59_probe_reverse_diff_exact"])
        self.assertTrue(meta["ownership_line59_probe_header"].isascii())
        self.assertEqual(len(meta["ownership_line59_probe_lines"]), len(OWNERSHIP_LINE59_PROBES) + 1)

    def test_ownership_line39_candidate_reloads_runtime_without_repeating_accepted_receipts(self):
        candidate, receipt = build_stage01_ownership_line39_candidate(BASE, ROOT, MARKER, "qa-test")
        self.assertEqual(receipt["schema"], "APL_GERMAN_STAGE01_OWNERSHIP_LINE39_CANDIDATE_V1")
        self.assertEqual(receipt["source_commit"], SOURCE_COMMIT)
        self.assertEqual(receipt["qa_commit"], "qa-test")
        self.assertEqual(receipt["function_count"], 95)
        self.assertEqual(receipt["unique_function_count"], 95)
        self.assertEqual(receipt["chunk_count"], 23)
        self.assertEqual(len(receipt["chunk_boundaries"]), 23)
        self.assertEqual(receipt["per_chunk_checkpoint_receipts_generated"], 0)
        self.assertEqual(receipt["runtime_import_mode"], "CLEAN_WORKSPACE_RUNTIME_PREREQUISITE_ONLY")
        self.assertEqual(receipt["prior_95_fx_load_receipt_run"], 47507877278)
        self.assertFalse(receipt["original_suite_invoked"])
        self.assertFalse(receipt["a_b_probes_reexecuted"])
        self.assertFalse(receipt["helper_diagnostics_reexecuted"])
        self.assertFalse(receipt["final_113_byte_marker_generated"])
        self.assertEqual(receipt["invoked_entrypoints"], [
            "SourceLanguageCatalogInit", "MonsterBootstrapInit", "OracleInit",
            "Stage01FixturesInit", "QAS01TracePV", "QAS01OwnershipTraceMain",
        ])
        self.assertEqual(receipt["ownership_trace_tokens"][28:30], ["O015S", "O015E"])
        self.assertTrue(receipt["ownership_line39_alias_reverse_diff_exact"])
        self.assertEqual(receipt["ownership_line59_probe_source_line"], 59)
        self.assertTrue(receipt["ownership_line59_probe_diagnostic_only"])
        self.assertTrue(receipt["ownership_line59_probe_source_unchanged"])
        self.assertTrue(receipt["ownership_line59_probe_reverse_diff_exact"])
        self.assertTrue(receipt["trace_values_header_token"].isascii())
        self.assertIn("trace_values", receipt["evidence_paths"])
        self.assertIn("trace_value_helper_fx", receipt["evidence_paths"])
        self.assertTrue(receipt["load_gate_token"].endswith("|COUNT=95"))
        self.assertTrue(receipt["trace_header_token"].endswith("|SOURCE=" + SOURCE_COMMIT))
        self.assertTrue(receipt["setup_success_token"].endswith("|ALIAS=QAS01OwnershipTraceMain|LINE59_PROBE=TRUE"))
        self.assertIn("trace_header_written", receipt["evidence_paths"])
        self.assertIn("setup_ec_full", receipt["evidence_paths"])
        self.assertIn("load_gate", receipt["evidence_paths"])
        self.assertIn("setup_success", receipt["evidence_paths"])
        self.assertNotIn("load_payload", receipt["evidence_paths"])
        self.assertEqual(receipt["candidate_sha256"], hashlib.sha256(candidate).hexdigest())
        self.assertTrue(receipt["max_chunk_inner_chars"] < 65000)
        self.assertEqual(len(set(receipt["evidence_paths"].values())), len(receipt["evidence_paths"]))
        self.assertEqual(receipt["stage01"], "NOT_ACCEPTED")
        self.assertNotIn(STAGE01_MARKER.encode("ascii"), candidate)



if __name__ == "__main__":
    unittest.main()
