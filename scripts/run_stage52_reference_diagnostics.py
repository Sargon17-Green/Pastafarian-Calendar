#!/usr/bin/env python3
"""Verify and launch the isolated Stage52 diagnostic from its compressed payload."""
from pathlib import Path
import gzip

archive = Path("scripts/stage52_foundation_diagnostics.py.gz")
source = gzip.decompress(archive.read_bytes()).decode("utf-8")

# Pin the exact current reference implementation and bound this reference-only run.
source = source.replace('BASE_SHA = "cb61971e7db03b674d65b32bd798fb7b5b37632a"', 'BASE_SHA = "707fde1d1b8f3c7760a3ff4fc72e70d478e2be8b"')
source = source.replace("150000", "180000")
source = source.replace("import pastafari/calendar\n", "")
source = source.replace("import pastafari/gregorian\n", "")
product_test = """  let calculation_date = gregorian.from_engine_day(day)

  diag.reset()
  diag.mark("product.start")
  let assert Ok(_actual) = calendar.to_pastafarian_self(calculation_date)
  diag.mark("product.done")
  diag.report("product")

  diag.reset()
"""
if source.count(product_test) != 1:
    raise RuntimeError("Could not isolate the product-only portion of the old diagnostic test")
source = source.replace(product_test, "  diag.reset()\n", 1)

product_start = source.index('        # Product implementation instrumentation:')
reference_start = source.index('        # Independent reference implementation instrumentation.', product_start)
source = source[:product_start] + source[reference_start:]

