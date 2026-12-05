#!/usr/bin/env python3
"""Verify and launch the isolated Stage52 diagnostic from its compressed payload."""
from pathlib import Path
import gzip
import base64

archive_b64 = Path("scripts/stage52_foundation_diagnostics.py.gz.b64")
archive = Path("scripts/stage52_foundation_diagnostics.py.gz")
archive.write_bytes(base64.b64decode("".join(archive_b64.read_text(encoding="ascii").split())))
source = gzip.decompress(archive.read_bytes()).decode("utf-8")
print("DIAG_SCRIPT_GZIP_INTEGRITY=PASS")
old_base = 'BASE_SHA = "cb61971e7db03b674d65b32bd798fb7b5b37632a"'
if source.count(old_base) != 1:
    raise RuntimeError("Could not find the exact diagnostic base SHA")
source = source.replace(old_base, 'BASE_SHA = "784ccf5e9f2bc3320e13dcd13ff85acc78a4b608"', 1)
source = source.replace("import pastafari/gregorian\\n", "", 1)
old_test = '''pub fn foundation_diagnostics_test() {
  let day = reference_core.foundation_day
  let calculation_date = gregorian.from_engine_day(day)

  diag.reset()
  diag.mark("product.start")
  let assert Ok(_actual) = calendar.to_pastafarian_self(calculation_date)
  diag.mark("product.done")
  diag.report("product")

  diag.reset()
  diag.spawn_reference(day)
  let reference_status = diag.wait_reference(150000)
  diag.report("reference")
  io.println("DIAG_REFERENCE_STATUS=" <> reference_status)
}'''
new_test = '''pub fn foundation_diagnostics_test() {
  let calculation_day = reference_core.foundation_day
  let target_day = calculation_day - 1000

  diag.reset()
  diag.mark("product.start")
  let assert Ok(_actual) = calendar.calendar_date(calculation_day, target_day)
  diag.mark("product.done")
  diag.report("product")
  io.println("DIAG_TARGET=foundation_minus_1000")
}'''
if source.count(old_test) != 1:
    raise RuntimeError("Could not find the exact foundation diagnostic test preimage")
source = source.replace(old_test, new_test, 1)
ref_patch_start = source.index("        # Independent reference implementation instrumentation.")
ref_patch_end = source.index("        # Format only the disposable diagnostic copy", ref_patch_start)
source = source[:ref_patch_start] + source[ref_patch_end:]
old_run = '''        run = subprocess.run(["gleam", "test"], cwd=tmp, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=260)
        print("DIAG_TEST_EXIT=" + str(run.returncode))
        print(run.stdout)
'''
new_run = '''        try:
            run = subprocess.run(["gleam", "test"], cwd=tmp, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=520)
        except subprocess.TimeoutExpired as exc:
            print("DIAG_TEST_TIMEOUT=520")
            partial = exc.stdout or ""
            if isinstance(partial, bytes):
                partial = partial.decode("utf-8", "replace")
            print(partial)
            raise
        print("DIAG_TEST_EXIT=" + str(run.returncode))
        print(run.stdout)
'''
if source.count(old_run) != 1:
    raise RuntimeError("Could not find the exact bounded test runner")
source = source.replace(old_run, new_run, 1)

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
    case Key of
        <<"product.insertion_row">> ->
            Count = counters:get(Ref, Index),
            case Count rem 1000000 of
                0 -> io:format("DIAG_PROGRESS product.insertion_row=~p~n", [Count]);
                _ -> ok
            end;
        _ -> ok
    end,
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
