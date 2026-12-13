// Izolita mezurilo; neniu nova aŭtomate registrita testfunkcio.
import pastafari/calendar
import pastafari/gregorian
import pastafari/source_language_catalog
import reference/calendar as reference_calendar
import reference/core as reference_core

pub fn dates(
  number: Int,
) -> #(gregorian.GregorianDate, gregorian.GregorianDate) {
  let foundation = reference_core.foundation_day
  let #(c, t) = case number {
    1 -> #(foundation, foundation)
    2 -> #(foundation - 500, foundation + 750)
    3 -> #(foundation - 500, foundation - 1200)
    4 -> {
      let assert Ok(modern) =
        gregorian.to_engine_day(gregorian.GregorianDate(
          year: 2026,
          month: 12,
          day: 1,
        ))
      #(modern + 1, modern + 1)
    }
    _ -> panic as "Nekonata mezurkazo"
  }
  #(gregorian.from_engine_day(c - 1), gregorian.from_engine_day(t - 1))
}

pub fn verify(
  calculation: gregorian.GregorianDate,
  target: gregorian.GregorianDate,
  actual: calendar.PastafarianDate,
  inverse: gregorian.GregorianDate,
) -> Nil {
  let assert Ok(c) = gregorian.to_engine_day(calculation)
  let assert Ok(t) = gregorian.to_engine_day(target)
  let expected = reference_calendar.calendar_date(c + 1, t + 1)
  let assert True = actual.year_number == expected.year_number
  let assert True = actual.cutlet_name == expected.cutlet_name
  let assert True = actual.day_in_cutlet == expected.day_in_cutlet
  let assert True = actual.month_name == expected.month_name
  let assert True = actual.day_in_month == expected.day_in_month
  let assert True =
    source_language_catalog.cutlet_name(actual.cutlet_index)
    == expected.cutlet_name
  let assert True =
    source_language_catalog.month_name(actual.month_index)
    == expected.month_name
  let assert True = inverse == target
  Nil
}
