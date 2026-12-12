// La malgranda orakolo rekte listigas vortojn en leksikografia ordo.
import gleam/io
import gleam/list
import gleeunit/should
import pastafari/month_lengths
import reference/calendar

fn words(k: Int, digits: List(Int)) -> List(List(Int)) {
  case k {
    0 -> [[]]
    _ -> {
      let tails = words(k - 1, digits)
      list.flat_map(digits, fn(x) {
        list.map(tails, fn(tail) { [x, ..tail] })
      })
    }
  }
}

fn check_rows(
  rows: List(List(Int)),
  t: Int,
  k: Int,
  high: Int,
  rank: Int,
) -> Int {
  case rows {
    [] -> rank - 1
    [row, ..rest] -> {
      month_lengths.unrank(t, k, 4, high, rank) |> should.equal(row)
      check_rows(rest, t, k, high, rank + 1)
    }
  }
}

fn totals(
  t: Int,
  k: Int,
  high: Int,
  rows: List(List(Int)),
  acc: #(Int, Int),
) -> #(Int, Int) {
  case t > high * k + 1 {
    True -> acc
    False -> {
      let wanted =
        list.filter(rows, fn(row) {
          list.fold(row, 0, fn(a, b) { a + b }) == t
        })
      let n = check_rows(wanted, t, k, high, 1)
      month_lengths.count(t, k, 4, high) |> should.equal(n)
      totals(t + 1, k, high, rows, #(acc.0 + 1, acc.1 + n))
    }
  }
}

fn small(k: Int, digits: List(Int), acc: #(Int, Int)) -> #(Int, Int) {
  let rows = words(k, digits)
  let high = 3 + list.length(digits)
  totals(4 * k - 1, k, high, rows, acc)
}

pub fn candidate(t: Int, k: Int) -> #(Int, List(List(Int))) {
  let n = month_lengths.count(t, k, 4, 123)
  let ranks = [1, { n + 1 } / 2, n]
  let rows =
    list.map(ranks, fn(rank) { month_lengths.unrank(t, k, 4, 123, rank) })
  #(n, rows)
}

pub fn main() {
  let sets = [[4], [4, 5], [4, 5, 6], [4, 5, 6, 7]]
  let result =
    list.fold([0, 1, 2, 3, 4, 5], #(0, 0), fn(acc, k) {
      list.fold(sets, acc, fn(a, ds) { small(k, ds, a) })
    })
  result |> should.equal(#(162, 1798))
  io.println("MALGRANDAJ_MASOJ=162 RANGOJ=1798")
  month_lengths.count(5778, 46, 4, 123) |> should.equal(0)
  month_lengths.count(11, 3, 4, 123) |> should.equal(0)
}
