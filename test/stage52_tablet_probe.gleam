// Sondilo de la Rulaĵo por izolita QA. Neniu nova testo de la baza aro.
import gleam/io
import gleam/list
import gleam/string
import pastafari/calendar
import pastafari/calendar_sauce as sauce
import pastafari/gregorian
import pastafari/month_lengths as lengths
import pastafari/patch_scroll_six as six
import reference/calendar as oracle
import reference/core
import reference/sauce as independent

fn show(value: a) -> Nil {
  io.println(string.inspect(value))
}

fn backward(year: Int, last: Int, total: Int) -> Int {
  case year < last {
    True -> total
    False -> {
      let leap = year % 4 == 0 && { year % 100 != 0 || year % 400 == 0 }
      let days = case leap {
        True -> 366
        False -> 365
      }
      backward(year - 1, last, total - days)
    }
  }
}

pub fn anchors() {
  let f = gregorian.GregorianDate(year: -41_221, month: 12, day: 22)
  let t = gregorian.GregorianDate(year: -762, month: 6, day: 7)
  let assert Ok(a) = gregorian.to_engine_day(f)
  let assert Ok(b) = gregorian.to_engine_day(t)
  let assert True = a == backward(0, -41_221, 0) + 355
  let assert True = b == backward(0, -762, 0) + 157
  let assert True = a + 1 == core.foundation_day
  let assert True = b + 1 == core.tablets_day
  let assert True = b - a == 14_777_149
  let assert True = gregorian.from_engine_day(a) == f
  let assert True = gregorian.from_engine_day(b) == t
  show(#("Nulbazaj tagoj", a, b))
  let assert Ok(scroll_f) = gregorian.to_scroll_day(f)
  let assert Ok(scroll_t) = gregorian.to_scroll_day(t)
  let assert True = scroll_f == core.foundation_day
  let assert True = scroll_t == core.tablets_day
  let assert True = gregorian.from_scroll_day(scroll_f) == f
  let assert True = gregorian.from_scroll_day(scroll_t) == t
  show(#("Rulaj tagoj", scroll_f, scroll_t))
  show(#("Interna fundamento", gregorian.from_scroll_day(core.foundation_day)))
}

fn boundaries(i: Int, power: Int) -> Nil {
  case i > 256 {
    True -> Nil
    False -> {
      let p = power * core.m
      list.each([p - 1, p, p + 1, 0 - p - 1, 0 - p, 1 - p], fn(n) {
        let assert True = six.save(n, core.m) == core.save(n)
        Nil
      })
      boundaries(i + 1, power + power)
    }
  }
}

// Rekte vizitu la arbon de vortoj, sen kombina formulo aŭ bloksalto.
fn visit(
  total: Int,
  slots: Int,
  left: Int,
  reversed: List(Int),
  rank: Int,
) -> Int {
  case list.length(reversed) == slots, left == 0 {
    True, True -> {
      let word = lengths.unrank(total, slots, 4, 7, rank)
      let assert True = word == list.reverse(reversed)
      rank + 1
    }
    True, False -> rank
    False, _ ->
      list.fold([4, 5, 6, 7], rank, fn(r, x) {
        visit(total, slots, left - x, [x, ..reversed], r)
      })
  }
}

fn totals(slots: Int, total: Int, done: Int) -> Int {
  case total > 7 * slots + 1 {
    True -> done
    False -> {
      let n = visit(total, slots, total, [], 1) - 1
      let assert True = n == lengths.count(total, slots, 4, 7)
      totals(slots, total + 1, done + n)
    }
  }
}

fn check_sauce(i: Int) -> Nil {
  case i > 128 {
    True -> Nil
    False -> {
      let c = core.foundation_day + i * i - 4000
      let t = core.foundation_day + 127 - i * 3
      let actual = sauce.sauce(c, t)
      let expected = independent.sauce(c, t)
      let assert True = actual.bowls == expected.bowls
      let assert True = actual.order_at_drop_46 == expected.order_at_drop_46
      list.each([1, 10, 11, 12, 20, 21, 22, 30, 31, 32, 33], fn(seal) {
        let id = 1 + { i + seal } % 6
        let a = sauce.ask_bowl(actual, id, seal)
        let b = independent.ask_bowl(expected, id, seal)
        let assert True = a.first == b.first
        let assert True = a.direction_step == b.direction_step
        Nil
      })
      check_sauce(i + 1)
    }
  }
}

fn year_at_foundation() {
  let f = core.foundation_day
  let #(y, s) = calendar.year_5000(f, calendar.new_gate_state())
  let #(z, r) = oracle.year_5000(f, oracle.new_gate_state())
  let assert True = y.open_gate_day == z.open_gate_day
  let assert True = y.close_gate_day == z.close_gate_day
  let #(a, _) = calendar.build_year_structure(f, y, s)
  let #(b, _) = oracle.build_year_structure(f, z, r)
  let assert True = a.cutlet_partition == b.cutlet_partition
  let assert True = a.cutlet_name_indices == b.cutlet_name_indices
  let assert True = a.month_lengths == b.month_lengths
  let assert True = a.month_weaving == b.month_weaving
  let assert True = a.month_name_indices == b.month_name_indices
  show(#("Jaro", y.number, a.month_count, list.length(a.month_weaving)))
}

pub fn gates() -> Int {
  let s = calendar.ensure_gate_index(calendar.new_gate_state(), 512)
  calendar.gate_value(s, 512)
}

pub fn verify_gate(day: Int) -> Nil {
  let s = oracle.ensure_gate_index(oracle.new_gate_state(), 512)
  let assert True = day == oracle.gate_value(s, 512)
  Nil
}

pub fn main() {
  anchors()
  let assert True = six.save(0, core.m) == core.m
  boundaries(0, 1)
  let n =
    list.fold([1, 2, 3, 4, 5], 0, fn(acc, k) { totals(k, k * 4 - 1, acc) })
  let assert True = n == 1364
  check_sauce(1)
  year_at_foundation()
  io.println("RESTOJ=1543 RANGOJ=1364 SAUCOJ=128 RESPONDOJ=1408 JARO=PASS")
}
