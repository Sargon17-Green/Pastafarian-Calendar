#!/usr/bin/env python3
"""Bounded, QA-only diagnostics for Stage52 fixed-target/varying-calculation cases."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

BASE_SHA = "62f6770c250508add6c867263c5115d8940e5a67"
REFERENCE_TIMEOUT_MS = 180_000
RUN_TIMEOUT_SECONDS = 850

COUNTER_GLEAM = r"""
@external(erlang, "stage52_diagnostic_counter", "reset")
pub fn reset() -> Nil

@external(erlang, "stage52_diagnostic_counter", "inc")
pub fn inc(key: String) -> Nil

@external(erlang, "stage52_diagnostic_counter", "mark")
pub fn mark(label: String) -> Nil

@external(erlang, "stage52_diagnostic_counter", "geometry")
pub fn geometry(
  label: String,
  year: Int,
  year_days: Int,
  cutlets: Int,
  months: Int,
  month_lengths: List(Int),
) -> Nil

@external(erlang, "stage52_diagnostic_counter", "report")
pub fn report(label: String) -> Nil

@external(erlang, "stage52_diagnostic_counter", "spawn_reference")
pub fn spawn_reference(reference_call: fn(Int) -> Nil, day: Int) -> Nil

@external(erlang, "stage52_diagnostic_counter", "wait_reference")
pub fn wait_reference(timeout_ms: Int) -> String
"""

COUNTER_ERLANG = r"""
-module(stage52_diagnostic_counter).
-export([reset/0, inc/1, mark/1, geometry/6, report/1, spawn_reference/2, wait_reference/1]).

counter_keys() ->
  [
    <<"product.legal_candidate">>,
    <<"product.apply_move">>,
    <<"product.count_weavings">>,
    <<"product.memo_hit">>,
    <<"product.memo_miss">>,
    <<"product.open_prefix_factor">>,
    <<"product.count_open_prefix">>,
    <<"product.prefix_weight_lookup">>,
    <<"product.count_extensions">>,
    <<"product.count_unopened">>,
    <<"product.extension_weight_lookup">>,
    <<"product.insertion_row">>
  ].

reset() ->
  Keys = counter_keys(),
  Map = maps:from_list(lists:zip(Keys, lists:seq(1, length(Keys)))),
  Ref = counters:new(length(Keys), [write_concurrency]),
  persistent_term:put(stage52_diag_counts_ref, Ref),
  persistent_term:put(stage52_diag_counts_map, Map),
  erase(stage52_diag_last_mark),
  erase(stage52_diag_reference),
  ok.

inc(Key) ->
  Ref = persistent_term:get(stage52_diag_counts_ref),
  Map = persistent_term:get(stage52_diag_counts_map),
  Index = maps:get(Key, Map),
  counters:add(Ref, Index, 1),
  ok.

mark(Label) ->
  Now = erlang:monotonic_time(millisecond),
  case get(stage52_diag_last_mark) of
    {PreviousLabel, PreviousTime} ->
      io:format(
        "DIAG_PHASE label=~s previous=~s elapsed_ms=~p~n",
        [binary_to_list(Label), binary_to_list(PreviousLabel), Now - PreviousTime]
      );
    _ ->
      io:format("DIAG_PHASE label=~s start_ms=~p~n", [binary_to_list(Label), Now])
  end,
  put(stage52_diag_last_mark, {Label, Now}),
  ok.

geometry(Label, Year, YearDays, Cutlets, Months, Lengths) ->
  io:format(
    "DIAG_GEOMETRY label=~s year=~p year_days=~p cutlets=~p months=~p month_lengths=~p~n",
    [binary_to_list(Label), Year, YearDays, Cutlets, Months, Lengths]
  ),
  ok.

report(Label) ->
  Ref = persistent_term:get(stage52_diag_counts_ref),
  Map = persistent_term:get(stage52_diag_counts_map),
  Values = lists:sort([
    {Key, counters:get(Ref, Index)}
    || {Key, Index} <- maps:to_list(Map)
  ]),
  io:format("DIAG_COUNTERS label=~s values=~p~n", [binary_to_list(Label), Values]),
  ok.

