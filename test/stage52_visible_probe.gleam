// Nur por izolita QA. La malnova modulo estas mezurbazo, ne orakolo.
import gleam/io
import gleam/list
import gleeunit/should
import pastafari/discovery_09_visible
import pastafari/discovery_11_pouring
import reference/core
import reference/sauce
import stage52_original_visible

fn check_pair(a: Int, b: Int) {
  let counts = core.work_counts(a, b)
  let stones = core.build_stones()
  let hidden = sauce.build_hidden_drops(counts, stones)
  let expected = sauce.build_visible_drops(counts, stones, hidden)
  let original = stage52_original_visible.visible_drops_for_days(a, b)
  let actual = discovery_09_visible.visible_drops_for_days(a, b)
  list.length(expected) |> should.equal(46)
  original |> should.equal(expected)
  actual |> should.equal(expected)
  list.all(actual, fn(x) { x >= 1 && x <= core.m }) |> should.equal(True)
  let initial = sauce.initial_bowls(counts)
  let result = sauce.apply_visible_drops_to_bowls(initial, expected, stones)
  discovery_11_pouring.pour_visible_drops_for_days(a, b) |> should.equal(result)
}

pub fn main() {
  let f = core.foundation_day
  let m = core.m
  let q = m * m
  let days = [
    -q - 1,
    -m - 1,
    -m,
    -m + 1,
    -1,
    0,
    1,
    11,
    21,
    f - 1,
    f,
    f + 1,
    m - 1,
    m,
    m + 1,
    q + 1,
  ]
  list.length(list.unique(days)) |> should.equal(16)
  list.each(days, fn(a) { list.each(days, fn(b) { check_pair(a, b) }) })
  io.println("PAROJ=256 GUTOJ=11776 FINAJ_BOVLAROJ_KAJ_ORDOJ=256")
}

fn repeat(n: Int, read: fn(Int, Int) -> List(Int), sum: Int) -> Int {
  case n {
    0 -> sum
    _ -> {
      let assert [first, ..] = read(n - 4000, 17 * n - 3)
      repeat(n - 1, read, sum + first)
    }
  }
}

pub fn original(n: Int) -> Int {
  repeat(n, stage52_original_visible.visible_drops_for_days, 0)
}

pub fn candidate(n: Int) -> Int {
  repeat(n, discovery_09_visible.visible_drops_for_days, 0)
}
