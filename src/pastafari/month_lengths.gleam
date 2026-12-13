// Stadio 52. Ordigitaj monataj longoj en fermita intervalo.
// Post subtraho de la minimumo ĉiu cifero apartenas al 0..w-1.
// La koeficiento de z^t en (1-z^w)^k / (1-z)^k estas la preciza maso.
import gleam/list

fn choose(n: Int, k: Int) -> Int {
  case k < 0 || n < k {
    True -> 0
    False -> {
      let r = case n - k < k {
        True -> n - k
        False -> k
      }
      product(n, r, 1, 1)
    }
  }
}

fn product(n: Int, k: Int, i: Int, acc: Int) -> Int {
  case i > k {
    True -> acc
    False -> product(n - 1, k, i + 1, acc * n / i)
  }
}

// La signita faktoro de la j-a termo estas (-1)^j C(k,j).
fn series(
  t: Int,
  k: Int,
  w: Int,
  degree: Int,
  j: Int,
  factor: Int,
  acc: Int,
) -> Int {
  case t < 0 || j > k {
    True -> acc
    False -> {
      let next = acc + factor * choose(t + degree, degree)
      let coefficient = -factor * { k - j } / { j + 1 }
      series(t - w, k, w, degree, j + 1, coefficient, next)
    }
  }
}

fn mass(t: Int, k: Int, w: Int) -> Int {
  let other = k * { w - 1 } - t
  case k == 0, t == 0, t < other {
    True, True, _ -> 1
    True, False, _ -> 0
    False, _, True -> series(t, k, w, k - 1, 0, 1, 0)
    False, _, False -> series(other, k, w, k - 1, 0, 1, 0)
  }
}

pub fn count(total: Int, slots: Int, low: Int, high: Int) -> Int {
  case slots < 0 || high < low {
    True -> 0
    False -> mass(total - slots * low, slots, high - low + 1)
  }
}

// Tabulo XXI, linioj 707–710. Provu la longojn laŭ kreskanta ordo.
// La komplemento en mass nur kalkulas kiom da vicoj havas unu prefikson.
// La elektita rango neniam inversiĝas.
fn locate(t: Int, k: Int, w: Int, digit: Int, rank: Int) -> #(Int, Int) {
  let assert True = digit < w
  let block = mass(t - digit, k, w)
  case rank > block {
    True -> locate(t, k, w, digit + 1, rank - block)
    False -> #(digit, rank)
  }
}

fn decode(
  t: Int,
  k: Int,
  w: Int,
  low: Int,
  rank: Int,
  acc: List(Int),
) -> List(Int) {
  case k == 0 {
    True -> list.reverse(acc)
    False -> {
      let #(digit, inner) = locate(t, k - 1, w, 0, rank)
      decode(t - digit, k - 1, w, low, inner, [low + digit, ..acc])
    }
  }
}

pub fn unrank(
  total: Int,
  slots: Int,
  low: Int,
  high: Int,
  rank: Int,
) -> List(Int) {
  let n = count(total, slots, low, high)
  let assert True = rank >= 1 && rank <= n
  let w = high - low + 1
  let t = total - slots * low
  decode(t, slots, w, low, rank, [])
}
