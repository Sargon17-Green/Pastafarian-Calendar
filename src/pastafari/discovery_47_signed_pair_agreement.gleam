// Stadio 51 / DISCOVERY 47: signita konkordeco de ĉiuj indikilaj paroj.
import pastafari/bootstrap
import pastafari/discovery_19_interval_value
import pastafari/discovery_27_sum_bands
import pastafari/discovery_46_signed_concordant_balance

pub type SignedPairAgreement {
  SignedPairAgreement(
    previous: discovery_46_signed_concordant_balance.SignedConcordantBalance,
    agreement_numerator: Int,
    agreement_denominator: Int,
  )
}

fn absolute(value: Int) -> Int {
  case value < 0 {
    True -> 0 - value
    False -> value
  }
}

fn gcd(a: Int, b: Int) -> Int {
  case b == 0 {
    True -> a
    False -> gcd(b, a % b)
  }
}

fn valid_unit_fraction(n: Int, d: Int) -> Bool {
  d > 0 && n >= 0 && n <= d && gcd(n, d) == 1
}

fn valid_signed_fraction(n: Int, d: Int) -> Bool {
  d > 0 && n >= 0 - d && n <= d && gcd(absolute(n), d) == 1
}

fn valid_coverage(n: Int, d: Int, count: Int, intersection: Int) -> Bool {
  valid_unit_fraction(n, d)
  && case count == 0 {
    True -> intersection == 0 && n == 1 && d == 1
    False -> n * count == intersection * d
  }
}

pub fn dispatch_discovery_47(
  context: bootstrap.MonsterContext,
  requested_bowl_ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> Result(
  SignedPairAgreement,
  discovery_19_interval_value.Discovery19Error,
) {
  case
    discovery_46_signed_concordant_balance.dispatch_discovery_46(
      context,
      requested_bowl_ids,
      left_bands,
      right_bands,
    )
  {
    Error(error) -> Error(error)
    Ok(previous) -> {
      let stage45 = previous.previous
      let stage44 = stage45.previous
      let stage43 = stage44.previous
      let mixed = stage43.previous
      let deficit = mixed.previous
      let joint = deficit.previous
      let asymmetry = joint.previous
      let mean = asymmetry.previous
      let signed = mean.previous
      let directional = signed.previous
      let base = directional.previous
      let l = base.left_windows
      let r = base.right_windows
      let i = base.intersection_windows
      let t = base.total_windows
      let a = directional.left_coverage_numerator
      let b = directional.left_coverage_denominator
      let c = directional.right_coverage_numerator
      let d = directional.right_coverage_denominator
      let jn = joint.joint_coverage_numerator
      let jd = joint.joint_coverage_denominator
      let qn = deficit.joint_deficit_numerator
      let qd = deficit.joint_deficit_denominator
      let xn = mixed.mixed_coverage_numerator
      let xd = mixed.mixed_coverage_denominator

      let counts_ok =
        l >= 0
        && r >= 0
        && i >= 0
        && t >= 0
        && i <= l
        && i <= r
        && l + r - i <= t
        && base.combined_windows == l + r - i
      let fractions_ok =
        valid_coverage(a, b, l, i)
        && valid_coverage(c, d, r, i)
        && valid_unit_fraction(jn, jd)
        && valid_unit_fraction(qn, qd)
        && valid_unit_fraction(xn, xd)
        && jn * b * d == a * c * jd
        && qn * b * d == { b - a } * { d - c } * qd
        && jn * qd * xd + qn * jd * xd + xn * jd * qd == jd * qd * xd

      case counts_ok && fractions_ok {
        False -> Error(discovery_19_interval_value.InvalidStream)
        True -> {
          let raw_n = xd - 2 * xn
          let divisor = gcd(absolute(raw_n), xd)
          let numerator = raw_n / divisor
          let denominator = xd / divisor
          let #(direct_n, direct_d) = case l == 0, r == 0 {
            True, True -> #(1, 1)
            True, False -> #(-1, 1)
            False, True -> #(-1, 1)
            False, False -> #({ 2 * i - l } * { 2 * i - r }, l * r)
          }
          let direct_ok =
            numerator * direct_d == direct_n * denominator
          let pair_ok =
            numerator * jd * qd * xd
            == { jn * qd * xd + qn * jd * xd - xn * jd * qd } * denominator
          let coverage_ok =
            numerator * b * d == { 2 * a - b } * { 2 * c - d } * denominator
          let canonical_ok =
            valid_signed_fraction(numerator, denominator)
            && { numerator != 0 || denominator == 1 }
          case direct_ok && pair_ok && coverage_ok && canonical_ok {
            False -> Error(discovery_19_interval_value.InvalidStream)
            True ->
              Ok(SignedPairAgreement(
                previous: previous,
                agreement_numerator: numerator,
                agreement_denominator: denominator,
              ))
          }
        }
      }
    }
  }
}
