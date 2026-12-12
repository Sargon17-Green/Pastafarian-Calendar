// Stadio 13 / DISCOVERY 09: 46 videblaj gutoj el propra inversa akumulilo.
// La testa referenco ne estas importata en produktkodo.
import gleam/list
import pastafari/bootstrap
import pastafari/discovery_02_day_tag
import pastafari/discovery_03_distance
import pastafari/discovery_04_direction
import pastafari/discovery_06_stones
import pastafari/discovery_08_hidden

const modulus = 170_141_183_460_469_231_731_687_303_715_884_105_727

pub type Discovery09Output {
  Discovery09Output(context: bootstrap.MonsterContext, visible: List(Int))
}

pub type Work {
  Work(action: Int, target: Int, distance: Int, connection: Int, direction: Int)
}

fn save(value: Int) -> Int {
  // La sola reprezentanto de la nula klaso en 1..M estas M.
  let rem = value % modulus
  case rem <= 0 {
    True -> rem + modulus
    False -> rem
  }
}

fn select_at(items: List(Int), position: Int) -> Int {
  case items {
    [] -> panic as "Mankas atendita guto"
    [head, ..tail] ->
      case position == 1 {
        True -> head
        False -> select_at(tail, position - 1)
      }
  }
}

fn earlier(
  reversed: List(Int),
  hidden: List(Int),
  index: Int,
  back: Int,
) -> Int {
  case index > back {
    True -> select_at(reversed, back)
    False -> select_at(hidden, back - index + 1)
  }
}

// Ĉiu linio estas unu muelado kun x² + a·x = x·(x + a).
// La redukto okazas post ĉiu paŝo, antaŭ la sekva kvadrato.
fn grind(
  x0: Int,
  p1: Int,
  p3: Int,
  p7: Int,
  s: discovery_06_stones.Stone,
) -> Int {
  let x1 = save(x0 * { x0 + 3 } + 5 * p1 + 7 * p3 + 11 * p7 + s.wheat)
  let x2 = save(x1 * { x1 + 5 } + 7 * p1 + 11 * p3 + 13 * p7 + s.barley)
  let x3 = save(x2 * { x2 + 7 } + 11 * p1 + 13 * p3 + 17 * p7 + s.salt)
  let x4 = save(x3 * { x3 + 11 } + 13 * p1 + 17 * p3 + 19 * p7 + s.bitter)
  let x5 = save(x4 * { x4 + 13 } + 17 * p1 + 19 * p3 + 23 * p7 + s.red)
  let x6 = save(x5 * { x5 + 17 } + 19 * p1 + 23 * p3 + 29 * p7 + s.wheat)
  let x7 = save(x6 * { x6 + 19 } + 23 * p1 + 29 * p3 + 31 * p7 + s.barley)
  let x8 = save(x7 * { x7 + 23 } + 29 * p1 + 31 * p3 + 37 * p7 + s.salt)
  let x9 = save(x8 * { x8 + 29 } + 31 * p1 + 37 * p3 + 41 * p7 + s.bitter)
  let x10 = save(x9 * { x9 + 31 } + 37 * p1 + 41 * p3 + 43 * p7 + s.red)
  save(x10 * { x10 + 37 } + 41 * p1 + 43 * p3 + 47 * p7 + s.wheat)
}

fn build_visible(
  index: Int,
  stones: List(discovery_06_stones.Stone),
  hidden: List(Int),
  work: Work,
  reversed: List(Int),
) -> List(Int) {
  case stones {
    [] -> list.reverse(reversed)
    [stone, ..rest] -> {
      let p1 = earlier(reversed, hidden, index, 1)
      let p3 = earlier(reversed, hidden, index, 3)
      let p7 = earlier(reversed, hidden, index, 7)
      let seed =
        save(
          stone.wheat
          * work.action
          + stone.barley
          * work.target
          + stone.salt
          * work.distance
          + stone.bitter
          * work.connection
          + stone.red
          * work.direction
          + p1
          + 3
          * p3
          + 5
          * p7
          + index,
        )
      let value = grind(seed, p1, p3, p7, stone)
      build_visible(index + 1, rest, hidden, work, [value, ..reversed])
    }
  }
}

pub fn visible_drops_for_days(
  calculation_day: Int,
  target_day: Int,
) -> List(Int) {
  let action = discovery_02_day_tag.day_tag_patch(calculation_day)
  let target = discovery_02_day_tag.day_tag_patch(target_day)
  let distance =
    discovery_03_distance.old_distance(calculation_day, target_day) + 1
  let direction =
    discovery_04_direction.direction_for_days(calculation_day, target_day)
  let work =
    Work(
      action: action,
      target: target,
      distance: distance,
      connection: action + target,
      direction: direction,
    )
  let hidden =
    discovery_08_hidden.hidden_drops_for_days(calculation_day, target_day)
  build_visible(1, discovery_06_stones.build_stones(), hidden, work, [])
}

pub fn dispatch_discovery_09(
  context: bootstrap.MonsterContext,
) -> Result(Discovery09Output, bootstrap.BootstrapError) {
  case bootstrap.dispatch_context(context) {
    Error(error) -> Error(error)
    Ok(completed) ->
      Ok(Discovery09Output(
        context: completed,
        visible: visible_drops_for_days(
          completed.calculation_day,
          completed.target_day,
        ),
      ))
  }
}
