import gleam/array.{type Array}
import gleam/dict.{type Dict}

// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.
// Enmetu la sekvan pozitivan monaton en la antaŭan vorton:
// ĝia lasta apero devas esti la nova lasta simbolo.
pub opaque type BinomialWeightCache {
  BinomialWeightCache(Dict(Int, Array(Int)))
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

// La tabelo estas komuna al la tuta unranking:
// k -> [C(k,k), C(k+1,k), ..., C(max_total+k,k)].
// Ĝi forigas grandajn dividojn el ĉiu inserta vico kaj el ĉiu prefiksa faktoro.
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
  BinomialWeightCache(build_binomial_rows(remaining, max_total, dict.new()))
}

fn build_binomial_rows(
  remaining: List(Int),
  max_total: Int,
  rows: Dict(Int, Array(Int)),
) -> Dict(Int, Array(Int)) {
  case remaining {
    [] -> rows
    [n, ..rest] -> {
      let prefix_rows = case n > 0 {
        True -> ensure_binomial_row(rows, n - 1, max_total)
        False -> rows
      }
      let next_rows = case n > 1 {
        True -> ensure_binomial_row(prefix_rows, n - 2, max_total)
        False -> prefix_rows
      }
      build_binomial_rows(rest, max_total, next_rows)
    }
  }
}

fn ensure_binomial_row(
  rows: Dict(Int, Array(Int)),
  k: Int,
  max_total: Int,
) -> Dict(Int, Array(Int)) {
  case dict.get(rows, k) {
    Ok(_) -> rows
    Error(_) -> dict.insert(rows, k, build_binomial_row(k, max_total))
  }
}

fn build_binomial_row(k: Int, max_total: Int) -> Array(Int) {
  build_binomial_row_loop(k, 1, max_total, 1, array.from_list([1]))
}

fn build_binomial_row_loop(
  k: Int,
  m: Int,
  max_total: Int,
  previous: Int,
  weights: Array(Int),
) -> Array(Int) {
  case m > max_total {
    True -> weights
    False -> {
      let next = previous * { m + k } / m
      build_binomial_row_loop(
        k,
        m + 1,
        max_total,
        next,
        array.push(weights, next),
      )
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
  count_unopened(unopened, total, [1], rows)
}

fn count_open_prefix(
  remaining: List(Int),
  opened: Int,
  total: Int,
  ways: Int,
  rows: Dict(Int, Array(Int)),
) -> #(Int, Int, List(Int)) {
  case remaining, opened > 0 {
    [], _ -> #(total, ways, [])
    [n, ..rest], True -> {
      let next_ways = case n {
        0 -> ways
        _ -> {
          let assert Ok(weights) = dict.get(rows, n - 1)
          let assert Ok(weight) = array.get(weights, total)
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
  previous: List(Int),
  rows: Dict(Int, Array(Int)),
) -> Int {
  case remaining {
    [] -> sum_counts(previous, 0)
    [0, ..rest] -> count_unopened(rest, total, previous, rows)
    [1, ..rest] -> {
      let row = singleton_row(total + 1, sum_counts(previous, 0), [])
      count_unopened(rest, total + 1, row, rows)
    }
    [n, ..rest] -> {
      let assert Ok(weights) = dict.get(rows, n - 2)
      let row = insertion_row(total, n, 1, previous, 0, weights, [0])
      count_unopened(rest, total + n, row, rows)
    }
  }
}

fn singleton_row(zeros: Int, ways: Int, acc: List(Int)) -> List(Int) {
  case zeros == 0 {
    True -> reverse_counts([ways, ..acc], [])
    False -> singleton_row(zeros - 1, ways, [0, ..acc])
  }
}

fn reverse_counts(items: List(Int), acc: List(Int)) -> List(Int) {
  case items {
    [] -> acc
    [n, ..rest] -> reverse_counts(rest, [n, ..acc])
  }
}

fn insertion_row(
  total: Int,
  copies: Int,
  position: Int,
  previous: List(Int),
  prefix: Int,
  weights: Array(Int),
  acc: List(Int),
) -> List(Int) {
  let #(next_prefix, tail) = case previous {
    [] -> #(prefix, [])
    [n, ..rest] -> #(prefix + n, rest)
  }
  let weight_index = total - position + 1
  let assert Ok(weight) = array.get(weights, weight_index)
  let next_acc = [next_prefix * weight, ..acc]
  case position == total + 1 {
    True -> reverse_counts(next_acc, [])
    False ->
      insertion_row(
        total,
        copies,
        position + 1,
        tail,
        next_prefix,
        weights,
        next_acc,
      )
  }
}