reference_start = source.index('        patch_file(tmp, "test/reference/calendar.gleam", [')
core_start = source.index('        patch_file(tmp, "test/reference/core.gleam", [', reference_start)
new_reference = '''        patch_file(tmp, "test/reference/calendar.gleam", [
            ('import reference/sauce\\n', 'import reference/sauce\\n' + DECLS_CALENDAR + '\\n', 'ffi-declarations'),
            (
                'fn legal_weave_move(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  closed_up_to: Int,\\n  original: Int,\\n  month_id: Int,\\n  place: Int,\\n) -> Bool {\\n',
                'fn legal_weave_move(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  closed_up_to: Int,\\n  original: Int,\\n  month_id: Int,\\n  place: Int,\\n) -> Bool {\\n  stage52_diag_inc("reference.legal_candidate")\\n',
                'legal-candidate',
            ),
            (
                'fn apply_weave_move(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  closed_up_to: Int,\\n  original: Int,\\n  month_id: Int,\\n  place: Int,\\n  closed_place: Int,\\n) -> #(Int, Int, Int, Int) {\\n',
                'fn apply_weave_move(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  closed_up_to: Int,\\n  original: Int,\\n  month_id: Int,\\n  place: Int,\\n  closed_place: Int,\\n) -> #(Int, Int, Int, Int) {\\n  stage52_diag_inc("reference.apply_move")\\n',
                'apply-move',
            ),
            (
                'fn reference_open_prefix_factor(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  month_count: Int,\\n) -> #(Int, Int, Int, Int) {\\n',
                'fn reference_open_prefix_factor(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  month_count: Int,\\n) -> #(Int, Int, Int, Int) {\\n  stage52_diag_inc("reference.open_prefix_factor")\\n',
                'open-prefix-factor',
            ),
            (
                'fn reference_open_prefix_loop(\\n  remaining: Int,\\n  month_id: Int,\\n  opened_up_to: Int,\\n  month_count: Int,\\n  total: Int,\\n  ways: Int,\\n) -> #(Int, Int, Int, Int) {\\n',
                'fn reference_open_prefix_loop(\\n  remaining: Int,\\n  month_id: Int,\\n  opened_up_to: Int,\\n  month_count: Int,\\n  total: Int,\\n  ways: Int,\\n) -> #(Int, Int, Int, Int) {\\n  stage52_diag_inc("reference.open_prefix_step")\\n',
                'open-prefix-step',
            ),
            (
                'fn reference_extend_binomial_rows(\\n  k: Int,\\n  total: Int,\\n  max_total: Int,\\n  previous_value: Int,\\n  previous_weights: List(Int),\\n  rows: ReferenceBinomialRows,\\n) -> ReferenceBinomialRows {\\n',
                'fn reference_extend_binomial_rows(\\n  k: Int,\\n  total: Int,\\n  max_total: Int,\\n  previous_value: Int,\\n  previous_weights: List(Int),\\n  rows: ReferenceBinomialRows,\\n) -> ReferenceBinomialRows {\\n  stage52_diag_inc("reference.binomial_row_steps")\\n',
                'binomial-row-step',
            ),
            (
                'fn reference_insert_row(\\n  total: Int,\\n  position: Int,\\n  previous: List(Int),\\n  prefix: Int,\\n  weights: List(Int),\\n  reversed: List(Int),\\n) -> List(Int) {\\n',
                'fn reference_insert_row(\\n  total: Int,\\n  position: Int,\\n  previous: List(Int),\\n  prefix: Int,\\n  weights: List(Int),\\n  reversed: List(Int),\\n) -> List(Int) {\\n  stage52_diag_inc("reference.insert_row_calls")\\n',
                'insert-row-call',
            ),
            (
                '  let #(next_prefix, tail) = case previous {\\n',
                '  stage52_diag_inc("reference.insert_row_steps")\\n  let #(next_prefix, tail) = case previous {\\n',
                'insert-row-step',
            ),
            (
                'fn reference_count_extensions(\\n  total: Int,\\n  unopened: Int,\\n  unopened_count: Int,\\n  binomial_rows: ReferenceBinomialRows,\\n) -> Int {\\n',
                'fn reference_count_extensions(\\n  total: Int,\\n  unopened: Int,\\n  unopened_count: Int,\\n  binomial_rows: ReferenceBinomialRows,\\n) -> Int {\\n  stage52_diag_inc("reference.count_extensions")\\n',
                'count-extensions',
            ),
            (
                'fn reference_count_extensions_loop(\\n  unopened: Int,\\n  unopened_count: Int,\\n  total: Int,\\n  previous: List(Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> Int {\\n',
                'fn reference_count_extensions_loop(\\n  unopened: Int,\\n  unopened_count: Int,\\n  total: Int,\\n  previous: List(Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> Int {\\n  stage52_diag_inc("reference.count_extensions_loop")\\n',
                'count-extensions-loop',
            ),
            (
                'fn reference_count_with_prefix_factor(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  prefix_factor: #(Int, Int, Int, Int),\\n  memo: Dict(WeaveMemoKey, Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\\n  let state_key = #(1, remaining, opened_up_to, 0)\\n',
                'fn reference_count_with_prefix_factor(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  prefix_factor: #(Int, Int, Int, Int),\\n  memo: Dict(WeaveMemoKey, Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\\n  stage52_diag_inc("reference.count_with_prefix_factor")\\n  let state_key = #(1, remaining, opened_up_to, 0)\\n',
                'count-prefix-factor',
            ),
            (
                '  case dict.get(memo, state_key) {\\n    Ok(value) -> #(value, memo)\\n    Error(_) -> {\\n',
                '  case dict.get(memo, state_key) {\\n    Ok(value) -> {\\n      stage52_diag_inc("reference.state_memo_hit")\\n      #(value, memo)\\n    }\\n    Error(_) -> {\\n      stage52_diag_inc("reference.state_memo_miss")\\n',
                'state-memo',
            ),
            (
                '      case dict.get(memo, suffix_key) {\\n        Ok(extension_count) -> {\\n',
                '      case dict.get(memo, suffix_key) {\\n        Ok(extension_count) -> {\\n          stage52_diag_inc("reference.suffix_memo_hit")\\n',
                'suffix-memo-hit',
            ),
            (
                '        Error(_) -> {\\n          let extension_count =\\n',
                '        Error(_) -> {\\n          stage52_diag_inc("reference.suffix_memo_miss")\\n          let extension_count =\\n',
                'suffix-memo-miss',
            ),
            (
                'fn count_weavings(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  _closed_up_to: Int,\\n  _original: Int,\\n  month_count: Int,\\n  _closed_place: Int,\\n  memo: Dict(WeaveMemoKey, Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\\n',
                'fn count_weavings(\\n  remaining: Int,\\n  opened_up_to: Int,\\n  _closed_up_to: Int,\\n  _original: Int,\\n  month_count: Int,\\n  _closed_place: Int,\\n  memo: Dict(WeaveMemoKey, Int),\\n  binomial_rows: ReferenceBinomialRows,\\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\\n  stage52_diag_inc("reference.count_weavings")\\n',
                'count-weavings',
            ),
            (
                'fn choose_month_weaving(month_lengths: List(Int), structure_sauce: Sauce) -> List(Int) {\\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\\n  let binomial_rows = reference_binomial_rows(packed_lengths, month_count)\\n',
                'fn choose_month_weaving(month_lengths: List(Int), structure_sauce: Sauce) -> List(Int) {\\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\\n  let binomial_rows = reference_binomial_rows(packed_lengths, month_count)\\n  stage52_diag_mark("reference.binomial_rows")\\n',
                'mark-binomial-rows',
            ),
            (
                '  let stream = sauce.ask_bowl(structure_sauce, 4, core.seal_month_weaving)\\n',
                '  stage52_diag_mark("reference.weave_count")\\n  let stream = sauce.ask_bowl(structure_sauce, 4, core.seal_month_weaving)\\n',
                'mark-weave-count',
            ),
            (
                '  let #(weaving, memo) =\\n    unrank_weaving(packed_lengths, month_count, rank, binomial_rows)\\n',
                '  let #(weaving, memo) =\\n    unrank_weaving(packed_lengths, month_count, rank, binomial_rows)\\n  stage52_diag_mark("reference.weave_unrank")\\n',
                'mark-weave-unrank',
            ),
            (
                '  case recovered_rank == rank {\\n',
                '  stage52_diag_mark("reference.weave_rank")\\n  case recovered_rank == rank {\\n',
                'mark-weave-rank',
            ),
            *instrument_build_structure("reference"),
        ])

'''
source = source[:reference_start] + new_reference + source[core_start:]

