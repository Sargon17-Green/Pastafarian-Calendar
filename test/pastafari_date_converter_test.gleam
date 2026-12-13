import gleam/list
import gleeunit/should
import pastafari/calendar
import pastafari/gregorian
import pastafari/month_weave_suffix
import pastafari/source_language_catalog
import reference/calendar as reference_calendar
import reference/core as reference_core

fn reference_leap_year(year: Int) -> Bool {
  year % 4 == 0 && { year % 100 != 0 || year % 400 == 0 }
}

fn reference_days_in_month(year: Int, month: Int) -> Int {
  case month {
    1 -> 31
    2 ->
      case reference_leap_year(year) {
        True -> 29
        False -> 28
      }
    3 -> 31
    4 -> 30
    5 -> 31
    6 -> 30
    7 -> 31
    8 -> 31
    9 -> 30
    10 -> 31
    11 -> 30
    12 -> 31
    _ -> 0
  }
}

fn walk_gregorian_cycle(
  year: Int,
  month: Int,
  day: Int,
  engine_day: Int,
) -> Int {
  case year > 400 {
    True -> engine_day
    False ->
      case month > 12 {
        True -> walk_gregorian_cycle(year + 1, 1, 1, engine_day)
        False ->
          case day > reference_days_in_month(year, month) {
            True -> walk_gregorian_cycle(year, month + 1, 1, engine_day)
            False -> {
              let date =
                gregorian.GregorianDate(year: year, month: month, day: day)
              gregorian.to_engine_day(date) |> should.equal(Ok(engine_day))
              gregorian.from_engine_day(engine_day) |> should.equal(date)
              gregorian.to_scroll_day(date) |> should.equal(Ok(engine_day + 1))
              gregorian.from_scroll_day(engine_day + 1) |> should.equal(date)
              walk_gregorian_cycle(year, month, day + 1, engine_day + 1)
            }
          }
      }
  }
}

fn assert_date_fields(
  actual: calendar.PastafarianDate,
  expected: reference_calendar.CalendarDate,
) {
  actual.year_number |> should.equal(expected.year_number)
  actual.cutlet_name |> should.equal(expected.cutlet_name)
  actual.day_in_cutlet |> should.equal(expected.day_in_cutlet)
  actual.month_name |> should.equal(expected.month_name)
  actual.day_in_month |> should.equal(expected.day_in_month)
  source_language_catalog.cutlet_name(actual.cutlet_index)
  |> should.equal(actual.cutlet_name)
  source_language_catalog.month_name(actual.month_index)
  |> should.equal(actual.month_name)
}

fn assert_matches_reference(calculation_day: Int, target_day: Int) {
  let actual = calendar.calendar_date(calculation_day, target_day)
  let expected = reference_calendar.calendar_date(calculation_day, target_day)
  assert_date_fields(actual, expected)
}

fn assert_matches_reference_batch(
  expected: List(reference_calendar.CalendarDate),
  actuals: List(calendar.PastafarianDate),
) {
  case expected, actuals {
    [], [] -> Nil
    [date, ..rest_dates], [actual, ..rest_actuals] -> {
      assert_date_fields(actual, date)
      assert_matches_reference_batch(rest_dates, rest_actuals)
    }
    _, _ -> panic as "Malsama nombro de batch-rezultoj"
  }
}

fn cutlet_boundary_days(cutlets: List(reference_calendar.Cutlet)) -> List(Int) {
  case cutlets {
    [] -> []
    [cutlet, ..rest] -> [
      cutlet.first_day,
      cutlet.last_day,
      ..cutlet_boundary_days(rest)
    ]
  }
}

fn month_boundary_days(
  weaving: List(Int),
  day: Int,
  previous_month: Int,
  reversed: List(Int),
) -> List(Int) {
  case weaving {
    [] -> list.reverse(reversed)
    [month, ..rest] -> {
      let next = case month != previous_month {
        True -> [day, ..reversed]
        False -> reversed
      }
      month_boundary_days(rest, day + 1, month, next)
    }
  }
}

pub fn gregorian_epoch_test() {
  let date = gregorian.GregorianDate(year: 1, month: 1, day: 1)
  gregorian.to_engine_day(date) |> should.equal(Ok(0))
  gregorian.from_engine_day(0) |> should.equal(date)
}

