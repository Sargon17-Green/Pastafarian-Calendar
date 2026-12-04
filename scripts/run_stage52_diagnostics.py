#!/usr/bin/env python3
"""Verify and launch the isolated Stage52 diagnostic from its compressed payload."""
from pathlib import Path
import gzip

archive = Path("scripts/stage52_foundation_diagnostics.py.gz")
source = gzip.decompress(archive.read_bytes()).decode("utf-8")
print("DIAG_SCRIPT_GZIP_INTEGRITY=PASS")

# Keep the Gleam wrapper module and the Erlang native module distinct.
source = source.replace('"stage52_diagnostic_counter"', '"stage52_diagnostic_counter_ffi"')
source = source.replace("-module(stage52_diagnostic_counter).", "-module(stage52_diagnostic_counter_ffi).")
source = source.replace('"src/stage52_diagnostic_counter.erl"', '"src/stage52_diagnostic_counter_ffi.erl"')

# Replace ETS counters with an OTP counters reference shared through persistent_term.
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
        <<"product.legal_candidate">>,
        <<"product.apply_move">>,
        <<"product.count_weavings">>,
        <<"product.memo_hit">>,
        <<"product.memo_miss">>,
        <<"product.open_prefix_factor">>,
        <<"product.count_extensions">>,
        <<"product.count_unopened">>,
        <<"product.insertion_row">>,
        <<"reference.legal_candidate">>,
        <<"reference.apply_move">>,
        <<"reference.count_weavings">>,
        <<"reference.memo_lookup">>,
        <<"reference.at1_steps">>
    ].

'''
if source.count("spawn_reference(Day) ->") != 1:
    raise RuntimeError("Could not find the FFI worker insertion point")
source = source.replace("spawn_reference(Day) ->", keys_helper + "spawn_reference(Day) ->", 1)

# The Gleam wrapper passes a closure to the Erlang worker.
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
test_write = '    (test_dir / "stage52_diagnostic_test.gleam").write_text(DIAGNOSTIC_TEST, encoding="utf-8")\n'
runner_source = "import stage52_diagnostic_test\n\npub fn main() {\n  stage52_diagnostic_test.foundation_diagnostics_test()\n}\n"
if source.count(test_write) != 1:
    raise RuntimeError("Could not find the diagnostic test write point")
source = source.replace(test_write, test_write + f'    (test_dir / "pastafari_gleam_esperanto_test.gleam").write_text({runner_source!r}, encoding="utf-8")\n', 1)

# Verify the exact original source SHA remains an ancestor of the diagnostic branch.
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

# Split identical list-access preimages into legal-candidate checks and applied transitions.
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