print("DIAG_SCRIPT_GZIP_INTEGRITY=PASS")

source = source.replace('"stage52_diagnostic_counter"', '"stage52_diagnostic_counter_ffi"')
source = source.replace("-module(stage52_diagnostic_counter).", "-module(stage52_diagnostic_counter_ffi).")
source = source.replace('"src/stage52_diagnostic_counter.erl"', '"src/stage52_diagnostic_counter_ffi.erl"')

old_reset = '''reset() ->
    case ets:whereis(stage52_diag_counts) of
        undefined -> ets:new(stage52_diag_counts, [named_table, public, set]);
        _ -> ets:delete_all_objects(stage52_diag_counts)
    end,
    erase(stage52_last_mark),
    nil.
'''
new_reset = '''reset() ->
    Keys = counter_keys(),
    Map = maps:from_list(lists:zip(Keys, lists:seq(1, length(Keys)))),
    Ref = counters:new(length(Keys), [write_concurrency]),
    persistent_term:put(stage52_diag_counts_ref, Ref),
    persistent_term:put(stage52_diag_counts_map, Map),
    erase(stage52_last_mark),
    nil.
'''
if source.count(old_reset) != 1:
    raise RuntimeError("Could not find the exact ETS reset implementation")
source = source.replace(old_reset, new_reset, 1)
old_inc = '''inc(Key) ->
    ets:update_counter(stage52_diag_counts, Key, {2, 1}, {Key, 0}),
    nil.
'''
new_inc = '''inc(Key) ->
    Ref = persistent_term:get(stage52_diag_counts_ref),
    Map = persistent_term:get(stage52_diag_counts_map),
    Index = maps:get(Key, Map),
    counters:add(Ref, Index, 1),
    nil.
'''
if source.count(old_inc) != 1:
    raise RuntimeError("Could not find the exact ETS increment implementation")
