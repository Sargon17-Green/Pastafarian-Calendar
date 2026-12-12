// La sama kvaropo kiel en la mezuro 48866983234 de ĉi tiu realigo.
import gleam/list
import pastafari/calendar
import pastafari/gregorian
import reference/core

pub fn main() {
  Nil
}

pub fn modern_day() -> Int {
  let date = gregorian.GregorianDate(year: 2026, month: 12, day: 1)
  let assert Ok(day) = gregorian.to_engine_day(date)
  day
}

pub fn fixed() -> List(calendar.PastafarianDate) {
  let f = core.foundation_day
  list.map([f - 500, f, f + 500], fn(d) { calendar.calendar_date(d, f + 750) })
}

pub fn negative() -> calendar.PastafarianDate {
  let f = core.foundation_day
  calendar.calendar_date(f - 500, f - 1200)
}

pub fn middle() -> #(Int, List(Int)) {
  calendar.qa_middle([
    115,
    108,
    119,
    109,
    106,
    81,
    115,
    114,
    117,
    120,
    98,
    52,
    81,
    97,
    121,
    97,
    115,
    96,
    107,
    61,
    106,
    115,
    119,
    39,
    84,
    103,
    115,
    107,
    55,
    119,
    97,
    50,
    122,
    110,
    81,
    54,
    101,
    83,
    88,
    40,
    25,
    77,
    98,
    122,
    105,
  ])
}