spawn_reference(ReferenceCall, Day) ->
  Parent = self(),
  {Pid, Ref} = spawn_monitor(fun() ->
    mark(<<"reference.start">>),
    _ = ReferenceCall(Day),
    mark(<<"reference.done">>),
    Parent ! {stage52_reference_done, self()}
  end),
  put(stage52_diag_reference, {Pid, Ref}),
  ok.

wait_reference(TimeoutMs) ->
  case get(stage52_diag_reference) of
    {Pid, Ref} ->
      receive
        {stage52_reference_done, Pid} ->
          receive
            {'DOWN', Ref, process, Pid, normal} -> <<"completed">>;
            {'DOWN', Ref, process, Pid, Reason} ->
              list_to_binary(io_lib:format("failed:~p", [Reason]))
          after 1000 ->
            <<"done_without_down">>
          end;
        {'DOWN', Ref, process, Pid, Reason} ->
          list_to_binary(io_lib:format("failed:~p", [Reason]))
      after TimeoutMs ->
        exit(Pid, kill),
        receive
          {'DOWN', Ref, process, Pid, _} -> ok
        after 5000 ->
          ok
        end,
        <<"cutoff">>
      end;
    _ ->
      <<"not_started">>
  end.
"""

DIAGNOSTIC_TEST = r"""
import gleam/int
import gleam/io
import pastafari/calendar
import reference/calendar as reference_calendar
import reference/core as reference_core
import stage52_diagnostic_counter as diag

fn run_case(label: String, calculation_day: Int, target_day: Int) -> Nil {
  io.println(
    "DIAG_CASE_INPUT label="
    <> label
    <> " calculation_day="
    <> int.to_string(calculation_day)
    <> " target_day="
    <> int.to_string(target_day)
  )
  diag.reset()
  diag.mark("product." <> label <> ".start")
  let _ = calendar.calendar_date(calculation_day, target_day)
  diag.mark("product." <> label <> ".done")
  diag.report("product." <> label)
  let reference_call = fn(day) {
    let _ = reference_calendar.calendar_date(calculation_day, day)
    Nil
  }
  diag.reset()
  diag.spawn_reference(reference_call, target_day)
  let status = diag.wait_reference(180000)
  diag.report("reference." <> label)
  io.println("DIAG_REFERENCE_STATUS label=" <> label <> " status=" <> status)
  Nil
}

pub fn fixed_target_diagnostics_test() -> Nil {
  let foundation = reference_core.foundation_day
  let target_day = foundation + 750
  io.println("DIAG_FOUNDATION_DAY=" <> int.to_string(foundation))
  let _ = run_case("calculation_minus_500", foundation - 500, target_day)
  let _ = run_case("calculation_at_foundation", foundation, target_day)
  run_case("calculation_plus_500", foundation + 500, target_day)
}
"""

DECLS_CALENDAR = r"""
@external(erlang, "stage52_diagnostic_counter", "inc")
fn stage52_diag_inc(key: String) -> Nil

@external(erlang, "stage52_diagnostic_counter", "mark")
fn stage52_diag_mark(label: String) -> Nil