pub fn gregorian_scroll_anchors_test() {
  let epoch = gregorian.GregorianDate(year: 1, month: 1, day: 1)
  let foundation = gregorian.GregorianDate(year: -41_221, month: 12, day: 22)
  let tablets = gregorian.GregorianDate(year: -762, month: 6, day: 7)
  gregorian.to_scroll_day(epoch) |> should.equal(Ok(1))
  gregorian.from_scroll_day(1) |> should.equal(epoch)
  gregorian.to_engine_day(foundation) |> should.equal(Ok(-15_055_672))
  gregorian.to_scroll_day(foundation) |> should.equal(Ok(-15_055_671))
  gregorian.from_scroll_day(-15_055_671) |> should.equal(foundation)
  gregorian.to_engine_day(tablets) |> should.equal(Ok(-278_523))
  gregorian.to_scroll_day(tablets) |> should.equal(Ok(-278_522))
  gregorian.from_scroll_day(-278_522) |> should.equal(tablets)
  gregorian.to_scroll_day(gregorian.GregorianDate(year: 2025, month: 2, day: 29))
  |> should.equal(Error(gregorian.InvalidDay))
}

pub fn gregorian_unix_epoch_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 1970, month: 1, day: 1))
  |> should.equal(Ok(719_162))
}

pub fn gregorian_j2000_anchor_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 2000, month: 1, day: 1))
  |> should.equal(Ok(730_119))
}

pub fn gregorian_foundation_day_axis_test() {
  gregorian.project_day_number(-15_055_671) |> should.equal(-13_334_246)
}

pub fn gregorian_leap_2000_test() {
  gregorian.is_leap_year(2000) |> should.equal(True)
  let assert Ok(_) =
    gregorian.to_engine_day(gregorian.GregorianDate(
      year: 2000,
      month: 2,
      day: 29,
    ))
}

pub fn gregorian_non_leap_1900_test() {
  gregorian.is_leap_year(1900) |> should.equal(False)
  gregorian.to_engine_day(gregorian.GregorianDate(year: 1900, month: 2, day: 29))
  |> should.equal(Error(gregorian.InvalidDay))
}

pub fn gregorian_leap_year_zero_test() {
  gregorian.is_leap_year(0) |> should.equal(True)
  let assert Ok(_) =
    gregorian.to_engine_day(gregorian.GregorianDate(year: 0, month: 2, day: 29))
}

pub fn gregorian_negative_century_test() {
  gregorian.is_leap_year(-100) |> should.equal(False)
  gregorian.is_leap_year(-400) |> should.equal(True)
}

pub fn gregorian_negative_year_axis_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 0, month: 1, day: 1))
  |> should.equal(Ok(-366))
  gregorian.to_engine_day(gregorian.GregorianDate(year: -1, month: 1, day: 1))
  |> should.equal(Ok(-731))
  gregorian.to_engine_day(gregorian.GregorianDate(year: -4, month: 1, day: 1))
  |> should.equal(Ok(-1827))
  gregorian.to_engine_day(gregorian.GregorianDate(year: -400, month: 1, day: 1))
  |> should.equal(Ok(-146_463))
}

pub fn gregorian_invalid_month_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 2026, month: 13, day: 1))
  |> should.equal(Error(gregorian.InvalidMonth))
}

pub fn gregorian_invalid_day_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 2026, month: 1, day: 0))
  |> should.equal(Error(gregorian.InvalidDay))
}

pub fn gregorian_non_leap_february_29_test() {
  gregorian.to_engine_day(gregorian.GregorianDate(year: 2025, month: 2, day: 29))
  |> should.equal(Error(gregorian.InvalidDay))
}

pub fn gregorian_leap_february_29_test() {
  let assert Ok(_) =
    gregorian.to_engine_day(gregorian.GregorianDate(
      year: 2024,
      month: 2,
      day: 29,
    ))
}

pub fn gregorian_negative_year_round_trip_test() {
  let date = gregorian.GregorianDate(year: -400, month: 2, day: 29)
  let assert Ok(day) = gregorian.to_engine_day(date)
  gregorian.from_engine_day(day) |> should.equal(date)
}

