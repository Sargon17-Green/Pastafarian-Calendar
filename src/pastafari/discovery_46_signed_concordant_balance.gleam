// Stadio 50 / DISCOVERY 46: kondiĉa signita konkorda ekvilibro.
import pastafari/bootstrap
import pastafari/discovery_19_interval_value
import pastafari/discovery_27_sum_bands
import pastafari/discovery_43_conditional_concordant_coverage
import pastafari/discovery_45_signed_discordant_balance

pub type ConcordantBalanceScore {
  NoConcordantPairs
  Fraction(numerator: Int, denominator: Int)
}

pub type SignedConcordantBalance {
  SignedConcordantBalance(
    previous: discovery_45_signed_discordant_balance.SignedDiscordantBalance,
    score: ConcordantBalanceScore,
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

pub fn dispatch_discovery_46(
  context: bootstrap.MonsterContext,
  requested_bowl_ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> Result(
  SignedConcordantBalance,
  discovery_19_interval_value.Discovery19Error,
) {
  case
    discovery_45_signed_discordant_balance.dispatch_discovery_45(
      context,
      requested_bowl_ids,
      left_bands,
      right_bands,
    )
  {
    Error(error) -> Error(error)
    Ok(previous) -> {
      let stage44 = previous.previous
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

      let raw_n = jn * qd - qn * jd
      let raw_d = jn * qd + qn * jd
      let both_empty = l == 0 && r == 0
      let exactly_one_empty = { l == 0 } != { r == 0 }
      let tt = case both_empty {
        True -> 1
        False -> i * i
      }
      let ff = case both_empty {
        True -> 0
        False -> { l - i } * { r - i }
      }
      let concordant_total = tt + ff
      let pair_total = case l == 0, r == 0 {
        True, True -> 1
        True, False -> r
        False, True -> l
        False, False -> l * r
      }
      let direct_ok =
        pair_total > 0
        && jn * pair_total == tt * jd
        && qn * pair_total == ff * qd
        && { tt - ff } * raw_d == raw_n * concordant_total
      let concordance_ok = case stage43.score {
        discovery_43_conditional_concordant_coverage.NoConcordantPairs ->
          raw_d == 0
          && jn == 0
          && qn == 0
          && exactly_one_empty
          && concordant_total == 0
        discovery_43_conditional_concordant_coverage.Fraction(sn, sd) ->
          valid_unit_fraction(sn, sd)
          && raw_d > 0
          && concordant_total > 0
          && sn * raw_d == jn * qd * sd
          && raw_n * sd == { 2 * sn - sd } * raw_d
      }

      case counts_ok && fractions_ok && direct_ok && concordance_ok {
        False -> Error(discovery_19_interval_value.InvalidStream)
        True ->
          case raw_d == 0 {
            True ->
              Ok(SignedConcordantBalance(
                previous: previous,
                score: NoConcordantPairs,
              ))
            False -> {
              let divisor = gcd(absolute(raw_n), raw_d)
              let numerator = raw_n / divisor
              let denominator = raw_d / divisor
              let canonical_ok =
                valid_signed_fraction(numerator, denominator)
                && numerator * concordant_total
                  == { tt - ff } * denominator
              case canonical_ok {
                False -> Error(discovery_19_interval_value.InvalidStream)
                True ->
                  Ok(SignedConcordantBalance(
                    previous: previous,
                    score: Fraction(
                      numerator: numerator,
                      denominator: denominator,
                    ),
                  ))
              }
            }
          }
      }
    }
  }
}
