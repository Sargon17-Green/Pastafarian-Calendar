import gleam/list
import gleeunit/should
import reference/core.{
  type AnswerStream, type Grind, type SauceResult, type Stone, type WorkCounts,
}

fn at1_six(items: List(a), index: Int) -> a {
  case items {
    [first, second, third, fourth, fifth, sixth] ->
      case index {
        1 -> first
        2 -> second
        3 -> third
        4 -> fourth
        5 -> fifth
        6 -> sixth
        _ -> panic as "Indekso ekster ses-elementa listo"
      }
    _ -> panic as "Atendita listo kun ses elementoj"
  }
}

fn at1_seven(items: List(a), index: Int) -> a {
  case items {
    [first, second, third, fourth, fifth, sixth, seventh] ->
      case index {
        1 -> first
        2 -> second
        3 -> third
        4 -> fourth
        5 -> fifth
        6 -> sixth
        7 -> seventh
        _ -> panic as "Indekso ekster sep-elementa listo"
      }
    _ -> panic as "Atendita listo kun sep elementoj"
  }
}

fn position_of_six(items: List(Int), wanted: Int) -> Int {
  case items {
    [first, second, third, fourth, fifth, sixth] ->
      case first == wanted {
        True -> 1
        False ->
          case second == wanted {
            True -> 2
            False ->
              case third == wanted {
                True -> 3
                False ->
                  case fourth == wanted {
                    True -> 4
                    False ->
                      case fifth == wanted {
                        True -> 5
                        False ->
                          case sixth == wanted {
                            True -> 6
                            False ->
                              panic as "Valoro ne trovita en ses-elementa listo"
                          }
                      }
                  }
              }
          }
      }
    _ -> panic as "Atendita listo kun ses elementoj"
  }
}

fn shift_prior_window(window: List(Int), value: Int) -> List(Int) {
  case window {
    [first, second, third, fourth, fifth, sixth, _] -> [
      value,
      first,
      second,
      third,
      fourth,
      fifth,
      sixth,
    ]
    _ -> panic as "Atendita antaŭa fenestro kun sep elementoj"
  }
}

fn hidden_coefficients() -> List(#(Int, Int, Int, Int)) {
  [
    #(3, 4, 6, 8),
    #(5, 7, 10, 12),
    #(7, 10, 14, 16),
    #(9, 13, 18, 20),
    #(11, 16, 22, 24),
    #(13, 19, 26, 28),
    #(15, 22, 30, 32),
  ]
}

fn hidden_grind_stone() -> List(Int) {
  [1, 2, 3, 4, 5, 1, 2]
}

fn visible_grinds() -> List(Grind) {
  [
    core.Grind(a: 3, b: 5, c: 7, d: 11, kind: 1),
    core.Grind(a: 5, b: 7, c: 11, d: 13, kind: 2),
    core.Grind(a: 7, b: 11, c: 13, d: 17, kind: 3),
    core.Grind(a: 11, b: 13, c: 17, d: 19, kind: 4),
    core.Grind(a: 13, b: 17, c: 19, d: 23, kind: 5),
    core.Grind(a: 17, b: 19, c: 23, d: 29, kind: 1),
    core.Grind(a: 19, b: 23, c: 29, d: 31, kind: 2),
    core.Grind(a: 23, b: 29, c: 31, d: 37, kind: 3),
    core.Grind(a: 29, b: 31, c: 37, d: 41, kind: 4),
    core.Grind(a: 31, b: 37, c: 41, d: 43, kind: 5),
    core.Grind(a: 37, b: 41, c: 43, d: 47, kind: 1),
  ]
}

pub fn build_hidden_drops(
  counts: WorkCounts,
  stones: List(Stone),
) -> List(Int) {
  let coefficients = hidden_coefficients()
  let grind_stones = hidden_grind_stone()
  build_hidden_loop(1, counts, stones, coefficients, grind_stones, [])
  |> list.reverse
}