pub fn gregorian_full_400_year_cycle_test() {
  walk_gregorian_cycle(1, 1, 1, 0) |> should.equal(146_097)
}

// Orakolo: rekta enumerado de ĉiuj permesitaj sekvaj simboloj.
fn brute_suffix_count(remaining: List(Int)) -> Int {
  case list.all(remaining, fn(n) { n == 0 }) {
    True -> 1
    False -> brute_suffix_choices(remaining, [], False)
  }
}

fn brute_suffix_choices(
  remaining: List(Int),
  reversed: List(Int),
  earlier_positive: Bool,
) -> Int {
  case remaining {
    [] -> 0
    [n, ..rest] -> {
      let block = case n > 1 || { n == 1 && !earlier_positive } {
        True -> {
          let next = list.append(list.reverse(reversed), [n - 1, ..rest])
          brute_suffix_count(next)
        }
        False -> 0
      }
      block
      + brute_suffix_choices(rest, [n, ..reversed], earlier_positive || n > 0)
    }
  }
}

fn check_suffix_states(slots: Int, reversed: List(Int)) {
  case slots == 0 {
    True -> {
      let remaining = list.reverse(reversed)
      month_weave_suffix.count(remaining)
      |> should.equal(brute_suffix_count(remaining))
    }
    False -> {
      check_suffix_states(slots - 1, [0, ..reversed])
      check_suffix_states(slots - 1, [1, ..reversed])
      check_suffix_states(slots - 1, [2, ..reversed])
      check_suffix_states(slots - 1, [3, ..reversed])
    }
  }
}

pub fn month_weave_opened_suffix_exact_count_test() {
  check_suffix_states(4, [])
}

// Orakolo: rekta branĉado laŭ la du ordigitaj limoj, sen binomoj.
fn brute_partial(remaining: List(Int), opened: Int, closed: Int) -> Int {
  case list.all(remaining, fn(n) { n == 0 }) {
    True -> 1
    False -> {
      let total = brute_partial_choices(remaining, [], 1, opened, closed)
      month_weave_suffix.count_partial(remaining, opened)
      |> should.equal(total)
      total
    }
  }
}

fn brute_partial_choices(
  remaining: List(Int),
  reversed: List(Int),
  id: Int,
  opened: Int,
  closed: Int,
) -> Int {
  case remaining {
    [] -> 0
    [n, ..rest] -> {
      let block = case
        n > 0 && id <= opened + 1 && { n != 1 || id == closed + 1 }
      {
        True -> {
          let next = list.append(list.reverse(reversed), [n - 1, ..rest])
          let next_opened = case id > opened {
            True -> id
            False -> opened
          }
          let next_closed = case n == 1 {
            True -> id
            False -> closed
          }
          brute_partial(next, next_opened, next_closed)
        }
        False -> 0
      }
      block
      + brute_partial_choices(rest, [n, ..reversed], id + 1, opened, closed)
    }
  }
}

fn check_cached_suffix_count(remaining: List(Int)) {
  let cache = month_weave_suffix.build_binomial_weight_cache(remaining)
  // This state is still unopened: the oracle must enforce both first-open
  // and last-close order. Zero-length entries are absent months.
  let nonempty_months = list.filter(remaining, fn(days) { days > 0 })
  let expected =
    list.length(brute_weave_words(nonempty_months, 0, 0, nonempty_months, []))
  month_weave_suffix.count_extensions_with_cache(0, remaining, cache)
  |> should.equal(expected)
}

