// Stadio 15 / DISCOVERY 11: sinkronaj transiroj de ses bovloj per 46 gutoj.
// Ĉi tiu produktada efektivigo ne importas la testan referencan saŭcon.
import pastafari/bootstrap
import pastafari/discovery_06_stones
import pastafari/discovery_07_bowls
import pastafari/discovery_09_visible
import pastafari/discovery_10_initial_bowls

const modulus = 170_141_183_460_469_231_731_687_303_715_884_105_727

pub type Discovery11Output {
  Discovery11Output(
    context: bootstrap.MonsterContext,
    bowls: List(Int),
    order_at_drop_46: List(Int),
  )
}

fn save(value: Int) -> Int {
  let rem = { value - 1 } % modulus
  case rem < 0 {
    True -> rem + modulus + 1
    False -> rem + 1
  }
}

// Ses valoroj estas legataj unufoje; la ringo estas en pozicia ordo.
fn value_at(items: #(Int, Int, Int, Int, Int, Int), id: Int) -> Int {
  case id {
    1 -> items.0
    2 -> items.1
    3 -> items.2
    4 -> items.3
    5 -> items.4
    6 -> items.5
    _ -> panic as "Mankas bovla valoro"
  }
}

fn by_identifier(
  ids: #(Int, Int, Int, Int, Int, Int),
  values: #(Int, Int, Int, Int, Int, Int),
  id: Int,
) -> Int {
  let #(a, b, c, d, e, f) = ids
  case id {
    x if x == a -> values.0
    x if x == b -> values.1
    x if x == c -> values.2
    x if x == d -> values.3
    x if x == e -> values.4
    x if x == f -> values.5
    _ -> panic as "Mankas bovla identigilo"
  }
}

fn next_value(
  value: Int,
  previous: Int,
  following: Int,
  pour: Int,
  field: Int,
  drop: Int,
  index_position: Int,
) -> Int {
  let seed = value + 2 * previous + 3 * following + pour + drop + field
  save(seed * seed + 5 * previous * following + index_position)
}

fn pour_with_order(
  old: List(Int),
  drop: Int,
  stone: discovery_06_stones.Stone,
  index: Int,
  order: List(Int),
) -> List(Int) {
  let assert [v1, v2, v3, v4, v5, v6, .._rest] = old
  let assert [i1, i2, i3, i4, i5, i6] = order
  let old_values = #(v1, v2, v3, v4, v5, v6)
  let ids = #(i1, i2, i3, i4, i5, i6)
  let a = value_at(old_values, i1)
  let b = value_at(old_values, i2)
  let c = value_at(old_values, i3)
  let d = value_at(old_values, i4)
  let e = value_at(old_values, i5)
  let f = value_at(old_values, i6)
  let square = drop * drop
  let first = save(square + stone.wheat * a + 3 * index)
  let second = save(square + stone.barley * b + 5 * index)
  let third = save(square + stone.salt * c + 7 * index)
  let values = #(
    next_value(a, f, b, first, stone.wheat, drop, index),
    next_value(b, a, c, second, stone.barley, drop, 2 * index),
    next_value(c, b, d, third, stone.salt, drop, 3 * index),
    next_value(d, c, e, 0, stone.bitter, drop, 4 * index),
    next_value(e, d, f, 0, stone.red, drop, 5 * index),
    next_value(f, e, a, 0, stone.wheat, drop, 6 * index),
  )
  [
    by_identifier(ids, values, 1),
    by_identifier(ids, values, 2),
    by_identifier(ids, values, 3),
    by_identifier(ids, values, 4),
    by_identifier(ids, values, 5),
    by_identifier(ids, values, 6),
  ]
}

pub fn pour_single_drop(
  old: List(Int),
  drop: Int,
  stone: discovery_06_stones.Stone,
  index: Int,
) -> List(Int) {
  let order = discovery_07_bowls.bowl_order_from_drop(drop)
  pour_with_order(old, drop, stone, index, order)
}

fn run_drops(
  index: Int,
  drops: List(Int),
  stones: List(discovery_06_stones.Stone),
  bowls: List(Int),
  last_order: List(Int),
) -> #(List(Int), List(Int)) {
  case drops, stones {
    [], [] -> #(bowls, last_order)
    [drop, ..remaining_drops], [stone, ..remaining_stones] -> {
      let order = discovery_07_bowls.bowl_order_from_drop(drop)
      let next = pour_with_order(bowls, drop, stone, index, order)
      run_drops(index + 1, remaining_drops, remaining_stones, next, order)
    }
    _, _ -> panic as "Malsama nombro de gutoj kaj ŝtonoj"
  }
}

pub fn pour_visible_drops_for_days(
  calculation_day: Int,
  target_day: Int,
) -> #(List(Int), List(Int)) {
  let initial =
    discovery_10_initial_bowls.initial_bowls_for_days(
      calculation_day,
      target_day,
    )
  let drops =
    discovery_09_visible.visible_drops_for_days(calculation_day, target_day)
  let stones = discovery_06_stones.build_stones()
  run_drops(1, drops, stones, initial, [])
}

pub fn dispatch_discovery_11(
  context: bootstrap.MonsterContext,
) -> Result(Discovery11Output, bootstrap.BootstrapError) {
  case bootstrap.dispatch_context(context) {
    Error(error) -> Error(error)
    Ok(completed) -> {
      let #(bowls, order) =
        pour_visible_drops_for_days(
          completed.calculation_day,
          completed.target_day,
        )
      Ok(Discovery11Output(
        context: completed,
        bowls: bowls,
        order_at_drop_46: order,
      ))
    }
  }
}