fn build_hidden_loop(
  k: Int,
  counts: WorkCounts,
  stones: List(Stone),
  coefficients: List(#(Int, Int, Int, Int)),
  grind_stones: List(Int),
  acc: List(Int),
) -> List(Int) {
  case k > 7 {
    True -> {
      acc
    }
    False -> {
      case stones {
        [stone, ..stones_tail] -> {
          let #(a, b, c, d) = at1_seven(coefficients, k)
          let x0 =
            core.save(
              counts.action
              + a
              * counts.target
              + b
              * counts.distance
              + c
              * counts.connection
              + d
              * counts.direction
              + stone.wheat
              + stone.barley
              + stone.salt
              + stone.bitter
              + stone.red,
            )
          let x = hidden_grind_loop(1, x0, stone, grind_stones)
          build_hidden_loop(
            k + 1,
            counts,
            stones_tail,
            coefficients,
            grind_stones,
            [x, ..acc],
          )
        }
        _ -> panic as "Ne sufiĉas ŝtonoj por la sep kaŝitaj gutoj"
      }
    }
  }
}

fn hidden_grind_loop(
  grind: Int,
  x: Int,
  stone: Stone,
  grind_stones: List(Int),
) -> Int {
  case grind > 7 {
    True -> {
      x
    }
    False -> {
      let kind = at1_seven(grind_stones, grind)
      let next =
        core.save(
          core.square(x) + 3 * x + core.stone_value(stone, kind) + grind,
        )
      hidden_grind_loop(grind + 1, next, stone, grind_stones)
    }
  }
}

fn prior_slow(
  visible_so_far: List(Int),
  hidden: List(Int),
  i: Int,
  back: Int,
) -> Int {
  let slot = i - back
  case slot >= 1 {
    True -> {
      core.at1(visible_so_far, slot)
    }
    False -> {
      core.at1(hidden, 1 - slot)
    }
  }
}

pub fn build_visible_drops(
  counts: WorkCounts,
  stones: List(Stone),
  hidden: List(Int),
) -> List(Int) {
  build_visible_loop(1, counts, stones, hidden, [], visible_grinds())
  |> list.reverse
}

fn build_visible_loop(
  i: Int,
  counts: WorkCounts,
  stones: List(Stone),
  prior_window: List(Int),
  visible_rev: List(Int),
  grinds: List(Grind),
) -> List(Int) {
  case i > 46 {
    True -> {
      visible_rev
    }
    False -> {
      case stones {
        [stone, ..stones_tail] -> {
          let p1 = at1_seven(prior_window, 1)
          let p3 = at1_seven(prior_window, 3)
          let p7 = at1_seven(prior_window, 7)
          let x0 =
            core.save(
              stone.wheat
              * counts.action
              + stone.barley
              * counts.target
              + stone.salt
              * counts.distance
              + stone.bitter
              * counts.connection
              + stone.red
              * counts.direction
              + p1
              + 3
              * p3
              + 5
              * p7
              + i,
            )
          let x = visible_grind_loop(grinds, x0, p1, p3, p7, stone)
          build_visible_loop(
            i + 1,
            counts,
            stones_tail,
            shift_prior_window(prior_window, x),
            [x, ..visible_rev],
            grinds,
          )
        }
        _ -> panic as "Ne sufiĉas ŝtonoj por la 46 videblaj gutoj"
      }
    }
  }
}

fn visible_grind_loop(
  grinds: List(Grind),
  x: Int,
  p1: Int,
  p3: Int,
  p7: Int,
  stone: Stone,
) -> Int {
  case grinds {
    [] -> x
    [grind, ..rest] -> {
      let next =
        core.save(
          core.square(x)
          + grind.a
          * x
          + grind.b
          * p1
          + grind.c
          * p3
          + grind.d
          * p7
          + core.stone_value(stone, grind.kind),
        )
      visible_grind_loop(rest, next, p1, p3, p7, stone)
    }
  }
}

pub fn initial_bowls(counts: WorkCounts) -> List(Int) {
  let primes = [17, 19, 23, 29, 31, 37]
  initial_bowls_loop(1, counts, primes, []) |> list.reverse
}

fn initial_bowls_loop(
  bowl_id: Int,
  counts: WorkCounts,
  primes: List(Int),
  acc: List(Int),
) -> List(Int) {
  case bowl_id > 6 {
    True -> {
      acc
    }
    False -> {
      let prime = at1_six(primes, bowl_id)
      let s =
        counts.action
        + counts.target
        * bowl_id
        + counts.distance
        + counts.connection
        + counts.direction
        + core.square(prime)
      let value = core.save(core.square(s) + bowl_id)
      initial_bowls_loop(bowl_id + 1, counts, primes, [value, ..acc])
    }
  }
}

pub fn apply_visible_drops_to_bowls(
  bowls: List(Int),
  visible: List(Int),
  stones: List(Stone),
) -> #(List(Int), List(Int)) {
  apply_drop_loop(1, bowls, visible, stones, [])
}