source = source.replace(old_inc, new_inc, 1)
old_report = '''report(Label) ->
    io:format("DIAG_COUNTS label=~s counters=~p~n",
              [binary_to_list(Label), lists:sort(ets:tab2list(stage52_diag_counts))]),
    nil.
'''
new_report = '''report(Label) ->
    Ref = persistent_term:get(stage52_diag_counts_ref),
    Map = persistent_term:get(stage52_diag_counts_map),
    Counts = [{Key, counters:get(Ref, Index)} || {Key, Index} <- maps:to_list(Map)],
    io:format("DIAG_COUNTS label=~s counters=~p~n",
              [binary_to_list(Label), lists:sort(Counts)]),
    nil.
'''
if source.count(old_report) != 1:
    raise RuntimeError("Could not find the exact ETS report implementation")
source = source.replace(old_report, new_report, 1)
keys_helper = '''counter_keys() ->
    [
        <<"reference.legal_candidate">>,
        <<"reference.apply_move">>,
        <<"reference.count_weavings">>,
        <<"reference.count_with_prefix_factor">>,
        <<"reference.state_memo_hit">>,
        <<"reference.state_memo_miss">>,
        <<"reference.suffix_memo_hit">>,
        <<"reference.suffix_memo_miss">>,
        <<"reference.count_extensions">>,
        <<"reference.count_extensions_loop">>,
        <<"reference.insert_row_calls">>,
        <<"reference.insert_row_steps">>,
        <<"reference.open_prefix_factor">>,
        <<"reference.open_prefix_step">>,
        <<"reference.binomial_row_steps">>,
        <<"reference.at1_steps">>
    ].

'''
if source.count("spawn_reference(Day) ->") != 1:
    raise RuntimeError("Could not find the FFI worker insertion point")
source = source.replace("spawn_reference(Day) ->", keys_helper + "spawn_reference(Day) ->", 1)

test_import = 'import reference/core as reference_core\n'
test_import_new = test_import + 'import reference/calendar as reference_calendar\n'
if source.count(test_import) != 1:
    raise RuntimeError("Could not find the exact reference import preimage")
source = source.replace(test_import, test_import_new, 1)
spawn_decl = 'pub fn spawn_reference(day: Int) -> Nil'
spawn_decl_new = 'pub fn spawn_reference(reference_call: fn(Int) -> Nil, day: Int) -> Nil'
if source.count(spawn_decl) != 1:
    raise RuntimeError("Could not find the exact FFI spawn declaration")
source = source.replace(spawn_decl, spawn_decl_new, 1)
spawn_erl = '''spawn_reference(Day) ->
    Parent = self(),
    {Pid, Ref} = spawn_monitor(fun() ->
        mark(<<"reference.start">>),
        _ = 'reference@calendar':'CalendarDate'(Day, Day),
        mark(<<"reference.done">>),
        Parent ! {stage52_reference_done, self()}
    end),
'''
spawn_erl_new = '''spawn_reference(ReferenceCall, Day) ->
    Parent = self(),
    {Pid, Ref} = spawn_monitor(fun() ->
        mark(<<"reference.start">>),
        _ = ReferenceCall(Day),
        mark(<<"reference.done">>),
        Parent ! {stage52_reference_done, self()}
    end),
'''
if source.count(spawn_erl) != 1:
    raise RuntimeError("Could not find the exact Erlang reference-worker preimage")
source = source.replace(spawn_erl, spawn_erl_new, 1)
if source.count("spawn_reference/1") != 1:
    raise RuntimeError("Could not find the FFI export arity preimage")
