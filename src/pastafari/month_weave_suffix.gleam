import gleam/dict.{type Dict}

// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.
// Enmetu la sekvan pozitivan monaton en la antaŭan vorton:
// ĝia lasta apero devas esti la nova lasta simbolo.
pub opaque type BinomialWeightCache {
  BinomialWeightCache(Dict(#(Int, Int), List(Int)))
}

// Compact representation: leading zeroes are implicit.
type SparseRow {
  SparseRow(offset: Int, values: List(Int))
}

pub fn count(remaining: List(Int)) -> Int {
  count_loop(remaining, 0, 1)
}

fn count_loop(remaining: List(Int), total: Int, acc: Int) -> Int {
  case remaining {
    [] -> acc
    [0, ..rest] -> count_loop(rest, total, acc)
    [n, ..rest] -> {
      let next_total = total + n
      let ways = binomial_loop(next_total - 1, n - 1, 1, 1)
      count_loop(rest, next_total, acc * ways)
    }
  }
}

fn binomial_loop(n: Int, k: Int, i: Int, acc: Int) -> Int {
  case i > k {
    True -> acc
    False -> binomial_loop(n, k, i + 1, acc * { n - i + 1 } / i)
  }
}

// La tabelo konservas por ĉiu #(k,total) la vicon
// [C(total+k,k), C(total-1+k,k), ..., C(k,k)].
// Ĉiu nova vico kunhavas sian vostan liston kun la antaŭa.
pub fn build_binomial_weight_cache(
  remaining: List(Int),
) -> BinomialWeightCache {
  let max_total = sum_counts(remaining, 0)
  build_binomial_weight_cache_for(remaining, max_total)
}

fn build_binomial_weight_cache_for(
  remaining: List(Int),
  max_total: Int,
) -> BinomialWeightCache {
  let max_copies = max_count_in(remaining, 0)
  BinomialWeightCache(build_binomial_rows(max_copies, max_total, 0, dict.new()))
}

fn max_count_in(items: List(Int), current: Int) -> Int {
  case items {
    [] -> current
    [n, ..rest] -> {
      let next = case n > current {
        True -> n
        False -> current
      }
      max_count_in(rest, next)
    }
  }
}

fn build_binomial_rows(
  max_copies: Int,
  max_total: Int,
  k: Int,
  rows: Dict(#(Int, Int), List(Int)),
) -> Dict(#(Int, Int), List(Int)) {
  case k >= max_copies {
    True -> rows
    False -> {
      let next_rows = build_binomial_rows_for_k(k, max_total, 0, [1], rows)
      build_binomial_rows(max_copies, max_total, k + 1, next_rows)
    }
  }
}

fn build_binomial_rows_for_k(
  k: Int,
  max_total: Int,
  total: Int,
  previous: List(Int),
  rows: Dict(#(Int, Int), List(Int)),
) -> Dict(#(Int, Int), List(Int)) {
  case total > max_total {
    True -> rows
    False -> {
      let row = case total {
        0 -> [1]
        _ -> {
          let assert [previous_head, ..] = previous
          [previous_head * { total + k } / total, ..previous]
        }
      }
      let next_rows = dict.insert(rows, #(k, total), row)
      build_binomial_rows_for_k(k, max_total, total + 1, row, next_rows)
    }
  }
}

// Por atingebla stato, la pozitivaj jam malfermitaj monatoj estas prefikso.
// La unua apero de ĉiu ankoraŭ nemalfermita monato devas esti ordigita.
// Enmetante pli grandan simbolon, ĝia lasta apero estas la nova lasta.
// La distribuo konservas la pozicion de la unua apero de la lasta
// nemalfermita simbolo (pozicio 0 estas la virtuala komenca stato).
pub fn count_partial(remaining: List(Int), opened: Int) -> Int {
  let weight_cache = build_binomial_weight_cache(remaining)
  let #(total, ways, unopened) =
    open_prefix_factor_with_cache(remaining, opened, weight_cache)
  ways * count_extensions_with_cache(total, unopened, weight_cache)
}

pub fn open_prefix_factor(
  remaining: List(Int),
  opened: Int,
) -> #(Int, Int, List(Int)) {
  let weight_cache = build_binomial_weight_cache(remaining)
  open_prefix_factor_with_cache(remaining, opened, weight_cache)
}

pub fn open_prefix_factor_with_cache(
  remaining: List(Int),
  opened: Int,
  weight_cache: BinomialWeightCache,
) -> #(Int, Int, List(Int)) {
  let BinomialWeightCache(rows) = weight_cache
  count_open_prefix(remaining, opened, 0, 1, rows)
}

pub fn count_extensions(total: Int, unopened: List(Int)) -> Int {
  let max_total = total + sum_counts(unopened, 0)
  let weight_cache = build_binomial_weight_cache_for(unopened, max_total)
  count_extensions_with_cache(total, unopened, weight_cache)
}

pub fn count_extensions_with_cache(
  total: Int,
  unopened: List(Int),
  weight_cache: BinomialWeightCache,
) -> Int {
  let BinomialWeightCache(rows) = weight_cache
  count_unopened(unopened, total, SparseRow(0, [1]), rows)
}

fn count_open_prefix(
  remaining: List(Int),
  opened: Int,
  total: Int,
  ways: Int,
  rows: Dict(#(Int, Int), List(Int)),
) -> #(Int, Int, List(Int)) {
  case remaining, opened > 0 {
    [], _ -> #(total, ways, [])
    [n, ..rest], True -> {
      let next_ways = case n {
        0 -> ways
        _ -> {
          let assert Ok(weights) = dict.get(rows, #(n - 1, total))
          let assert [weight, ..] = weights
          ways * weight
        }
      }
      count_open_prefix(rest, opened - 1, total + n, next_ways, rows)
    }
    _, False -> #(total, ways, remaining)
  }
}

fn sum_counts(items: List(Int), acc: Int) -> Int {
  case items {
    [] -> acc
    [n, ..rest] -> sum_counts(rest, acc + n)
  }
}

fn count_unopened(
  remaining: List(Int),
  total: Int,
  previous: SparseRow,
  rows: Dict(#(Int, Int), List(Int)),
) -> Int {
  let SparseRow(offset, values) = previous
  case remaining {
    [] -> sum_counts(values, 0)
    [0, ..rest] -> count_unopened(rest, total, previous, rows)
    [1] -> sum_counts(values, 0)
    [n] -> {
      let assert Ok(weights) = dict.get(rows, #(n - 1, total))
      final_weighted_sum(values, drop_counts(weights, offset), 0)
    }
    [n, m] if n > 1 && m > 0 -> {
      let assert Ok(first_weights) = dict.get(rows, #(n - 2, total))
      let assert Ok(last_weights) = dict.get(rows, #(m - 1, total + n))
      fused_final_rows(
        values,
        0,
        drop_counts(first_weights, offset),
        drop_counts(last_weights, offset + 1),
        0,
      )
    }
    [1, ..rest] -> {
      let ways = sum_counts(values, 0)
      count_unopened(rest, total + 1, SparseRow(total + 1, [ways]), rows)
    }
    [n, ..rest] -> {
      let assert Ok(weights) = dict.get(rows, #(n - 2, total))
      let row = case offset == 0 && { values == [1] } {
        True -> SparseRow(1, weights)
        False -> {
          let weights_tail = drop_counts(weights, offset)
          let next_values = insertion_row(values, 0, weights_tail, [])
          SparseRow(offset + 1, next_values)
        }
      }
      count_unopened(rest, total + n, row, rows)
    }
  }
}

fn drop_counts(items: List(Int), amount: Int) -> List(Int) {
  case amount == 0 {
    True -> items
    False ->
      case items {
        [] -> []
        [_, ..rest] -> drop_counts(rest, amount - 1)
      }
  }
}

fn insertion_row(
  previous: List(Int),
  prefix: Int,
  weights: List(Int),
  acc: List(Int),
) -> List(Int) {
  case previous, weights {
    [], [weight, ..rest_weights] ->
      insertion_row_empty(prefix, rest_weights, [prefix * weight, ..acc])
    [n, ..rest], [weight, ..rest_weights] -> {
      let next_prefix = prefix + n
      insertion_row(rest, next_prefix, rest_weights, [
        next_prefix * weight,
        ..acc
      ])
    }
    _, [] -> reverse_counts(acc, [])
  }
}

fn insertion_row_empty(
  prefix: Int,
  weights: List(Int),
  acc: List(Int),
) -> List(Int) {
  case weights {
    [] -> reverse_counts(acc, [])
    [weight, ..rest_weights] ->
      insertion_row_empty(prefix, rest_weights, [prefix * weight, ..acc])
  }
}

fn reverse_counts(items: List(Int), acc: List(Int)) -> List(Int) {
  case items {
    [] -> acc
    [n, ..rest] -> reverse_counts(rest, [n, ..acc])
  }
}

// Kunfandu la antaŭlastan enmetan vicon kun la fina pezita sumo.
// La du binomaj pezoj multobliĝas antaŭ la granda prefiksa maso.
fn fused_final_rows(
  previous: List(Int),
  prefix: Int,
  first_weights: List(Int),
  last_weights: List(Int),
  acc: Int,
) -> Int {
  case first_weights {
    [] -> acc
    [first, ..first_rest] -> {
      let assert [last, ..last_rest] = last_weights
      let #(next_prefix, rest) = case previous {
        [] -> #(prefix, [])
        [n, ..tail] -> #(prefix + n, tail)
      }
      fused_final_rows(
        rest,
        next_prefix,
        first_rest,
        last_rest,
        acc + next_prefix * { first * last },
      )
    }
  }
}

fn final_weighted_sum(
  previous: List(Int),
  weights: List(Int),
  acc: Int,
) -> Int {
  case previous {
    [] -> acc
    [n, ..rest] -> {
      let assert [weight, ..rest_weights] = weights
      final_weighted_sum(rest, rest_weights, acc + n * weight)
    }
  }
}
