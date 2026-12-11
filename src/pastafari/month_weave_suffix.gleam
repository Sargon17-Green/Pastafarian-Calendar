import gleam/dict.{type Dict}
import gleam/list

// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.
// Enmetu la sekvan pozitivan monaton en la antaŭan vorton:
// ĝia lasta apero devas esti la nova lasta simbolo.
pub opaque type BinomialWeightCache {
  BinomialWeightCache(
    Dict(#(Int, Int), List(Int)),
    Dict(List(Int), List(Int)),
    Dict(List(Int), Dict(Int, Int)),
  )
}

// Compact representation: leading zeroes are implicit.
type SparseRow {
  SparseRow(
    offset: Int,
    values: List(Int),
    reversed_values: List(Int),
    length: Int,
    scale: Int,
  )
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
  let rows = build_binomial_rows(max_copies, max_total, 0, dict.new())
  let fused_suffix_rows = build_fused_suffix_rows(remaining, max_total)
  let #(fallback, indexed) =
    index_suffix_rows(dict.to_list(fused_suffix_rows), dict.new(), dict.new())
  BinomialWeightCache(rows, fallback, indexed)
}

// Antaŭkalkulu pezvektorojn por la plej longaj sufiksoj kun monataj nombroj pli grandaj ol 1.
// La du-monata kazo estas la bazo; ĉiu antaŭa monato p transformas W per
// W_nova(i) = Σ[j=0..i] C(p-2+j,p-2) * W(p-1+j).
// La ŝovo p-1 devenas de la p-1 novaj pozicioj enmetitaj de tiu monato.
fn build_fused_suffix_rows(
  remaining: List(Int),
  max_total: Int,
) -> Dict(List(Int), List(Int)) {
  let reversed = reverse_counts(remaining, [])
  case reversed {
    [last_count, second_last_count, ..rest] ->
      case last_count > 1 && second_last_count > 1 {
        True -> {
          let suffix = [second_last_count, last_count]
          let suffix_sum = second_last_count + last_count
          let positions = max_total - suffix_sum + 1
          let weights =
            build_two_month_fused_weights(
              second_last_count,
              last_count,
              positions,
            )
          let cache = dict.insert(dict.new(), suffix, weights)
          build_fused_suffix_rows_prepend(
            rest,
            suffix,
            weights,
            suffix_sum,
            max_total,
            2,
            cache,
          )
        }
        False -> dict.new()
      }
    _ -> dict.new()
  }
}

fn build_fused_suffix_rows_prepend(
  reversed_prefix: List(Int),
  suffix: List(Int),
  suffix_weights: List(Int),
  suffix_sum: Int,
  max_total: Int,
  suffix_length: Int,
  cache: Dict(List(Int), List(Int)),
) -> Dict(List(Int), List(Int)) {
  case reversed_prefix {
    [month_count, ..rest] ->
      case month_count > 1 {
        True -> {
          let next_suffix = [month_count, ..suffix]
          let next_sum = suffix_sum + month_count
          let positions = max_total - next_sum + 1
          let next_weights =
            prepend_fused_month(month_count, suffix_weights, positions)
          let next_cache = dict.insert(cache, next_suffix, next_weights)
          build_fused_suffix_rows_prepend(
            rest,
            next_suffix,
            next_weights,
            next_sum,
            max_total,
            suffix_length + 1,
            next_cache,
          )
        }
        False -> cache
      }
    [] -> cache
  }
}

fn build_two_month_fused_weights(
  first_count: Int,
  last_count: Int,
  positions: Int,
) -> List(Int) {
  let initial_weight =
    binomial_loop(first_count + last_count - 2, last_count - 1, 1, 1)
  build_two_month_fused_weights_loop(
    positions,
    first_count - 2,
    first_count,
    last_count,
    initial_weight,
    0,
    [],
  )
}

fn build_two_month_fused_weights_loop(
  positions: Int,
  x: Int,
  first_count: Int,
  last_count: Int,
  weight: Int,
  suffix_weight: Int,
  acc: List(Int),
) -> List(Int) {
  case positions <= 0 {
    True -> reverse_counts(acc, [])
    False -> {
      let next_suffix_weight = suffix_weight + weight
      let next_acc = [next_suffix_weight, ..acc]
      case positions == 1 {
        True -> reverse_counts(next_acc, [])
        False -> {
          let numerator_factor = { x + 1 } * { x + last_count + 1 }
          let denominator_factor = { x - first_count + 3 } * { x + 2 }
          let next_weight = weight * numerator_factor / denominator_factor
          build_two_month_fused_weights_loop(
            positions - 1,
            x + 1,
            first_count,
            last_count,
            next_weight,
            next_suffix_weight,
            next_acc,
          )
        }
      }
    }
  }
}

fn prepend_fused_month(
  month_count: Int,
  suffix_weights: List(Int),
  positions: Int,
) -> List(Int) {
  let shifted_weights = drop_counts(suffix_weights, month_count - 1)
  prepend_fused_month_loop(month_count, 0, 1, 0, shifted_weights, positions, [])
}

fn prepend_fused_month_loop(
  month_count: Int,
  index: Int,
  binomial_weight: Int,
  suffix_weight: Int,
  suffix_weights: List(Int),
  positions: Int,
  acc: List(Int),
) -> List(Int) {
  case positions <= 0 {
    True -> reverse_counts(acc, [])
    False ->
      case suffix_weights {
        [] -> reverse_counts(acc, [])
        [weight, ..rest] -> {
          let next_suffix_weight = suffix_weight + binomial_weight * weight
          let next_acc = [next_suffix_weight, ..acc]
          case positions == 1 {
            True -> reverse_counts(next_acc, [])
            False -> {
              let numerator_factor = month_count - 1 + index
              let denominator_factor = index + 1
              let next_binomial_weight =
                binomial_weight * numerator_factor / denominator_factor
              prepend_fused_month_loop(
                month_count,
                index + 1,
                next_binomial_weight,
                next_suffix_weight,
                rest,
                positions - 1,
                next_acc,
              )
            }
          }
        }
      }
  }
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
  let BinomialWeightCache(rows, _, _) = weight_cache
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
  let BinomialWeightCache(rows, fused_suffix_rows, indexed) = weight_cache
  let found = case dict.get(indexed, unopened) {
    Ok(row) -> dict.get(row, total)
    Error(_) -> Error(Nil)
  }
  case found {
    Ok(value) -> value
    Error(_) ->
      count_unopened(
        unopened,
        total,
        SparseRow(0, [1], [1], 1, 1),
        rows,
        fused_suffix_rows,
      )
  }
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
  fused_suffix_rows: Dict(List(Int), List(Int)),
) -> Int {
  let SparseRow(offset, values, reversed_values, length, scale) = previous
  case dict.get(fused_suffix_rows, remaining) {
    Ok(fused_weights) ->
      scale
      * fused_final_rows_with_weights(
        values,
        reversed_values,
        length,
        total,
        offset,
        fused_weights,
      )
    Error(_) ->
      case remaining {
        [] -> scale * sum_counts(values, 0)
        [0, ..rest] ->
          count_unopened(rest, total, previous, rows, fused_suffix_rows)
        [1] -> scale * sum_counts(values, 0)
        [n] -> {
          let assert Ok(weights) = dict.get(rows, #(n - 1, total))
          scale * final_weighted_sum(values, drop_counts(weights, offset), 0)
        }
        [n, m] if n > 1 && m > 0 -> {
          scale
          * fused_final_rows(
            values,
            reversed_values,
            length,
            total,
            offset,
            n,
            m,
          )
        }
        [1, ..rest] -> {
          // La komuna skalo restas ekster la distribuo; la unuopa vico fariĝas [1].
          let ways = sum_counts(values, 0)
          count_unopened(
            rest,
            total + 1,
            SparseRow(total + 1, [1], [1], 1, scale * ways),
            rows,
            fused_suffix_rows,
          )
        }
        [n, ..rest] -> {
          let assert Ok(weights) = dict.get(rows, #(n - 2, total))
          let weights_tail = drop_counts(weights, offset)
          let row = case values {
            [1] -> {
              let #(next_reversed, next_length) =
                reverse_counts_with_length(weights_tail, [], 0)
              SparseRow(
                offset + 1,
                weights_tail,
                next_reversed,
                next_length,
                scale,
              )
            }
            _ -> {
              let #(next_values, next_reversed, next_length) =
                insertion_row(values, 0, weights_tail, [], 0)
              SparseRow(
                offset + 1,
                next_values,
                next_reversed,
                next_length,
                scale,
              )
            }
          }
          count_unopened(rest, total + n, row, rows, fused_suffix_rows)
        }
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
  length: Int,
) -> #(List(Int), List(Int), Int) {
  case previous, weights {
    [], [weight, ..rest_weights] ->
      insertion_row_empty(
        prefix,
        rest_weights,
        [prefix * weight, ..acc],
        length + 1,
      )
    [n, ..rest], [weight, ..rest_weights] -> {
      let next_prefix = prefix + n
      insertion_row(
        rest,
        next_prefix,
        rest_weights,
        [next_prefix * weight, ..acc],
        length + 1,
      )
    }
    _, [] -> #(reverse_counts(acc, []), acc, length)
  }
}

fn insertion_row_empty(
  prefix: Int,
  weights: List(Int),
  acc: List(Int),
  length: Int,
) -> #(List(Int), List(Int), Int) {
  case weights {
    [] -> #(reverse_counts(acc, []), acc, length)
    [weight, ..rest_weights] ->
      insertion_row_empty(
        prefix,
        rest_weights,
        [prefix * weight, ..acc],
        length + 1,
      )
  }
}

fn reverse_counts_with_length(
  items: List(Int),
  acc: List(Int),
  length: Int,
) -> #(List(Int), Int) {
  case items {
    [] -> #(acc, length)
    [n, ..rest] -> reverse_counts_with_length(rest, [n, ..acc], length + 1)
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
// Sumigo per partoj:
// Σ_i (Σ_{j≤i} v_j)w_i = Σ_j v_j(Σ_{i≥j}w_i).
// Ĉi tie w_i = C(x,n-2)C(x+m,m-1); la inversa vico de w
// estas generata per malgrandaj entjeraj faktoroj, sen du grandaj multiplikoj.
fn reverse_prefix_counts(
  items: List(Int),
  remaining: Int,
  acc: List(Int),
) -> List(Int) {
  case remaining <= 0 {
    True -> acc
    False ->
      case items {
        [] -> acc
        [n, ..rest] -> reverse_prefix_counts(rest, remaining - 1, [n, ..acc])
      }
  }
}

fn fused_final_rows_with_weights(
  previous: List(Int),
  previous_reversed: List(Int),
  previous_length: Int,
  total: Int,
  offset: Int,
  suffix_weights: List(Int),
) -> Int {
  let positions = total + 1 - offset
  case positions <= 0 {
    True -> 0
    False ->
      case previous_length == 0 {
        True -> 0
        False -> {
          let #(values_reversed, values_length) = case
            previous_length <= positions
          {
            True -> #(previous_reversed, previous_length)
            False -> #(
              reverse_prefix_counts(previous, positions, []),
              positions,
            )
          }
          let weights_tail =
            drop_counts(suffix_weights, positions - values_length)
          fused_final_rows_weighted_loop(values_reversed, weights_tail, 0)
        }
      }
  }
}

fn fused_final_rows_weighted_loop(
  previous_reversed: List(Int),
  weights: List(Int),
  acc: Int,
) -> Int {
  case previous_reversed, weights {
    [value, ..rest_values], [weight, ..rest_weights] ->
      fused_final_rows_weighted_loop(
        rest_values,
        rest_weights,
        acc + value * weight,
      )
    _, _ -> acc
  }
}

fn fused_final_rows(
  previous: List(Int),
  previous_reversed: List(Int),
  previous_length: Int,
  total: Int,
  offset: Int,
  first_count: Int,
  last_count: Int,
) -> Int {
  let positions = total + 1 - offset
  case positions <= 0 {
    True -> 0
    False ->
      case previous_length == 0 {
        True -> 0
        False -> {
          let #(values_reversed, values_length) = case
            previous_length <= positions
          {
            True -> #(previous_reversed, previous_length)
            False -> #(
              reverse_prefix_counts(previous, positions, []),
              positions,
            )
          }
          let initial_weight =
            binomial_loop(first_count + last_count - 2, last_count - 1, 1, 1)
          fused_final_rows_loop(
            positions,
            first_count - 2,
            first_count,
            last_count,
            initial_weight,
            0,
            values_reversed,
            positions - values_length,
            0,
          )
        }
      }
  }
}

fn fused_final_rows_loop(
  positions: Int,
  x: Int,
  first_count: Int,
  last_count: Int,
  weight: Int,
  suffix_weight: Int,
  previous_reversed: List(Int),
  skip: Int,
  acc: Int,
) -> Int {
  case positions <= 0 {
    True -> acc
    False -> {
      let next_suffix_weight = suffix_weight + weight
      let #(next_previous, next_skip, next_acc) = case skip > 0 {
        True -> #(previous_reversed, skip - 1, acc)
        False ->
          case previous_reversed {
            [] -> #([], 0, acc)
            [value, ..rest] -> #(rest, 0, acc + value * next_suffix_weight)
          }
      }
      case positions == 1 {
        True -> next_acc
        False -> {
          // Kunigu la du binomajn proporciojn en unu precizan dividon.
          let numerator_factor = { x + 1 } * { x + last_count + 1 }
          let denominator_factor = { x - first_count + 3 } * { x + 2 }
          let next_weight = weight * numerator_factor / denominator_factor
          fused_final_rows_loop(
            positions - 1,
            x + 1,
            first_count,
            last_count,
            next_weight,
            next_suffix_weight,
            next_previous,
            next_skip,
            next_acc,
          )
        }
      }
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

// La rezerva konservas la malnovan listan reprezenton por sufiksoj ĝis 20;
// la dua mapo ebligas rektan serĉon laŭ la jam malfermita sumo.
fn index_suffix_rows(
  rows: List(#(List(Int), List(Int))),
  fallback: Dict(List(Int), List(Int)),
  indexed: Dict(List(Int), Dict(Int, Int)),
) -> #(Dict(List(Int), List(Int)), Dict(List(Int), Dict(Int, Int))) {
  case rows {
    [] -> #(fallback, indexed)
    [#(suffix, weights), ..rest] -> {
      let next_fallback = case list.length(suffix) <= 20 {
        True -> dict.insert(fallback, suffix, weights)
        False -> fallback
      }
      let next_indexed =
        dict.insert(indexed, suffix, index_weights(weights, 0, dict.new()))
      index_suffix_rows(rest, next_fallback, next_indexed)
    }
  }
}

fn index_weights(
  weights: List(Int),
  i: Int,
  acc: Dict(Int, Int),
) -> Dict(Int, Int) {
  case weights {
    [] -> acc
    [weight, ..rest] -> index_weights(rest, i + 1, dict.insert(acc, i, weight))
  }
}