pub fn month_weave_partially_opened_exact_count_test() {
  check_cached_suffix_count([1, 2, 2])
  check_cached_suffix_count([2, 1, 2])
  check_cached_suffix_count([1, 1, 2, 3])
  check_cached_suffix_count([1, 0, 2, 2])
  brute_partial([3, 3, 3], 0, 0) |> should.equal(71)
  brute_partial([1, 2, 3], 0, 0) |> should.equal(3)
  brute_partial([2, 2, 2, 2], 0, 0) |> should.equal(14)
  brute_partial([4, 4, 4], 0, 0) |> should.equal(1301)
  brute_partial([5, 3, 4], 0, 0) |> should.equal(799)
  brute_partial([3, 3, 4], 2, 0) |> should.equal(840)

  let original_cache1 =
    month_weave_suffix.build_binomial_weight_cache([3, 4, 4])
  let #(total1, ways1, unopened1) =
    month_weave_suffix.open_prefix_factor_with_cache(
      [1, 3, 4],
      2,
      original_cache1,
    )
  let cached1 =
    ways1
    * month_weave_suffix.count_extensions_with_cache(
      total1,
      unopened1,
      original_cache1,
    )
  cached1 |> should.equal(brute_partial([1, 3, 4], 2, 0))

  let original_cache2 =
    month_weave_suffix.build_binomial_weight_cache([5, 5, 5])
  let #(total2, ways2, unopened2) =
    month_weave_suffix.open_prefix_factor_with_cache(
      [2, 5, 5],
      1,
      original_cache2,
    )
  let cached2 =
    ways2
    * month_weave_suffix.count_extensions_with_cache(
      total2,
      unopened2,
      original_cache2,
    )
  cached2 |> should.equal(brute_partial([2, 5, 5], 1, 0))
}

// Small-state list oracle: enumerate legal moves directly, without packed
// arithmetic, suffix dynamic programming, or product-module helpers.
fn brute_weave_words(
  remaining: List(Int),
  opened_up_to: Int,
  closed_up_to: Int,
  original: List(Int),
  reversed_word: List(Int),
) -> List(List(Int)) {
  case list.all(remaining, fn(n) { n == 0 }) {
    True -> {
      [list.reverse(reversed_word)]
    }
    False -> {
      brute_weave_word_choices(
        remaining,
        original,
        original,
        [],
        1,
        opened_up_to,
        closed_up_to,
        reversed_word,
      )
    }
  }
}

fn brute_weave_word_choices(
  remaining: List(Int),
  original: List(Int),
  full_original: List(Int),
  reversed: List(Int),
  month_id: Int,
  opened_up_to: Int,
  closed_up_to: Int,
  reversed_word: List(Int),
) -> List(List(Int)) {
  case remaining, original {
    [], [] -> []
    [n, ..rest], [initial, ..original_rest] -> {
      let legal =
        n > 0
        && { n < initial || month_id == opened_up_to + 1 }
        && { n != 1 || month_id == closed_up_to + 1 }
      let branch = case legal {
        True -> {
          let next_remaining =
            list.append(list.reverse(reversed), [n - 1, ..rest])
          let next_opened = case n == initial {
            True -> {
              month_id
            }
            False -> {
              opened_up_to
            }
          }
          let next_closed = case n == 1 {
            True -> {
              month_id
            }
            False -> {
              closed_up_to
            }
          }
          brute_weave_words(
            next_remaining,
            next_opened,
            next_closed,
            full_original,
            [month_id, ..reversed_word],
          )
        }
        False -> {
          []
        }
      }
      list.append(
        branch,
        brute_weave_word_choices(
          rest,
          original_rest,
          full_original,
          [n, ..reversed],
          month_id + 1,
          opened_up_to,
          closed_up_to,
          reversed_word,
        ),
      )
    }
    _, _ -> panic as "Ne kongruaj longoj en la rekta teksada orakolo"
  }
}

fn assert_ranked_weave_words(
  lengths: List(Int),
  words: List(List(Int)),
  rank: Int,
) {
  case words {
    [] -> Nil
    [expected, ..rest] -> {
      reference_calendar.month_weaving_rank_for_test(lengths, expected)
      |> should.equal(rank)
      reference_calendar.month_weaving_unrank_for_test(lengths, rank)
      |> should.equal(expected)
      assert_ranked_weave_words(lengths, rest, rank + 1)
    }
  }
}

fn assert_reference_weaving_matches_brute(lengths: List(Int)) {
  let words = brute_weave_words(lengths, 0, 0, lengths, [])
  reference_calendar.month_weaving_count_for_test(lengths)
  |> should.equal(list.length(words))
  assert_ranked_weave_words(lengths, words, 1)
}

pub fn month_weave_reference_packed_state_preserves_direct_oracle_test() {
  assert_reference_weaving_matches_brute([1, 2, 3])
  assert_reference_weaving_matches_brute([2, 2, 2])
  assert_reference_weaving_matches_brute([3, 3, 3])
  assert_reference_weaving_matches_brute([2, 2, 2, 2])
  assert_reference_weaving_matches_brute([4, 3, 2])
}