fn apply_drop_loop(
  i: Int,
  bowls: List(Int),
  visible: List(Int),
  stones: List(Stone),
  order_at_46: List(Int),
) -> #(List(Int), List(Int)) {
  case i > 46 {
    True -> {
      #(bowls, order_at_46)
    }
    False -> {
      case visible, stones {
        [drop, ..visible_tail], [stone, ..stones_tail] -> {
          let order = core.bowl_order_from_drop(drop)
          let pours = build_pours(drop, i, stone, bowls, order)
          let next_bowls =
            stir_drop_positions(1, bowls, order, pours, stone, drop, i, [])
            |> list.reverse
          let latch = case i == 46 {
            True -> {
              order
            }
            False -> {
              order_at_46
            }
          }
          apply_drop_loop(i + 1, next_bowls, visible_tail, stones_tail, latch)
        }
        _, _ -> panic as "Mankas videbla guto aŭ ŝtono dum la 46-guta buklo"
      }
    }
  }
}

fn build_pours(
  drop: Int,
  i: Int,
  stone: Stone,
  bowls: List(Int),
  order: List(Int),
) -> List(Int) {
  let first_id = at1_six(order, 1)
  let second_id = at1_six(order, 2)
  let third_id = at1_six(order, 3)
  [
    core.save(
      core.square(drop) + stone.wheat * at1_six(bowls, first_id) + 3 * i,
    ),
    core.save(
      core.square(drop) + stone.barley * at1_six(bowls, second_id) + 5 * i,
    ),
    core.save(core.square(drop) + stone.salt * at1_six(bowls, third_id) + 7 * i),
    0,
    0,
    0,
  ]
}

fn stir_drop_positions(
  position: Int,
  old: List(Int),
  order: List(Int),
  pours: List(Int),
  stone: Stone,
  drop: Int,
  i: Int,
  acc_by_id: List(Int),
) -> List(Int) {
  case position > 6 {
    True -> {
      acc_by_id
    }
    False -> {
      let bowl_id = position
      let order_position = position_of_six(order, bowl_id)
      let prev_id = at1_six(order, core.wrap1(order_position - 1, 6))
      let next_id = at1_six(order, core.wrap1(order_position + 1, 6))
      let stone_kind = case order_position {
        1 -> 1
        2 -> 2
        3 -> 3
        4 -> 4
        5 -> 5
        6 -> 1
        _ -> panic as "Pozicio ekster la ses bovloj"
      }
      let old_value = at1_six(old, bowl_id)
      let prev_value = at1_six(old, prev_id)
      let next_value = at1_six(old, next_id)
      let pour_value = at1_six(pours, order_position)
      let s =
        old_value
        + 2
        * prev_value
        + 3
        * next_value
        + pour_value
        + drop
        + core.stone_value(stone, stone_kind)
      let value =
        core.save(
          core.square(s) + 5 * prev_value * next_value + i * order_position,
        )
      stir_drop_positions(position + 1, old, order, pours, stone, drop, i, [
        value,
        ..acc_by_id
      ])
    }
  }
}

pub fn post_stir_12(bowls: List(Int)) -> List(Int) {
  post_stir_loop(1, bowls)
}

