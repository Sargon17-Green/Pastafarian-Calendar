// Kontrolu ĉiujn ses bovlojn kaj la ordon tuj post ĉiu guto.
import gleam/io
import gleam/list
import gleeunit/should
import pastafari/discovery_06_stones
import pastafari/discovery_07_bowls
import pastafari/discovery_11_pouring
import reference/core
import reference/sauce
import stage52_prev_pour

fn steps(
  bowls: List(Int),
  drop: Int,
  i: Int,
  stones: List(discovery_06_stones.Stone),
  others: List(core.Stone),
) -> Int {
  case stones, others {
    [], [] -> i - 1
    [stone, ..rest], [other, ..tail] -> {
      let expected = sauce.stage52_step(bowls, drop, other, i)
      let old = stage52_prev_pour.pour_single_drop(bowls, drop, stone, i)
      let new = discovery_11_pouring.pour_single_drop(bowls, drop, stone, i)
      discovery_07_bowls.bowl_order_from_drop(drop)
      |> should.equal(core.bowl_order_from_drop(drop))
      old |> should.equal(expected)
      new |> should.equal(expected)
      steps(expected, drop + 1, i + 1, rest, tail)
    }
    _, _ -> panic as "Malsamaj ŝtonkvantoj"
  }
}

fn group(initial: List(Int), offset: Int, batch: Int) -> Int {
  case batch == 16 {
    True -> 0
    False -> {
      let drop = offset + 46 * batch + 1
      let stones = discovery_06_stones.build_stones()
      let others = core.build_stones()
      let assert [first, ..] = stones
      let assert [seed, ..] = others
      let fixed = list.map(stones, fn(_) { first })
      let same = list.map(others, fn(_) { seed })
      let count = steps(initial, drop, 1, fixed, same)
      let varied = steps(initial, drop, 1, stones, others)
      count |> should.equal(46)
      varied |> should.equal(46)
      count + varied + group(initial, offset, batch + 1)
    }
  }
}

pub fn main() {
  let m = core.m
  let a = group([1, 2, 3, 4, 5, 6], 0, 0)
  let b = group([0, -1, m, -m, 42, 999], -1440, 0)
  let c = group([m, m - 1, m + 1, 17, 29, 43], 720 * m, 0)
  let total = a + b + c
  total |> should.equal(4416)
  io.println("PASXOJ=4416 KONSTANTAJ=2208 VARIAJ=2208")
}

fn repeat(
  n: Int,
  read: fn(Int, Int) -> #(List(Int), List(Int)),
  sum: Int,
) -> Int {
  case n {
    0 -> sum
    _ -> {
      let assert #([first, ..], _) = read(n - 4000, 17 * n - 3)
      repeat(n - 1, read, sum + first)
    }
  }
}

pub fn original(n: Int) -> Int {
  repeat(n, stage52_prev_pour.pour_visible_drops_for_days, 0)
}

pub fn candidate(n: Int) -> Int {
  repeat(n, discovery_11_pouring.pour_visible_drops_for_days, 0)
}