pub fn calendar_self_date_at_foundation_test() {
  let day = reference_core.foundation_day
  let calculation_date = gregorian.from_engine_day(day - 1)
  let assert Ok(actual) = calendar.to_pastafarian_self(calculation_date)
  let expected = reference_calendar.calendar_date(day, day)
  actual.year_number |> should.equal(expected.year_number)
  actual.cutlet_name |> should.equal(expected.cutlet_name)
  actual.day_in_cutlet |> should.equal(expected.day_in_cutlet)
  actual.month_name |> should.equal(expected.month_name)
  actual.day_in_month |> should.equal(expected.day_in_month)
  actual.year_number |> should.equal(5000)
}

pub fn calendar_asymmetric_calculation_and_target_test() {
  assert_matches_reference(
    reference_core.foundation_day + 1000,
    reference_core.foundation_day - 500,
  )
}

pub fn calendar_fixed_calculation_vary_target_test() {
  let calculation_day = reference_core.foundation_day
  let target_days = [
    calculation_day - 1000,
    calculation_day - 1,
    calculation_day,
    calculation_day + 1,
    calculation_day + 1000,
  ]
  let actuals = calendar.calendar_dates(calculation_day, target_days)
  let expected = reference_calendar.calendar_dates(calculation_day, target_days)
  assert_matches_reference_batch(expected, actuals)
}

pub fn calendar_fixed_target_vary_calculation_test() {
  let target_day = reference_core.foundation_day + 750
  assert_matches_reference(reference_core.foundation_day - 500, target_day)
  assert_matches_reference(reference_core.foundation_day, target_day)
  assert_matches_reference(reference_core.foundation_day + 500, target_day)
}

pub fn calendar_negative_day_inputs_test() {
  assert_matches_reference(
    reference_core.foundation_day - 500,
    reference_core.foundation_day - 1200,
  )
}

pub fn calendar_bidirectional_round_trip_test() {
  let calculation_date =
    gregorian.from_engine_day(reference_core.foundation_day - 1)
  let target_date =
    gregorian.from_engine_day(reference_core.foundation_day + 1199)
  let assert Ok(pastafarian_date) =
    calendar.to_pastafarian(calculation_date, target_date)
  calendar.to_gregorian(calculation_date, pastafarian_date)
  |> should.equal(Ok(target_date))
}

pub fn calendar_rejects_inconsistent_month_day_test() {
  let calculation_date =
    gregorian.from_engine_day(reference_core.foundation_day - 1)
  let target_date =
    gregorian.from_engine_day(reference_core.foundation_day + 1199)
  let assert Ok(valid) = calendar.to_pastafarian(calculation_date, target_date)
  let invalid =
    calendar.PastafarianDate(..valid, day_in_month: valid.day_in_month + 1)
  calendar.to_gregorian(calculation_date, invalid)
  |> should.equal(Error(calendar.InvalidPastafarianDate))
}

pub fn calendar_rejects_invalid_cutlet_index_test() {
  let calculation_date =
    gregorian.from_engine_day(reference_core.foundation_day - 1)
  let target_date =
    gregorian.from_engine_day(reference_core.foundation_day + 1199)
  let assert Ok(valid) = calendar.to_pastafarian(calculation_date, target_date)
  let invalid = calendar.PastafarianDate(..valid, cutlet_index: 0)
  calendar.to_gregorian(calculation_date, invalid)
  |> should.equal(Error(calendar.InvalidPastafarianDate))
}

pub fn calendar_rejects_invalid_month_index_test() {
  let calculation_date =
    gregorian.from_engine_day(reference_core.foundation_day - 1)
  let target_date =
    gregorian.from_engine_day(reference_core.foundation_day + 1199)
  let assert Ok(valid) = calendar.to_pastafarian(calculation_date, target_date)
  let invalid = calendar.PastafarianDate(..valid, month_index: 48)
  calendar.to_gregorian(calculation_date, invalid)
  |> should.equal(Error(calendar.InvalidPastafarianDate))
}