fn post_stir_loop(stir: Int, bowls: List(Int)) -> List(Int) {
  case stir > 12 {
    True -> {
      bowls
    }
    False -> {
      let saved_bowl_sum = core.save(sum_list(bowls) + 149 * stir)
      let order_number = core.regular_mod(saved_bowl_sum - 1, 720) + 1
      let order = core.bowl_order_from_number(order_number)
      let next =
        post_stir_bowls_by_id(1, bowls, order, saved_bowl_sum, stir, [])
        |> list.reverse
      post_stir_loop(stir + 1, next)
    }
  }
}

fn post_stir_bowls_by_id(
  bowl_id: Int,
  old: List(Int),
  order: List(Int),
  saved_bowl_sum: Int,
  stir: Int,
  acc: List(Int),
) -> List(Int) {
  case bowl_id > 6 {
    True -> {
      acc
    }
    False -> {
      let position = position_of_six(order, bowl_id)
      let prev_id = at1_six(order, core.wrap1(position - 1, 6))
      let next_id = at1_six(order, core.wrap1(position + 1, 6))
      let old_value = at1_six(old, bowl_id)
      let prev_value = at1_six(old, prev_id)
      let next_value = at1_six(old, next_id)
      let s =
        old_value
        + 3
        * prev_value
        + 5
        * next_value
        + saved_bowl_sum
        + stir
        + position
        * position
      let value = core.save(core.square(s) + 7 * prev_value * next_value)
      post_stir_bowls_by_id(bowl_id + 1, old, order, saved_bowl_sum, stir, [
        value,
        ..acc
      ])
    }
  }
}

fn sum_list(items: List(Int)) -> Int {
  list.fold(items, 0, fn(acc, item) { acc + item })
}

pub fn sauce(calculation_day: Int, target_day: Int) -> SauceResult {
  let counts = core.work_counts(calculation_day, target_day)
  let stones = core.build_stones()
  let hidden = build_hidden_drops(counts, stones)
  let visible = build_visible_drops(counts, stones, hidden)
  let bowls = initial_bowls(counts)
  let #(after_drops, order_at_drop_46) =
    apply_visible_drops_to_bowls(bowls, visible, stones)
  let final_bowls = post_stir_12(after_drops)
  core.SauceResult(bowls: final_bowls, order_at_drop_46: order_at_drop_46)
}

pub fn next_bowl_in_drop_46_order(
  result: SauceResult,
  queried_bowl_id: Int,
) -> Int {
  let position = position_of_six(result.order_at_drop_46, queried_bowl_id)
  at1_six(result.order_at_drop_46, core.wrap1(position + 1, 6))
}

pub fn ask_bowl(
  result: SauceResult,
  queried_bowl_id: Int,
  seal: Int,
) -> AnswerStream {
  let next_id = next_bowl_in_drop_46_order(result, queried_bowl_id)
  let first =
    core.save(
      core.square(at1_six(result.bowls, queried_bowl_id) + seal + 181)
      + 179
      * at1_six(result.bowls, next_id)
      + seal,
    )
  let direction_number =
    core.save(
      core.square(first + seal + 1 + 193)
      + 193
      * first
      + 197
      * at1_six(result.bowls, 6),
    )
  let step = case core.regular_mod(direction_number, 2) == 1 {
    True -> {
      1
    }
    False -> {
      -1
    }
  }
  core.AnswerStream(first: first, direction_step: step)
}

pub fn fixed_six_accessors_match_core_test() {
  check_six_accessors([1, 2, 3, 4, 5, 6], 1)
  check_six_accessors([6, 5, 4, 3, 2, 1], 1)
  check_six_accessors([3, 6, 1, 5, 2, 4], 1)
}

fn check_six_accessors(items: List(Int), index: Int) {
  case index > 6 {
    True -> Nil
    False -> {
      let item = at1_six(items, index)
      item |> should.equal(core.at1(items, index))
      position_of_six(items, item)
      |> should.equal(core.position_of(items, item))
      check_six_accessors(items, index + 1)
    }
  }
}