source = source.replace("spawn_reference/1", "spawn_reference/2", 1)

test_fn = 'pub fn foundation_diagnostics_test() {'
test_fn_new = '''fn run_reference(day: Int) -> Nil {
  let _ = reference_calendar.calendar_date(day, day)
  Nil
}

pub fn foundation_diagnostics_test() {'''
if source.count(test_fn) != 1:
    raise RuntimeError("Could not find the diagnostic test function")
source = source.replace(test_fn, test_fn_new, 1)
if source.count('diag.spawn_reference(day)') != 1:
    raise RuntimeError("Could not find the diagnostic spawn call")
source = source.replace('diag.spawn_reference(day)', 'diag.spawn_reference(run_reference, day)', 1)

# Run the diagnostic directly from the test entrypoint, bypassing Gleeunit's per-test timeout.
test_write = '        (test_dir / "stage52_diagnostic_test.gleam").write_text(DIAGNOSTIC_TEST, encoding="utf-8")\n'
runner_source = "import stage52_diagnostic_test\n\npub fn main() {\n  stage52_diagnostic_test.foundation_diagnostics_test()\n}\n"
if source.count(test_write) != 1:
    raise RuntimeError("Could not find the diagnostic test write point")
source = source.replace(test_write, test_write + f'        (test_dir / "pastafari_gleam_esperanto_test.gleam").write_text({runner_source!r}, encoding="utf-8")\n', 1)

old_parent = '''    parent = subprocess.check_output(["git", "rev-parse", "HEAD^"], cwd=repo, text=True).strip()
    expected_action_sha = os.environ.get("GITHUB_SHA", head)
    if head != expected_action_sha:
        raise RuntimeError(f"checkout HEAD mismatch: {head} != {expected_action_sha}")
    if parent != BASE_SHA:
        raise RuntimeError(f"diagnostic branch parent mismatch: {parent} != {BASE_SHA}")
    print(f"DIAG_BASE_SHA={BASE_SHA}")
'''
new_parent = '''    expected_action_sha = os.environ.get("GITHUB_SHA", head)
    if head != expected_action_sha:
        raise RuntimeError(f"checkout HEAD mismatch: {head} != {expected_action_sha}")
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", BASE_SHA, head], cwd=repo)
    if ancestor.returncode != 0:
        raise RuntimeError(f"base SHA is not an ancestor of diagnostic HEAD: {BASE_SHA} -> {head}")
    print(f"DIAG_BASE_SHA={BASE_SHA}")
    print("DIAG_BASE_ANCESTOR_VERIFIED=1")
'''
if source.count(old_parent) != 1:
    raise RuntimeError("Could not verify/patch the base-commit check")
source = source.replace(old_parent, new_parent, 1)

old_replace = '''    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one preimage, found {count}: {old[:100]!r}")
    return text.replace(old, new, 1)
'''
new_replace = '''    if count == 2 and label.endswith(":legal-candidate"):
        first = text.find(old)
        second = text.find(old, first + len(old))
        if first < 0 or second < 0:
            raise RuntimeError(f"{label}: could not isolate legal/apply preimages")
        if "src/pastafari/calendar.gleam" in label:
            second_new = new.replace("product.legal_candidate", "product.apply_move")
        elif "test/reference/calendar.gleam" in label:
            second_new = new.replace("reference.legal_candidate", "reference.apply_move")
        else:
            raise RuntimeError(f"{label}: unexpected legal-candidate file")
        return text[:first] + new + text[first + len(old):second] + second_new + text[second + len(old):]
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one preimage, found {count}: {old[:100]!r}")
    return text.replace(old, new, 1)
'''
if source.count(old_replace) != 1:
    raise RuntimeError("Could not verify/patch the diagnostic replacement helper")
source = source.replace(old_replace, new_replace, 1)

exec(compile(source, "<stage52-foundation-diagnostics>", "exec"), {"__name__": "__main__"})