pub fn calendar_rejects_noncanonical_name_test() {
  let calculation_date =
    gregorian.from_engine_day(reference_core.foundation_day - 1)
  let target_date =
    gregorian.from_engine_day(reference_core.foundation_day + 1199)
  let assert Ok(valid) = calendar.to_pastafarian(calculation_date, target_date)
  let invalid = calendar.PastafarianDate(..valid, cutlet_name: "wrong")
  calendar.to_gregorian(calculation_date, invalid)
  |> should.equal(Error(calendar.InvalidPastafarianDate))
}

pub fn calendar_year_cutlet_and_month_boundaries_test() {
  let calculation_day = reference_core.foundation_day
  let #(year, state) =
    reference_calendar.find_target_year(
      calculation_day,
      calculation_day,
      reference_calendar.new_gate_state(),
    )
  let #(structure, _) =
    reference_calendar.build_year_structure(calculation_day, year, state)
  let days =
    list.append(
      [year.open_gate_day + 1, year.close_gate_day],
      list.append(
        cutlet_boundary_days(structure.cutlets),
        month_boundary_days(
          structure.month_weaving,
          year.open_gate_day + 1,
          0,
          [],
        ),
      ),
    )
  let expected =
    list.map(days, fn(day) {
      reference_calendar.calendar_date_from_structure(structure, day)
    })
  let actuals = calendar.calendar_dates(calculation_day, days)
  assert_matches_reference_batch(expected, actuals)
}

pub fn calendar_repeated_calls_are_stable_test() {
  let calculation_day = reference_core.foundation_day + 250
  let target_day = reference_core.foundation_day + 800
  calendar.calendar_date(calculation_day, target_day)
  |> should.equal(calendar.calendar_date(calculation_day, target_day))
}

pub fn calendar_modern_self_date_test() {
  let date = gregorian.GregorianDate(year: 2026, month: 12, day: 1)
  let assert Ok(engine_day) = gregorian.to_engine_day(date)
  let assert Ok(actual) = calendar.to_pastafarian_self(date)
  let expected = reference_calendar.calendar_date(engine_day + 1, engine_day + 1)
  actual.year_number |> should.equal(expected.year_number)
  actual.cutlet_name |> should.equal(expected.cutlet_name)
  actual.day_in_cutlet |> should.equal(expected.day_in_cutlet)
  actual.month_name |> should.equal(expected.month_name)
  actual.day_in_month |> should.equal(expected.day_in_month)
}

// La nombroj estis kontrolitaj per sendependa rekta enumerado de laŭleĝaj movoj.
fn repeated_twos(count: Int) -> List(Int) {
  case count {
    0 -> []
    _ -> [2, ..repeated_twos(count - 1)]
  }
}

pub fn month_weave_suffix_extended_cache_exact_counts_test() {
  month_weave_suffix.count_extensions(0, repeated_twos(11))
  |> should.equal(58_786)
  month_weave_suffix.count_extensions(0, repeated_twos(15))
  |> should.equal(9_694_845)
  month_weave_suffix.count_extensions(0, repeated_twos(20))
  |> should.equal(6_564_120_420)
  month_weave_suffix.count_extensions(0, repeated_twos(47))
  |> should.equal(33_868_773_757_191_046_886_429_490)
  month_weave_suffix.count_extensions(0, [2, 3, 2, 4, 2, 3, 2, 4, 2, 3, 2])
  |> should.equal(11_023_750_373)
  month_weave_suffix.count_extensions(0, [3, 2, 4, 2, 3, 2, 4, 2, 3, 2, 4, 2])
  |> should.equal(1_267_982_553_655)
  month_weave_suffix.count_extensions(0, [4, 3, 2, 5, 2, 3, 4, 2, 5, 2, 3])
  |> should.equal(300_966_268_392_216)
}

pub fn reference_year_5000_bounded_window_matches_full_scan_test() {
  let days = [
    reference_core.foundation_day - 500,
    reference_core.foundation_day,
    reference_core.foundation_day + 500,
  ]
  list.each(days, fn(calculation_day) {
    let initial_state = reference_calendar.new_gate_state()
    let #(bounded, _) =
      reference_calendar.year_5000(calculation_day, initial_state)
    let #(full_scan, _) =
      reference_calendar.year_5000_full_scan_for_test(
        calculation_day,
        initial_state,
      )
    bounded |> should.equal(full_scan)
  })
}
