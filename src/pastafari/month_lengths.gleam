// Stadio 52. Ordigitaj monataj longoj en fermita intervalo.
// Post subtraho de la minimumo ĉiu cifero apartenas al 0..w-1.
// La koeficiento de z^t en (1-z^w)^k / (1-z)^k estas la preciza maso.
// Por la akumula maso la eksponento de la denominatoro estas k+1.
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

fn prefix(t: Int, k: Int, w: Int) -> Int {
  series(t, k, w, k, 0, 1, 0)
}

// Serĉu la plej malgrandan x por kiu la akumula maso atingas la rangon.
// La dua eligo estas la rango interne de la elektita bloko.
fn locate(
  t: Int,
  k: Int,
  w: Int,
  left: Int,
  right: Int,
  target: Int,
) -> #(Int, Int) {
  case left == right {
    True -> #(left, prefix(t - left, k, w) - target)
    False -> {
      let mid = { left + right } / 2
      case prefix(t - mid - 1, k, w) <= target {
        True -> locate(t, k, w, left, mid, target)
        False -> locate(t, k, w, mid + 1, right, target)
      }
    }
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
      let target = prefix(t, k - 1, w) - rank
      let #(digit, inner) = locate(t, k - 1, w, 0, w - 1, target)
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
  let other = slots * high - total
  // La komplemento de ĉiu cifero inversigas la leksikografian ordon.
  case t > other {
    False -> decode(t, slots, w, low, rank, [])
    True -> {
      let reversed = decode(other, slots, w, low, n + 1 - rank, [])
      list.map(reversed, fn(x) { low + high - x })
    }
  }
}
