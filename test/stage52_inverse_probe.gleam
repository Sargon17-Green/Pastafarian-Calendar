// Izolita provo de la publika API. Ĉiuj limoj devenas de la referenco.
import gleam/io
import gleam/list
import gleeunit/should
import pastafari/calendar
import pastafari/gregorian
import reference/calendar as oracle
import reference/core

fn structure(c: Int, t: Int) -> oracle.YearStructure {
  let #(year, state) = oracle.find_target_year(c, t, oracle.new_gate_state())
  let #(result, _) = oracle.build_year_structure(c, year, state)
  result
}

fn cutlet_at(items: List(oracle.Cutlet), t: Int) -> oracle.Cutlet {
  let assert [first, ..rest] = items
  case t <= first.last_day {
    True -> first
    False -> cutlet_at(rest, t)
  }
}

fn check(c: Int, t: Int, s: oracle.YearStructure) -> calendar.PastafarianDate {
  let a = gregorian.from_engine_day(c)
  let b = gregorian.from_engine_day(t)
  let expected = oracle.calendar_date_from_structure(s, t)
  let cutlet = cutlet_at(s.cutlets, t)
  let month = core.at1(s.month_weaving, t - s.year.open_gate_day)
  let assert Ok(date) = calendar.to_pastafarian(a, b)
  date.year_number |> should.equal(expected.year_number)
  date.cutlet_index |> should.equal(cutlet.name_index)
  date.cutlet_name |> should.equal(expected.cutlet_name)
  date.day_in_cutlet |> should.equal(expected.day_in_cutlet)
  date.month_index |> should.equal(core.at1(s.month_name_indices, month))
  date.month_name |> should.equal(expected.month_name)
  date.day_in_month |> should.equal(expected.day_in_month)
  calendar.to_gregorian(a, date) |> should.equal(Ok(b))
  date
}

fn last_day(ids: List(Int), id: Int, day: Int) -> Int {
  let assert [x, ..rest] = ids
  case id == x {
    True -> day
    False -> last_day(rest, id, day - 1)
  }
}

fn reject(c: Int, value: calendar.PastafarianDate) {
  calendar.to_gregorian(gregorian.from_engine_day(c), value)
  |> should.equal(Error(calendar.InvalidPastafarianDate))
}

pub fn main() {
  let c = core.foundation_day
  let s = structure(c, c)
  let assert [first, ..] = s.cutlets
  let start = s.year.open_gate_day + 1
  let end = s.year.close_gate_day
  first.first_day |> should.equal(start)
  let assert [id, ..] = s.month_weaving
  let last = last_day(list.reverse(s.month_weaving), id, end)
  let initial = check(c, start, s)
  initial.day_in_month |> should.equal(1)
  initial.day_in_cutlet |> should.equal(1)
  let other = c + 500
  let alternate = check(other, start, structure(other, start))
  check(c, start, s) |> should.equal(initial)
  let assert True = alternate != initial
  io.println("INTERPLEKTO=3")
  let a = check(c, first.last_day, s)
  a.day_in_cutlet |> should.equal(first.last_day - start + 1)
  let b = check(c, last, s)
  b.day_in_month |> should.equal(core.at1(s.month_lengths, id))
  b.month_index |> should.equal(initial.month_index)
  let z = check(c, end, s)
  let after = check(c, end + 1, structure(c, end + 1))
  after.year_number |> should.equal(z.year_number + 1)
  io.println("RONDIROJ=7 KAMPOJ=7")
  let left = #(initial.month_index, initial.day_in_month)
  let right = #(z.month_index, z.day_in_month)
  let assert True = left != right
  let mixed =
    calendar.PastafarianDate(
      ..initial,
      month_index: z.month_index,
      month_name: z.month_name,
      day_in_month: z.day_in_month,
    )
  reject(c, mixed)
  reject(c, calendar.PastafarianDate(..initial, day_in_cutlet: 0))
  reject(c, calendar.PastafarianDate(..initial, day_in_month: 0))
  reject(c, calendar.PastafarianDate(..initial, day_in_month: 124))
  let wrong_day = first.last_day - start + 2
  reject(c, calendar.PastafarianDate(..initial, day_in_cutlet: wrong_day))
  io.println("MALAKCEPTOJ=5")
}
