// Izolita diferenciala kontrolo: ĉiuj 720 bovlaj permutoj.
import gleam/list
import gleeunit/should
import pastafari/discovery_06_stones
import pastafari/discovery_07_bowls
import pastafari/discovery_11_pouring
import reference/core
import reference/sauce

fn drops_from(first: Int, remaining: Int) -> List(Int) {
  case remaining {
    0 -> []
    _ -> [first, ..drops_from(first + 1, remaining - 1)]
  }
}

fn product_chain(
  old: List(Int),
  drops: List(Int),
  stone: discovery_06_stones.Stone,
  index: Int,
  order: List(Int),
) -> #(List(Int), List(Int)) {
  case drops {
    [] -> #(old, order)
    [drop, ..rest] ->
      product_chain(
        discovery_11_pouring.pour_single_drop(old, drop, stone, index),
        rest,
        stone,
        index + 1,
        discovery_07_bowls.bowl_order_from_drop(drop),
      )
  }
}

fn compare_chains(
  initial: List(Int),
  offset: Int,
  batch: Int,
) -> Nil {
  case batch == 16 {
    True -> Nil
    False -> {
      let drops = drops_from(offset + 46 * batch + 1, 46)
      let stone = discovery_06_stones.Stone(17, 29, 43, 71, 101)
      let reference_stones = list.map(drops, fn(_) {
        core.Stone(17, 29, 43, 71, 101)
      })
      let expected =
        sauce.apply_visible_drops_to_bowls(initial, drops, reference_stones)
      let actual = product_chain(initial, drops, stone, 1, [])
      should.equal(actual, expected)
      compare_chains(initial, offset, batch + 1)
    }
  }
}

pub fn stage52_pouring_all_orders_differential_test() {
  compare_chains([1, 2, 3, 4, 5, 6], 0, 0)
  compare_chains([0, -1, core.m, -core.m, 42, 999], -1440, 0)
  compare_chains(
    [core.m, core.m - 1, core.m + 1, 17, 29, 43],
    720 * core.m,
    0,
  )
}