pub fn rolling_prior_window_matches_indexed_prior_test() {
  let hidden = [13, 17, 19, 23, 29, 31, 37]
  check_prior_window(1, hidden, [], hidden, test_visible_values(1))
}

fn test_visible_values(i: Int) -> List(Int) {
  case i > 46 {
    True -> []
    False -> [i * 37 + 11, ..test_visible_values(i + 1)]
  }
}

fn check_prior_window(
  i: Int,
  hidden: List(Int),
  visible_so_far: List(Int),
  window: List(Int),
  values: List(Int),
) {
  case values {
    [] -> Nil
    [value, ..rest] -> {
      at1_seven(window, 1)
      |> should.equal(prior_slow(visible_so_far, hidden, i, 1))
      at1_seven(window, 3)
      |> should.equal(prior_slow(visible_so_far, hidden, i, 3))
      at1_seven(window, 7)
      |> should.equal(prior_slow(visible_so_far, hidden, i, 7))
      check_prior_window(
        i + 1,
        hidden,
        list.append(visible_so_far, [value]),
        shift_prior_window(window, value),
        rest,
      )
    }
  }
}

pub fn answer_at(stream: AnswerStream, k: Int) -> Int {
  1 + core.regular_mod(stream.first - 1 + stream.direction_step * k, core.m)
}

pub fn choose_rank_short(stream: AnswerStream, n: Int) -> Int {
  let limit = core.floor_div(core.m, n) * n
  choose_rank_short_loop(stream, n, limit, 0)
}

fn choose_rank_short_loop(
  stream: AnswerStream,
  n: Int,
  limit: Int,
  k: Int,
) -> Int {
  let x = answer_at(stream, k)
  case x <= limit {
    True -> {
      core.regular_mod(x - 1, n) + 1
    }
    False -> {
      choose_rank_short_loop(stream, n, limit, k + 1)
    }
  }
}

pub fn smallest_power_count(base: Int, n: Int) -> #(Int, Int) {
  smallest_power_loop(base, n, 1, base)
}

fn smallest_power_loop(base: Int, n: Int, k: Int, space: Int) -> #(Int, Int) {
  case space >= n {
    True -> {
      #(k, space)
    }
    False -> {
      smallest_power_loop(base, n, k + 1, space * base)
    }
  }
}

pub fn choose_rank_wide(stream: AnswerStream, n: Int) -> Int {
  let #(k, space) = smallest_power_count(core.m, n)
  let wide0 = build_wide(stream, 0, k, 1, 1)
  let limit = core.floor_div(space, n) * n
  choose_wide_loop(stream, n, space, limit, wide0)
}

fn build_wide(
  stream: AnswerStream,
  j: Int,
  k: Int,
  weight: Int,
  acc: Int,
) -> Int {
  case j >= k {
    True -> {
      acc
    }
    False -> {
      let digit = answer_at(stream, j) - 1
      build_wide(stream, j + 1, k, weight * core.m, acc + digit * weight)
    }
  }
}

fn choose_wide_loop(
  stream: AnswerStream,
  n: Int,
  space: Int,
  limit: Int,
  wide: Int,
) -> Int {
  case wide <= limit {
    True -> {
      core.regular_mod(wide - 1, n) + 1
    }
    False -> {
      let next = 1 + core.regular_mod(wide - 1 + stream.direction_step, space)
      choose_wide_loop(stream, n, space, limit, next)
    }
  }
}

pub fn choose_rank(stream: AnswerStream, n: Int) -> Int {
  case n <= core.m {
    True -> {
      choose_rank_short(stream, n)
    }
    False -> {
      choose_rank_wide(stream, n)
    }
  }
}

// Nur por la izolita provo. Eksponu unu ordinaran paŝon de la orakolo.
pub fn stage52_step(
  old: List(Int),
  drop: Int,
  stone: Stone,
  i: Int,
) -> List(Int) {
  let order = core.bowl_order_from_drop(drop)
  let pours = build_pours(drop, i, stone, old, order)
  stir_drop_positions(1, old, order, pours, stone, drop, i, [])
  |> list.reverse
}
