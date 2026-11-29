// Stadio 50: sendependa orakolo per rekta fenestra kaj indikila para enumerado.
import gleam/list
import gleeunit/should
import pastafari/bootstrap
import pastafari/discovery_19_interval_value
import pastafari/discovery_21_gate_batch
import pastafari/discovery_27_sum_bands
import pastafari/discovery_43_conditional_concordant_coverage as coverage
import pastafari/discovery_44_conditional_discordant_direction as direction
import pastafari/discovery_45_signed_discordant_balance as previous_score
import pastafari/discovery_46_signed_concordant_balance as score

fn band(lower: Int, upper: Int) -> discovery_27_sum_bands.SumBand {
  discovery_27_sum_bands.SumBand(lower: lower, upper: upper)
}

fn value_at(values: List(Int), index: Int) -> Int {
  let assert [value, ..] = list.drop(values, index)
  value
}

fn sum_index_range(values: List(Int), current: Int, end: Int) -> Int {
  case current >= end {
    True -> 0
    False ->
      value_at(values, current) + sum_index_range(values, current + 1, end)
  }
}

fn collect_indexed_windows(
  gaps: List(Int),
  start: Int,
  end: Int,
  size: Int,
  reversed: List(Int),
) -> List(Int) {
  case start >= size {
    True -> list.reverse(reversed)
    False ->
      case end > size {
        True ->
          collect_indexed_windows(gaps, start + 1, start + 2, size, reversed)
        False ->
          collect_indexed_windows(gaps, start, end + 1, size, [
            sum_index_range(gaps, start, end),
            ..reversed
          ])
      }
  }
}

fn indexed_windows(gaps: List(Int)) -> List(Int) {
  collect_indexed_windows(gaps, 0, 1, list.length(gaps), [])
}

fn member(bands: List(discovery_27_sum_bands.SumBand), value: Int) -> Bool {
  list.any(bands, fn(item) { item.lower <= value && value <= item.upper })
}

fn minimum_denominator(
  numerator: Int,
  denominator: Int,
  candidate: Int,
) -> Int {
  case numerator * candidate % denominator == 0 {
    True -> candidate
    False -> minimum_denominator(numerator, denominator, candidate + 1)
  }
}

fn fraction(numerator: Int, denominator: Int) -> #(Int, Int) {
  case denominator == 0 {
    True -> #(1, 1)
    False -> {
      let q = minimum_denominator(numerator, denominator, 1)
      #(numerator * q / denominator, q)
    }
  }
}

fn gaps(context: bootstrap.MonsterContext, ids: List(Int)) -> List(Int) {
  let assert Ok(samples) =
    discovery_21_gate_batch.dispatch_discovery_21(context, ids)
  list.map(samples, fn(sample) { sample.gap })
}

fn indicators(
  windows: List(Int),
  own: List(discovery_27_sum_bands.SumBand),
  other: List(discovery_27_sum_bands.SumBand),
) -> List(Bool) {
  let selected = list.filter(windows, fn(value) { member(own, value) })
  case selected {
    [] -> [True]
    _ -> list.map(selected, fn(value) { member(other, value) })
  }
}

fn pair_count(
  left: List(Bool),
  right: List(Bool),
  predicate: fn(Bool, Bool) -> Bool,
) -> Int {
  list.fold(left, 0, fn(acc, a) {
    list.fold(right, acc, fn(inner, b) {
      case predicate(a, b) {
        True -> inner + 1
        False -> inner
      }
    })
  })
}

