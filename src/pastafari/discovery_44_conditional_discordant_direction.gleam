// Stadio 48 / DISCOVERY 44: kondiĉa malkonkorda direkto.
import pastafari/bootstrap
import pastafari/discovery_19_interval_value
import pastafari/discovery_27_sum_bands
import pastafari/discovery_43_conditional_concordant_coverage

pub type DiscordantDirectionScore {
  NoDiscordantPairs
  Fraction(numerator: Int, denominator: Int)
}

pub type ConditionalDiscordantDirection {
  ConditionalDiscordantDirection(
    previous: discovery_43_conditional_concordant_coverage.ConditionalConcordantCoverage,
    score: DiscordantDirectionScore,
  )
}

fn gcd(a: Int, b: Int) -> Int {
  case b == 0 {
    True -> a
    False -> gcd(b, a % b)
  }
}

fn valid_fraction(n: Int, d: Int) -> Bool {
  d > 0 && n >= 0 && n <= d && gcd(n, d) == 1
}

fn valid_coverage(n: Int, d: Int, count: Int, intersection: Int) -> Bool {
  valid_fraction(n, d)
  && case count == 0 {
    True -> intersection == 0 && n == 1 && d == 1
    False -> n * count == intersection * d
  }
}

pub fn dispatch_discovery_44(
  context: bootstrap.MonsterContext,
  requested_bowl_ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> Result(
  ConditionalDiscordantDirection,
  discovery_19_interval_value.Discovery19Error,
) {
  case
    discovery_43_conditional_concordant_coverage.dispatch_discovery_43(
      context,
      requested_bowl_ids,
      left_bands,
      right_bands,
    )
  {
    Error(error) -> Error(error)
    Ok(previous) -> {
      let mixed = previous.previous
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
        i >= 0
        && i <= l
        && i <= r
        && l + r - i <= t
        && base.combined_windows == l + r - i
      let fractions_ok =
        valid_coverage(a, b, l, i)
        && valid_coverage(c, d, r, i)
        && valid_fraction(jn, jd)
        && valid_fraction(qn, qd)
        && valid_fraction(xn, xd)
        && jn * b * d == a * c * jd
        && qn * b * d == { b - a } * { d - c } * qd
        && jn * qd * xd + qn * jd * xd + xn * jd * qd == jd * qd * xd
      let concordance_ok = case previous.score {
        discovery_43_conditional_concordant_coverage.NoConcordantPairs ->
          jn == 0 && qn == 0 && { l == 0 } != { r == 0 }
        discovery_43_conditional_concordant_coverage.Fraction(sn, sd) ->
          valid_fraction(sn, sd)
          && jn * qd + qn * jd > 0
          && sn * { jn * qd + qn * jd } == jn * qd * sd
      }
      case counts_ok && fractions_ok && concordance_ok {
        False -> Error(discovery_19_interval_value.InvalidStream)
        True -> {
          let raw_n = a * { d - c }
          let raw_d = raw_n + { b - a } * c
          let zero_case =
            { l == 0 && r == 0 }
            || { l > 0 && r > 0 && { i == 0 || { l == i && r == i } } }
          case xn * b * d == raw_d * xd {
            False -> Error(discovery_19_interval_value.InvalidStream)
            True ->
              case raw_d == 0 {
                True ->
                  case zero_case {
                    True ->
                      Ok(ConditionalDiscordantDirection(
                        previous: previous,
                        score: NoDiscordantPairs,
                      ))
                    False -> Error(discovery_19_interval_value.InvalidStream)
                  }
                False -> {
                  let divisor = gcd(raw_n, raw_d)
                  let n = raw_n / divisor
                  let den = raw_d / divisor
                  let counts_match = case l == 0, r == 0 {
                    True, False -> n == 1 && den == 1
                    False, True -> n == 0 && den == 1
                    False, False ->
                      n * { l + r - 2 * i } == { r - i } * den
                    _, _ -> False
                  }
                  case valid_fraction(n, den) && counts_match && !zero_case {
                    False -> Error(discovery_19_interval_value.InvalidStream)
                    True ->
                      Ok(ConditionalDiscordantDirection(
                        previous: previous,
                        score: Fraction(numerator: n, denominator: den),
                      ))
                  }
                }
              }
          }
        }
      }
    }
  }
}
