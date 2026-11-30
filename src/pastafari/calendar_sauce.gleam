// Produktada adaptilo al la jam akceptitaj Stage12/14/18-kalkuloj.
import pastafari/discovery_12_post_stir
import pastafari/discovery_14_ask_bowl
import pastafari/discovery_18_choose_rank

pub type SauceResult {
  SauceResult(bowls: List(Int), order_at_drop_46: List(Int))
}

pub type AnswerStream {
  AnswerStream(first: Int, direction_step: Int)
}

pub fn sauce(calculation_day: Int, target_day: Int) -> SauceResult {
  let #(bowls, order_at_drop_46) =
    discovery_12_post_stir.post_stir_for_days(calculation_day, target_day)
  SauceResult(bowls: bowls, order_at_drop_46: order_at_drop_46)
}

fn successor(order: List(Int), wanted: Int) -> Int {
  case order {
    [] -> panic as "Mankas la ordo de la 46-a guto"
    [first, ..rest] -> successor_loop(rest, first, first, wanted)
  }
}

fn successor_loop(
  remaining: List(Int),
  first: Int,
  previous: Int,
  wanted: Int,
) -> Int {
  case remaining {
    [] ->
      case previous == wanted {
        True -> first
        False -> panic as "Mankas la demandita bovlo en la ordo"
      }
    [current, ..rest] ->
      case previous == wanted {
        True -> current
        False -> successor_loop(rest, first, current, wanted)
      }
  }
}

pub fn ask_bowl(
  result: SauceResult,
  queried_bowl_id: Int,
  seal: Int,
) -> AnswerStream {
  let next_bowl_id = successor(result.order_at_drop_46, queried_bowl_id)
  let assert Ok(answer) =
    discovery_14_ask_bowl.answer_from_state(
      result.bowls,
      queried_bowl_id,
      next_bowl_id,
      seal,
    )
  AnswerStream(first: answer.first, direction_step: answer.direction_step)
}

pub fn choose_rank(stream: AnswerStream, n: Int) -> Int {
  let assert Ok(selection) =
    discovery_18_choose_rank.select_rank(stream.first, stream.direction_step, n)
  case selection {
    discovery_18_choose_rank.ShortRank(short) -> short.rank
    discovery_18_choose_rank.WideRank(wide) -> wide.rank
  }
}