fn verify(
  ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> #(Int, Int, Int, score.ConcordantBalanceScore) {
  let context = bootstrap.new_context(11, 21)
  let windows = indexed_windows(gaps(context, ids))
  let left_count =
    list.length(list.filter(windows, fn(value) { member(left_bands, value) }))
  let right_count =
    list.length(list.filter(windows, fn(value) { member(right_bands, value) }))
  let intersection =
    list.length(
      list.filter(windows, fn(value) {
        member(left_bands, value) && member(right_bands, value)
      }),
    )
  let left_indicators = indicators(windows, left_bands, right_bands)
  let right_indicators = indicators(windows, right_bands, left_bands)

  // Every count below is obtained by explicit nested enumeration of the
  // complete Cartesian product, never by the production cardinality formula.
  let total_pairs =
    pair_count(left_indicators, right_indicators, fn(_, _) { True })
  let tt = pair_count(left_indicators, right_indicators, fn(a, b) { a && b })
  let ff = pair_count(left_indicators, right_indicators, fn(a, b) { !a && !b })
  let forward =
    pair_count(left_indicators, right_indicators, fn(a, b) { a && !b })
  let backward =
    pair_count(left_indicators, right_indicators, fn(a, b) { !a && b })
  let concordant = tt + ff
  let discordant = forward + backward
  let signed_sum = tt - ff
  concordant + discordant |> should.equal(total_pairs)

  let expected_score = case concordant == 0 {
    True -> score.NoConcordantPairs
    False -> {
      let #(n, d) = fraction(signed_sum, concordant)
      score.Fraction(numerator: n, denominator: d)
    }
  }
  let expected_previous = case discordant == 0 {
    True -> previous_score.NoDiscordantPairs
    False -> {
      let #(n, d) = fraction(forward - backward, discordant)
      previous_score.Fraction(numerator: n, denominator: d)
    }
  }
  let expected_direction = case discordant == 0 {
    True -> direction.NoDiscordantPairs
    False -> {
      let #(n, d) = fraction(forward, discordant)
      direction.Fraction(n, d)
    }
  }
  let expected_concordance = case concordant == 0 {
    True -> coverage.NoConcordantPairs
    False -> {
      let #(n, d) = fraction(tt, concordant)
      coverage.Fraction(n, d)
    }
  }

  let assert Ok(result) =
    score.dispatch_discovery_46(context, ids, left_bands, right_bands)
  result.score |> should.equal(expected_score)
  result.previous.score |> should.equal(expected_previous)
  result.previous.previous.score |> should.equal(expected_direction)

  let stage43 = result.previous.previous.previous
  let mixed = stage43.previous
  let deficit = mixed.previous
  let joint = deficit.previous
  let asymmetry = joint.previous
  let mean = asymmetry.previous
  let signed = mean.previous
  let directional = signed.previous
  let base = directional.previous

  #(base.left_windows, base.right_windows, base.intersection_windows)
  |> should.equal(#(left_count, right_count, intersection))
  base.total_windows |> should.equal(list.length(windows))
  base.combined_windows
  |> should.equal(left_count + right_count - intersection)

  #(directional.left_coverage_numerator, directional.left_coverage_denominator)
  |> should.equal(fraction(intersection, left_count))
  #(
    directional.right_coverage_numerator,
    directional.right_coverage_denominator,
  )
  |> should.equal(fraction(intersection, right_count))
  #(
    joint.joint_coverage_numerator,
    joint.joint_coverage_denominator,
  )
  |> should.equal(fraction(tt, total_pairs))
  #(
    deficit.joint_deficit_numerator,
    deficit.joint_deficit_denominator,
  )
  |> should.equal(fraction(ff, total_pairs))
  #(
    mixed.mixed_coverage_numerator,
    mixed.mixed_coverage_denominator,
  )
  |> should.equal(fraction(discordant, total_pairs))
  stage43.score |> should.equal(expected_concordance)

  case result.score {
    score.NoConcordantPairs ->
      concordant |> should.equal(0)
    score.Fraction(n, d) -> {
      { d > 0 && n >= 0 - d && n <= d } |> should.equal(True)
      d |> should.equal(minimum_denominator(signed_sum, concordant, 1))
      n * concordant |> should.equal(signed_sum * d)
      case stage43.score {
        coverage.NoConcordantPairs ->
          panic as "Difinita ekvilibro sen konkordaj paroj"
        coverage.Fraction(sn, sd) ->
          n * sd |> should.equal({ 2 * sn - sd } * d)
      }
    }
  }
  #(left_count, right_count, intersection, result.score)
}

fn wide(power: Int, value: Int) -> Int {
  case power == 0 {
    True -> value
    False -> wide(power - 1, value * 10)
  }
}

fn all_unique(values: List(Int)) -> Bool {
  case values {
    [] -> True
    [value, ..rest] ->
      !list.any(rest, fn(other) { other == value }) && all_unique(rest)
  }
}

fn find_unique_fixture(candidates: List(List(Int))) -> #(List(Int), List(Int)) {
  case candidates {
    [] -> panic as "Neniu unika fenestra aro trovita por la ekvilibra fiksaĵo"
    [ids, ..rest] -> {
      let windows = indexed_windows(gaps(bootstrap.new_context(11, 21), ids))
      case all_unique(windows) {
        True -> #(ids, windows)
        False -> find_unique_fixture(rest)
      }
    }
  }
}

fn singleton_bands(values: List(Int)) -> List(discovery_27_sum_bands.SumBand) {
  list.map(values, fn(value) { band(value, value) })
}