@external(erlang, "stage52_diagnostic_counter", "geometry")
fn stage52_diag_geometry(
  label: String,
  year: Int,
  year_days: Int,
  cutlets: Int,
  months: Int,
  month_lengths: List(Int),
) -> Nil
"""

DECLS_INC = r"""
@external(erlang, "stage52_diagnostic_counter", "inc")
fn stage52_diag_inc(key: String) -> Nil
"""

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one preimage, found {count}")
    return text.replace(old, new, 1)

def patch_file(root: Path, relative: str, transforms: list[tuple[str, str, str]]) -> None:
    path = root / relative
    text = path.read_text(encoding="utf-8")
    for old, new, label in transforms:
        text = replace_once(text, old, new, f"{relative}:{label}")
    path.write_text(text, encoding="utf-8")
    print(f"DIAG_PATCHED={relative} transformations={len(transforms)}")

def instrument_build_structure(prefix: str) -> list[tuple[str, str, str]]:
    return [
        ("  let first_day = year.open_gate_day + 1\n",
         f'  stage52_diag_mark("{prefix}.structure.start")\n  let first_day = year.open_gate_day + 1\n', "structure-start"),
        ("  let structure_sauce = sauce.sauce(calculation_day, first_day)\n",
         f'  let structure_sauce = sauce.sauce(calculation_day, first_day)\n  stage52_diag_mark("{prefix}.sauce")\n', "sauce"),
        ("  let cutlet_count = choose_cutlet_count(structure_sauce, year)\n",
         f'  let cutlet_count = choose_cutlet_count(structure_sauce, year)\n  stage52_diag_mark("{prefix}.cutlet_count")\n', "cutlet-count"),
        ("  let cutlet_names = choose_cutlet_names(structure_sauce, cutlet_count)\n",
         f'  stage52_diag_mark("{prefix}.cutlet_partition")\n  let cutlet_names = choose_cutlet_names(structure_sauce, cutlet_count)\n  stage52_diag_mark("{prefix}.cutlet_names")\n', "cutlet-names"),
        ("  let cutlets = materialize_cutlets(year, partition, cutlet_names, covered)\n",
         f'  let cutlets = materialize_cutlets(year, partition, cutlet_names, covered)\n  stage52_diag_mark("{prefix}.materialize_cutlets")\n', "materialize-cutlets"),
        ("  let month_count = choose_month_count(structure_sauce, year)\n",
         f'  let month_count = choose_month_count(structure_sauce, year)\n  stage52_diag_mark("{prefix}.month_count")\n', "month-count"),
        ("  let month_lengths = choose_month_lengths(structure_sauce, year, month_count)\n",
         f'  let month_lengths = choose_month_lengths(structure_sauce, year, month_count)\n  stage52_diag_mark("{prefix}.month_lengths")\n  stage52_diag_geometry("{prefix}", year.number, year.close_gate_day - year.open_gate_day, cutlet_count, month_count, month_lengths)\n', "month-lengths"),
        ("  let month_weaving = choose_month_weaving(structure_sauce, month_lengths)\n",
         f'  let month_weaving = choose_month_weaving(structure_sauce, month_lengths)\n  stage52_diag_mark("{prefix}.month_weaving")\n', "month-weaving"),
        ("  let month_names = choose_month_names(structure_sauce, month_count)\n",
         f'  let month_names = choose_month_names(structure_sauce, month_count)\n  stage52_diag_mark("{prefix}.month_names")\n', "month-names"),
    ]

def main() -> int:
    repo = Path.cwd()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    parent = subprocess.check_output(["git", "rev-parse", "HEAD^"], cwd=repo, text=True).strip()
    expected_action_sha = os.environ.get("GITHUB_SHA", head)
    if head != expected_action_sha:
        raise RuntimeError(f"checkout HEAD mismatch: {head} != {expected_action_sha}")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", BASE_SHA, head],
        cwd=repo,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if ancestor.returncode != 0:
        raise RuntimeError(f"diagnostic base is not an ancestor of HEAD: {BASE_SHA} !< {head}")
    print(f"DIAG_BASE_SHA={BASE_SHA}")
    print(f"DIAG_BRANCH_PARENT_SHA={parent}")
    print(f"DIAG_WORKFLOW_HEAD={head}")
    print(f"DIAG_REFERENCE_CUTOFF_MS={REFERENCE_TIMEOUT_MS}")

    with tempfile.TemporaryDirectory(prefix="stage52-fixed-target-diag-") as tmp_name:
        tmp = Path(tmp_name) / "repo"
        shutil.copytree(
            repo,
            tmp,
            ignore=shutil.ignore_patterns(".git", "build", ".github", "stage52-fixed-target-diagnostics.log"),
        )
        test_dir = tmp / "test"
        for path in list(test_dir.rglob("*_test.gleam")):
            if path.name == "pastafari_gleam_esperanto_test.gleam":
                continue
            path.rename(path.with_name(path.name + ".disabled"))

        (test_dir / "stage52_diagnostic_counter.gleam").write_text(COUNTER_GLEAM, encoding="utf-8")
        (tmp / "src/stage52_diagnostic_counter.erl").write_text(COUNTER_ERLANG, encoding="utf-8")
        (test_dir / "stage52_diagnostic_test.gleam").write_text(DIAGNOSTIC_TEST, encoding="utf-8")
        (test_dir / "pastafari_gleam_esperanto_test.gleam").write_text(
            "import stage52_diagnostic_test\n\npub fn main() {\n  stage52_diagnostic_test.fixed_target_diagnostics_test()\n}\n",
            encoding="utf-8",
        )

        patch_file(tmp, "src/pastafari/calendar.gleam", [
            ("import pastafari/source_language_catalog\n",
             "import pastafari/source_language_catalog\n" + DECLS_CALENDAR + "\n", "ffi-declarations"),
            ("fn legal_weave_move(\n  remaining: List(Int),\n  opened_up_to: Int,\n  closed_up_to: Int,\n  original: List(Int),\n  month_id: Int,\n) -> Bool {\n  let rem = at1(remaining, month_id)\n",
             "fn legal_weave_move(\n  remaining: List(Int),\n  opened_up_to: Int,\n  closed_up_to: Int,\n  original: List(Int),\n  month_id: Int,\n) -> Bool {\n  stage52_diag_inc(\"product.legal_candidate\")\n  let rem = at1(remaining, month_id)\n", "legal-candidate"),
            ("fn apply_weave_move(\n  remaining: List(Int),\n  opened_up_to: Int,\n  closed_up_to: Int,\n  original: List(Int),\n  month_id: Int,\n) -> #(List(Int), Int, Int) {\n  let rem = at1(remaining, month_id)\n",
             "fn apply_weave_move(\n  remaining: List(Int),\n  opened_up_to: Int,\n  closed_up_to: Int,\n  original: List(Int),\n  month_id: Int,\n) -> #(List(Int), Int, Int) {\n  stage52_diag_inc(\"product.apply_move\")\n  let rem = at1(remaining, month_id)\n", "apply-move"),
            ("  weight_cache: month_weave_suffix.BinomialWeightCache,\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\n  let #(total, ways, unopened) =\n",
             "  weight_cache: month_weave_suffix.BinomialWeightCache,\n) -> #(Int, Dict(WeaveMemoKey, Int)) {\n  stage52_diag_inc(\"product.count_weavings\")\n  let #(total, ways, unopened) =\n", "count-weavings"),
            ("    Ok(value) -> #(ways * value, memo)\n",
             "    Ok(value) -> {\n      stage52_diag_inc(\"product.memo_hit\")\n      #(ways * value, memo)\n    }\n", "memo-hit"),
            ("    Error(_) -> {\n      let value =\n        month_weave_suffix.count_extensions_with_cache(\n",
             "    Error(_) -> {\n      stage52_diag_inc(\"product.memo_miss\")\n      let value =\n        month_weave_suffix.count_extensions_with_cache(\n", "memo-miss"),
            *instrument_build_structure("product"),
        ])

        product_choose = (
            "  let weight_cache =\n"
            "    month_weave_suffix.build_binomial_weight_cache(month_lengths)\n"
            "  let #(count, memo) =\n"
            "    count_weavings(month_lengths, 0, 0, month_lengths, dict.new(), weight_cache)\n"
            "  let stream = sauce.ask_bowl(structure_sauce, 4, seal_month_weaving)\n"
            "  let rank = sauce.choose_rank(stream, count)\n"
            "  unrank_weaving(month_lengths, rank, count, memo, weight_cache)\n"
        )
        product_choose_new = (
            "  let weight_cache =\n"
            "    month_weave_suffix.build_binomial_weight_cache(month_lengths)\n"
            "  stage52_diag_mark(\"product.weight_cache\")\n"
            "  let #(count, memo) =\n"
            "    count_weavings(month_lengths, 0, 0, month_lengths, dict.new(), weight_cache)\n"
            "  stage52_diag_mark(\"product.weave_count\")\n"
            "  let stream = sauce.ask_bowl(structure_sauce, 4, seal_month_weaving)\n"
            "  let rank = sauce.choose_rank(stream, count)\n"
            "  let result = unrank_weaving(month_lengths, rank, count, memo, weight_cache)\n"
            "  stage52_diag_mark(\"product.weave_unrank\")\n"
            "  result\n"
        )
        p = tmp / "src/pastafari/calendar.gleam"
        p.write_text(replace_once(p.read_text(encoding="utf-8"), product_choose, product_choose_new, "product choose_month_weaving"), encoding="utf-8")

        patch_file(tmp, "src/pastafari/month_weave_suffix.gleam", [
            ("// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.\n",
             DECLS_INC + "\n// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.\n", "ffi-declarations"),
            ("pub fn open_prefix_factor_with_cache(\n  remaining: List(Int),\n  opened: Int,\n  weight_cache: BinomialWeightCache,\n) -> #(Int, Int, List(Int)) {\n",
             "pub fn open_prefix_factor_with_cache(\n  remaining: List(Int),\n  opened: Int,\n  weight_cache: BinomialWeightCache,\n) -> #(Int, Int, List(Int)) {\n  stage52_diag_inc(\"product.open_prefix_factor\")\n", "open-prefix-factor"),
            ("pub fn count_extensions_with_cache(\n  total: Int,\n  unopened: List(Int),\n  weight_cache: BinomialWeightCache,\n) -> Int {\n",
             "pub fn count_extensions_with_cache(\n  total: Int,\n  unopened: List(Int),\n  weight_cache: BinomialWeightCache,\n) -> Int {\n  stage52_diag_inc(\"product.count_extensions\")\n", "count-extensions"),
            ("fn count_open_prefix(\n  remaining: List(Int),\n  opened: Int,\n  total: Int,\n  ways: Int,\n  rows: Dict(#(Int, Int), List(Int)),\n) -> #(Int, Int, List(Int)) {\n",
             "fn count_open_prefix(\n  remaining: List(Int),\n  opened: Int,\n  total: Int,\n  ways: Int,\n  rows: Dict(#(Int, Int), List(Int)),\n) -> #(Int, Int, List(Int)) {\n  stage52_diag_inc(\"product.count_open_prefix\")\n", "count-open-prefix"),
            ("fn count_unopened(\n  remaining: List(Int),\n  total: Int,\n  previous: SparseRow,\n  rows: Dict(#(Int, Int), List(Int)),\n) -> Int {\n",
             "fn count_unopened(\n  remaining: List(Int),\n  total: Int,\n  previous: SparseRow,\n  rows: Dict(#(Int, Int), List(Int)),\n) -> Int {\n  stage52_diag_inc(\"product.count_unopened\")\n", "count-unopened"),
            ("fn insertion_row(\n  previous: List(Int),\n  prefix: Int,\n  weights: List(Int),\n  acc: List(Int),\n) -> List(Int) {\n",
             "fn insertion_row(\n  previous: List(Int),\n  prefix: Int,\n  weights: List(Int),\n  acc: List(Int),\n) -> List(Int) {\n  stage52_diag_inc(\"product.insertion_row\")\n", "insertion-row"),
            ("          let assert Ok(weights) = dict.get(rows, #(n - 1, total))\n          let assert [weight, ..] = weights\n          ways * weight\n",
             "          stage52_diag_inc(\"product.prefix_weight_lookup\")\n          let assert Ok(weights) = dict.get(rows, #(n - 1, total))\n          let assert [weight, ..] = weights\n          ways * weight\n", "prefix-weight-lookup"),
            ("    [n] -> {\n      let assert Ok(weights) = dict.get(rows, #(n - 1, total))\n",
             "    [n] -> {\n      stage52_diag_inc(\"product.extension_weight_lookup\")\n      let assert Ok(weights) = dict.get(rows, #(n - 1, total))\n", "extension-weight-lookup-final"),
            ("    [n, ..rest] -> {\n      let assert Ok(weights) = dict.get(rows, #(n - 2, total))\n",
             "    [n, ..rest] -> {\n      stage52_diag_inc(\"product.extension_weight_lookup\")\n      let assert Ok(weights) = dict.get(rows, #(n - 2, total))\n", "extension-weight-lookup-row"),
        ])

        patch_file(tmp, "test/reference/calendar.gleam", [
            ("import reference/sauce\n",
             "import reference/sauce\n" + DECLS_CALENDAR + "\n", "ffi-declarations"),
            *instrument_build_structure("reference"),
            ("fn choose_month_weaving(\n  structure_sauce: core.SauceResult,\n  month_lengths: List(Int),\n) -> List(Int) {\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\n  let extension_counts = reference_extension_counts(packed_lengths, month_count)\n",
             "fn choose_month_weaving(\n  structure_sauce: sauce.SauceResult,\n  month_lengths: List(Int),\n) -> List(Int) {\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\n  let extension_counts = reference_extension_counts(packed_lengths, month_count)\n  stage52_diag_mark(\"reference.extension_counts\")\n", "reference-extension-counts"),
            ("fn choose_month_weaving(\n  structure_sauce: core.SauceResult,\n  month_lengths: List(Int),\n) -> List(Int) {\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\n  let extension_counts = reference_extension_counts(packed_lengths, month_count)\n  stage52_diag_mark(\"reference.extension_counts\")\n  let #(count, _) =\n    count_weavings(\n      packed_lengths,\n      0,\n      0,\n      packed_lengths,\n      month_count,\n      1,\n      dict.new(),\n      extension_counts,\n    )\n",\n             "fn choose_month_weaving(\n  structure_sauce: core.SauceResult,\n  month_lengths: List(Int),\n) -> List(Int) {\n  let #(packed_lengths, month_count) = pack_weave_lengths(month_lengths)\n  let extension_counts = reference_extension_counts(packed_lengths, month_count)\n  stage52_diag_mark(\"reference.extension_counts\")\n  let #(count, _) =\n    count_weavings(\n      packed_lengths,\n      0,\n      0,\n      packed_lengths,\n      month_count,\n      1,\n      dict.new(),\n      extension_counts,\n    )\n  stage52_diag_mark(\"reference.weave_count\")\n",\n             "reference-weave-count"),
            ("  let #(weaving, memo) =\n    unrank_weaving(packed_lengths, month_count, rank, extension_counts)\n",
             "  let #(weaving, memo) =\n    unrank_weaving(packed_lengths, month_count, rank, extension_counts)\n  stage52_diag_mark(\"reference.weave_unrank\")\n", "reference-weave-unrank"),
        ])

        fmt = subprocess.run(
            ["gleam", "format", "src", "test"],
            cwd=tmp,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
        print("DIAG_FORMAT_EXIT=" + str(fmt.returncode))
        print(fmt.stdout)
        if fmt.returncode != 0:
            raise RuntimeError("gleam format failed in disposable diagnostic copy")
        run = subprocess.run(
            ["gleam", "test"],
            cwd=tmp,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=RUN_TIMEOUT_SECONDS,
        )
        print("DIAG_TEST_EXIT=" + str(run.returncode))
        print(run.stdout)
        if run.returncode != 0:
            raise RuntimeError("isolated fixed-target diagnostic failed; see emitted output")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"DIAG_FATAL={type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
