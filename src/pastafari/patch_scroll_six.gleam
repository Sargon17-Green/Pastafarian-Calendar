// Flikaĵo de la sesa tabulo, linioj 133–173 de la Rulaĵo.
// La voka stako tenas la duobligitajn vicojn en la ĝusta ordo.
// Ĉiu reveno provas ĝuste unu vicon, de la plej granda ĝis la unua.
fn rows(value: Int, row: Int) -> Int {
  let double = row + row
  let rest = case double <= value {
    True -> rows(value, double)
    False -> value
  }
  case rest >= row {
    True -> rest - row
    False -> rest
  }
}

pub fn save(value: Int, modulus: Int) -> Int {
  let assert True = modulus > 0
  case value < 0 {
    True -> modulus - rows(0 - value, modulus)
    False ->
      case rows(value, modulus) {
        0 -> modulus
        rest -> rest
      }
  }
}