pub fn discovery_46_both_empty_test() {
  verify([], [], [])
  |> should.equal(#(0, 0, 0, score.Fraction(1, 1)))
}

pub fn discovery_46_left_empty_test() {
  verify([2], [], [band(0, 1000)])
  |> should.equal(#(0, 1, 0, score.NoConcordantPairs))
}

pub fn discovery_46_right_empty_test() {
  verify([2], [band(0, 1000)], [])
  |> should.equal(#(1, 0, 0, score.NoConcordantPairs))
}

pub fn discovery_46_disjoint_nonempty_test() {
  let assert [gap, _, _] = gaps(bootstrap.new_context(11, 21), [2, 2, 2])
  verify([2, 2, 2], [band(gap, gap)], [band(2 * gap, 3 * gap)])
  |> should.equal(#(3, 3, 0, score.Fraction(0 - 1, 1)))
}

pub fn discovery_46_equal_nonempty_test() {
  let limit = wide(70, 1)
  verify([4, 2, 5, 1], [band(0 - limit, limit)], [band(0 - limit, limit)])
  |> should.equal(#(10, 10, 10, score.Fraction(1, 1)))
}

pub fn discovery_46_left_subset_test() {
  let assert [gap, _, _, _] = gaps(bootstrap.new_context(11, 21), [3, 3, 3, 3])
  verify([3, 3, 3, 3], [band(2 * gap, 2 * gap)], [band(gap, 2 * gap)])
  |> should.equal(#(3, 7, 3, score.Fraction(1, 1)))
}

pub fn discovery_46_right_subset_test() {
  let assert [gap, _, _, _] = gaps(bootstrap.new_context(11, 21), [3, 3, 3, 3])
  verify([3, 3, 3, 3], [band(gap, 2 * gap)], [band(2 * gap, 2 * gap)])
  |> should.equal(#(7, 3, 3, score.Fraction(1, 1)))
}

pub fn discovery_46_partial_overlap_test() {
  let assert [gap, _, _] = gaps(bootstrap.new_context(11, 21), [2, 2, 2])
  verify([2, 2, 2], [band(gap, 2 * gap)], [band(2 * gap, 3 * gap)])
  |> should.equal(#(5, 3, 2, score.Fraction(1, 7)))
}

pub fn discovery_46_asymmetric_and_balanced_overlap_test() {
  let assert [gap, _, _, _] = gaps(bootstrap.new_context(11, 21), [4, 4, 4, 4])
  verify([4, 4, 4, 4], [band(gap, 2 * gap)], [band(2 * gap, 3 * gap)])
  |> should.equal(#(7, 5, 3, score.Fraction(1, 17)))

  let #(ids, windows) =
    find_unique_fixture([
      [1, 2, 3, 4],
      [1, 2, 5, 6],
      [2, 3, 4, 5],
      [3, 4, 5, 6],
      [1, 3, 4, 6],
      [1, 2, 4, 6],
      [1, 2, 3, 5],
      [2, 3, 5, 6],
      [1, 3, 5, 6],
      [1, 4, 5, 6],
      [2, 4, 5, 6],
      [1, 2, 3, 6],
      [1, 3, 4, 5],
      [2, 3, 4, 6],
      [1, 2, 4, 5],
    ])
  let left_values = list.take(windows, 5)
  let right_values = [
    value_at(windows, 0),
    value_at(windows, 1),
    value_at(windows, 5),
    value_at(windows, 6),
    value_at(windows, 7),
  ]
  verify(ids, singleton_bands(left_values), singleton_bands(right_values))
  |> should.equal(#(5, 5, 2, score.Fraction(0 - 5, 13)))
}

pub fn discovery_46_repeated_ids_duplicate_bands_test() {
  let assert [gap, _, _, _] = gaps(bootstrap.new_context(11, 21), [4, 4, 4, 4])
  verify(
    [4, 4, 4, 4],
    [band(gap, 2 * gap), band(gap, 2 * gap)],
    [band(2 * gap, 3 * gap), band(2 * gap, 3 * gap)],
  )
  |> should.equal(#(7, 5, 3, score.Fraction(1, 17)))
}

pub fn discovery_46_wide_inverted_and_error_priority_test() {
  let limit = wide(70, 1)
  let left = [
    band(0 - limit, -1),
    band(0, 100),
    band(101, 2000),
    band(3, 2),
  ]
  let right = [band(0 - limit, limit), band(limit, limit)]
  let _ = verify([3, 5, 2, 4], left, right)

  let context = bootstrap.new_context(11, 21)
  score.dispatch_discovery_46(context, [7], [], [])
  |> should.equal(Error(discovery_19_interval_value.InvalidBowlId))

  let invalid = bootstrap.MonsterContext(..context, retry_budget: -1)
  score.dispatch_discovery_46(invalid, [7], [], [])
  |> should.equal(
    Error(discovery_19_interval_value.InvalidContext(
      bootstrap.InvalidRetryBudget,
    )),
  )
  score.dispatch_discovery_46(invalid, [], [], [])
  |> should.equal(
    Error(discovery_19_interval_value.InvalidContext(
      bootstrap.InvalidRetryBudget,
    )),
  )
}

pub fn discovery_46_deterministic_matrix_test() {
  let ids = [6, 2, 6, 3, 5, 1, 4, 4, 2, 6, 1, 5]
  let families = [
    [],
    [band(42, 963)],
    [band(500, 3000)],
    [band(0, 20_000)],
    [band(100, 99), band(800, 900)],
  ]
  list.each([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], fn(size) {
    let selected = list.take(ids, size)
    list.each(families, fn(left) {
      let #(_, _, _, diagonal) = verify(selected, left, left)
      diagonal |> should.equal(score.Fraction(1, 1))
      list.each(families, fn(right) {
        let #(left_count, right_count, _, balance) =
          verify(selected, left, right)
        let #(reverse_left, reverse_right, _, reverse_balance) =
          verify(selected, right, left)
        reverse_left |> should.equal(right_count)
        reverse_right |> should.equal(left_count)
        balance |> should.equal(reverse_balance)
      })
    })
  })
}
