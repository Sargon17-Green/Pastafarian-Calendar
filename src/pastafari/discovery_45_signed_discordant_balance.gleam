// Stadio 49 / DISCOVERY 45: kondiĉa signita malkonkorda ekvilibro.
import pastafari/bootstrap
import pastafari/discovery_19_interval_value
import pastafari/discovery_27_sum_bands
import pastafari/discovery_43_conditional_concordant_coverage
import pastafari/discovery_44_conditional_discordant_direction

pub type DiscordantBalanceScore {
  NoDiscordantPairs
  Fraction(numerator: Int, denominator: Int)
}

pub type SignedDiscordantBalance {
  SignedDiscordantBalance(
    previous: discovery_44_conditional_discordant_direction.ConditionalDiscordantDirection,
    score: DiscordantBalanceScore,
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

pub fn dispatch_discovery_45(
  context: bootstrap.MonsterContext,
  requested_bowl_ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> Result(
  SignedDiscordantBalance,
  discovery_19_interval_value.Discovery19Error,
) {
  case
    discovery_44_conditional_discordant_direction.dispatch_discovery_44(
      context,
      requested_bowl_ids,
      left_bands,
      right_bands,
    )
  {
    Error(error) -> Error(error)
    Ok(previous) -> {
      let stage43 = previous.previous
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
        i >= 0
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
      let concordance_ok = case stage43.score {
        discovery_43_conditional_concordant_coverage.NoConcordantPairs ->
          jn == 0 && qn == 0 && { l == 0 } != { r == 0 }
        discovery_43_conditional_concordant_coverage.Fraction(sn, sd) ->
          valid_unit_fraction(sn, sd)
          && jn * qd + qn * jd > 0
          && sn * { jn * qd + qn * jd } == jn * qd * sd
      }
      let forward_numerator = a * { d - c }
      let backward_numerator = { b - a } * c
      let discordant_denominator = forward_numerator + backward_numerator
      let signed_numerator = forward_numerator - backward_numerator
      let zero_case =
        { l == 0 && r == 0 }
        || { l > 0 && r > 0 && { i == 0 || { l == i && r == i } } }
      let direction_score_ok = case previous.score {
        discovery_44_conditional_discordant_direction.NoDiscordantPairs ->
          discordant_denominator == 0 && zero_case
        discovery_44_conditional_discordant_direction.Fraction(n, den) -> {
          let counts_match = case l == 0, r == 0 {
            True, False -> n == 1 && den == 1
            False, True -> n == 0 && den == 1
            False, False -> n * { l + r - 2 * i } == { r - i } * den
            _, _ -> False
          }
          valid_unit_fraction(n, den)
          && discordant_denominator > 0
          && n * discordant_denominator == forward_numerator * den
          && counts_match
          && !zero_case
        }
      }
      let mixed_ok = xn * b * d == discordant_denominator * xd
      case
        counts_ok
        && fractions_ok
        && concordance_ok
        && direction_score_ok
        && mixed_ok
      {
        False -> Error(discovery_19_interval_value.InvalidStream)
        True ->
          case discordant_denominator == 0 {
            True ->
              Ok(SignedDiscordantBalance(
                previous: previous,
                score: NoDiscordantPairs,
              ))
            False -> {
              let divisor =
                gcd(absolute(signed_numerator), discordant_denominator)
              let numerator = signed_numerator / divisor
              let denominator = discordant_denominator / divisor
              let counts_match = case l == 0, r == 0 {
                True, True -> False
                True, False -> numerator == 1 && denominator == 1
                False, True -> numerator == 0 - 1 && denominator == 1
                False, False ->
                  numerator * { l + r - 2 * i } == { r - l } * denominator
              }
              let previous_relation = case previous.score {
                discovery_44_conditional_discordant_direction.NoDiscordantPairs ->
                  False
                discovery_44_conditional_discordant_direction.Fraction(n, den) ->
                  numerator * den == { 2 * n - den } * denominator
              }
              case
                valid_signed_fraction(numerator, denominator)
                && counts_match
                && previous_relation
                && !zero_case
              {
                False -> Error(discovery_19_interval_value.InvalidStream)
                True ->
                  Ok(SignedDiscordantBalance(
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
