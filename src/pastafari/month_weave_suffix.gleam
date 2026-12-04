// Ekzakta sufiksa kalkulo kiam ĉiuj monatoj jam malfermiĝis.
// Enmetu la sekvan pozitivan monaton en la antaŭan vorton:
// ĝia lasta apero devas esti la nova lasta simbolo.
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

// Por atingebla stato, la pozitivaj jam malfermitaj monatoj estas prefikso.
// La unua apero de ĉiu ankoraŭ nemalfermita monato devas esti ordigita.
// Enmetante pli grandan simbolon, ĝia lasta apero estas la nova lasta.
// La distribuo konservas la pozicion de la unua apero de la lasta
// nemalfermita simbolo (pozicio 0 estas la virtuala komenca stato).
pub fn count_partial(remaining: List(Int), opened: Int) -> Int {
  let #(total, ways, unopened) = open_prefix_factor(remaining, opened)
  ways * count_extensions(total, unopened)
}

pub fn open_prefix_factor(
  remaining: List(Int),
  opened: Int,
) -> #(Int, Int, List(Int)) {
  count_open_prefix(remaining, opened, 0, 1)
}

pub fn count_extensions(total: Int, unopened: List(Int)) -> Int {
  count_unopened(unopened, total, [1])
}

fn count_open_prefix(
  remaining: List(Int),
  opened: Int,
  total: Int,
  ways: Int,
) -> #(Int, Int, List(Int)) {
  case remaining, opened > 0 {
    [], _ -> #(total, ways, [])
    [n, ..rest], True -> {
      let next_ways = case n {
        0 -> ways
        _ -> ways * binomial_loop(total + n - 1, n - 1, 1, 1)
      }
      count_open_prefix(rest, opened - 1, total + n, next_ways)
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
) -> Int {
  case remaining {
    [] -> sum_counts(previous, 0)
    [0, ..rest] -> count_unopened(rest, total, previous)
    [1, ..rest] -> {
      let row = singleton_row(total + 1, sum_counts(previous, 0), [])
      count_unopened(rest, total + 1, row)
    }
    [n, ..rest] -> {
      let weight = binomial_loop(total + n - 2, n - 2, 1, 1)
      let row = insertion_row(total, n, 1, previous, 0, weight, [0])
      count_unopened(rest, total + n, row)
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
  weight: Int,
  acc: List(Int),
) -> List(Int) {
  let #(next_prefix, tail) = case previous {
    [] -> #(prefix, [])
    [n, ..rest] -> #(prefix + n, rest)
  }
  let next_acc = [next_prefix * weight, ..acc]
  case position == total + 1 {
    True -> reverse_counts(next_acc, [])
    False -> {
      let next_weight =
        weight * { total - position + 1 } / { total - position + copies - 1 }
      insertion_row(
        total,
        copies,
        position + 1,
        tail,
        next_prefix,
        next_weight,
        next_acc,
      )
    }
  }
}
