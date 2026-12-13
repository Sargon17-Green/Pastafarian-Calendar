// Prolepsa Gregoria tagakso, kun astronomia jarnumerado.
pub type GregorianDate {
  GregorianDate(year: Int, month: Int, day: Int)
}

pub type GregorianDateError {
  InvalidMonth
  InvalidDay
}

pub const project_day_number_offset = 1_721_425

pub fn is_leap_year(year: Int) -> Bool {
  year % 4 == 0 && { year % 100 != 0 || year % 400 == 0 }
}

pub fn days_in_month(year: Int, month: Int) -> Int {
  case month {
    1 -> 31
    2 ->
      case is_leap_year(year) {
        True -> 29
        False -> 28
      }
    3 -> 31
    4 -> 30
    5 -> 31
    6 -> 30
    7 -> 31
    8 -> 31
    9 -> 30
    10 -> 31
    11 -> 30
    12 -> 31
    _ -> 0
  }
}

pub fn validate(date: GregorianDate) -> Result(Nil, GregorianDateError) {
  case date.month < 1 || date.month > 12 {
    True -> Error(InvalidMonth)
    False ->
      case date.day < 1 || date.day > days_in_month(date.year, date.month) {
        True -> Error(InvalidDay)
        False -> Ok(Nil)
      }
  }
}

pub fn to_engine_day(date: GregorianDate) -> Result(Int, GregorianDateError) {
  case validate(date) {
    Error(error) -> Error(error)
    Ok(Nil) -> Ok(days_from_civil(date.year, date.month, date.day))
  }
}

pub fn from_engine_day(engine_day: Int) -> GregorianDate {
  civil_from_days(engine_day)
}

// La Rulaĵo nombras 0001-01-01 kiel 1; la malnova ilo restas nulbaza.
pub fn to_scroll_day(date: GregorianDate) -> Result(Int, GregorianDateError) {
  case to_engine_day(date) {
    Error(error) -> Error(error)
    Ok(day) -> Ok(day + 1)
  }
}

pub fn from_scroll_day(day: Int) -> GregorianDate {
  from_engine_day(day - 1)
}

pub fn project_day_number(engine_day: Int) -> Int {
  engine_day + project_day_number_offset
}

fn floor_div(dividend: Int, divisor: Int) -> Int {
  let quotient = dividend / divisor
  let remainder = dividend % divisor
  case remainder == 0, remainder < 0, divisor < 0 {
    True, _, _ -> quotient
    False, True, False -> quotient - 1
    False, False, True -> quotient - 1
    False, _, _ -> quotient
  }
}

// Howard-Hinnant-style 400-year era decomposition, shifted so 0001-01-01 = 0.
fn days_from_civil(year: Int, month: Int, day: Int) -> Int {
  let adjusted_year = case month <= 2 {
    True -> year - 1
    False -> year
  }
  let era = floor_div(adjusted_year, 400)
  let year_of_era = adjusted_year - era * 400
  let month_prime = case month > 2 {
    True -> month - 3
    False -> month + 9
  }
  let day_of_year = floor_div(153 * month_prime + 2, 5) + day - 1
  let day_of_era =
    year_of_era
    * 365
    + floor_div(year_of_era, 4)
    - floor_div(year_of_era, 100)
    + day_of_year
  era * 146_097 + day_of_era - 306
}

fn civil_from_days(engine_day: Int) -> GregorianDate {
  let shifted = engine_day + 306
  let era = floor_div(shifted, 146_097)
  let day_of_era = shifted - era * 146_097
  let year_of_era =
    floor_div(
      day_of_era
        - floor_div(day_of_era, 1460)
        + floor_div(day_of_era, 36_524)
        - floor_div(day_of_era, 146_096),
      365,
    )
  let year = year_of_era + era * 400
  let day_of_year =
    day_of_era
    - {
      365
      * year_of_era
      + floor_div(year_of_era, 4)
      - floor_div(year_of_era, 100)
    }
  let month_prime = floor_div(5 * day_of_year + 2, 153)
  let day = day_of_year - floor_div(153 * month_prime + 2, 5) + 1
  let month = case month_prime < 10 {
    True -> month_prime + 3
    False -> month_prime - 9
  }
  let adjusted_year = case month <= 2 {
    True -> year + 1
    False -> year
  }
  GregorianDate(year: adjusted_year, month: month, day: day)
}
