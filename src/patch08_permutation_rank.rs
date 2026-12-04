//! Stage16 / PATCH08: preserve the explicit one-based -> zero-based rank chain.
use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::ToPrimitive;

use crate::discovery07_grind_probe::legacy_grind_row;
use crate::patch07_grind_probe::corrected_grind_row;
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH08: {message}"),
    }
}

/// Euclidean remainder: 0 <= result < divisor, including negative inputs.
fn regular_mod(value: &BigInt, divisor: &BigInt) -> Result<BigInt, MonsterError> {
    if divisor <= &BigInt::from(0u8) {
        return Err(invalid("modulus must be positive"));
    }
    Ok(value.mod_floor(divisor))
}

fn factorial(value: usize) -> usize {
    (1..=value).fold(1, |acc, next| acc * next)
}

/// Legacy zero-based lexicographic unrank. Valid input is exactly 0..=719.
pub fn old_permutation_unrank0(rank0: usize) -> Result<[u8; 6], MonsterError> {
    if rank0 >= 720 {
        return Err(invalid("legacy rank0 outside 0..=719"));
    }

    let mut remaining = vec![1u8, 2, 3, 4, 5, 6];
    let mut result = [0u8; 6];
    let mut residual = rank0;

    for position in 0..6 {
        let slots_left = 6 - position;
        let block = factorial(slots_left - 1);
        let q = residual / block;
        residual %= block;
        if q >= remaining.len() {
            return Err(invalid("factoradic digit outside remaining items"));
        }
        result[position] = remaining.remove(q);
    }

    if residual != 0 || !remaining.is_empty() {
        return Err(invalid("factoradic unrank did not consume rank and items"));
    }
    Ok(result)
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct PermutationOrderObservation {
    pub drop_value: BigInt,
    pub one_based_rank: BigInt,
    pub legacy_rank0: BigInt,
    pub order: [u8; 6],
}

/// Required chain is intentionally not algebraically collapsed:
/// oneBased = regularMod(drop - 1, 720) + 1
/// legacyRank0 = oneBased - 1
/// order = oldPermutationUnrank0(legacyRank0)
pub fn order_patch_from_value(
    drop_value: &BigInt,
) -> Result<PermutationOrderObservation, MonsterError> {
    let one = BigInt::from(1u8);
    let modulus = BigInt::from(720u16);

    let drop_minus_one = drop_value - &one;
    let one_based_rank = regular_mod(&drop_minus_one, &modulus)? + &one;
    let legacy_rank0 = &one_based_rank - &one;
    let rank0 = legacy_rank0
        .to_usize()
        .ok_or_else(|| invalid("normalized legacy rank0 is not representable"))?;
    let order = old_permutation_unrank0(rank0)?;

    Ok(PermutationOrderObservation {
        drop_value: drop_value.clone(),
        one_based_rank,
        legacy_rank0,
        order,
    })
}

pub struct PermutationPatch08 {
    pub drop_value: BigInt,
}

impl PhaseHandler for PermutationPatch08 {
    fn name(&self) -> &'static str {
        "PATCH08:ZERO-BASED-PERMUTATION-RANK"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.patch08_permutation_observation.is_some()
            || context.metrics.get("patch08.applied") != 0
        {
            return Err(invalid("duplicate application"));
        }
        if context.metrics.get("discovery07.grind.calls") != 1
            || context.metrics.get("patch06.applied") != 1
            || context.metrics.get("patch07.applied") != 1
        {
            return Err(invalid("missing predecessor metrics"));
        }

        let ordinal = context
            .patch07_grind_observation
            .as_ref()
            .ok_or_else(|| invalid("missing PATCH07 observation"))?
            .ordinal;
        let expected_legacy = legacy_grind_row(ordinal)?;
        let expected_corrected = corrected_grind_row(ordinal)?;
        if context.discovery07_grind_observation.as_ref() != Some(&expected_legacy)
            || context.patch07_grind_observation.as_ref() != Some(&expected_corrected)
        {
            return Err(invalid("inconsistent DISCOVERY07/PATCH07 predecessor"));
        }

        let observation = order_patch_from_value(&self.drop_value)?;
        context.logs.push(format!(
            "PATCH08: drop={} oneBased={} legacyRank0={} order={}",
            observation.drop_value,
            observation.one_based_rank,
            observation.legacy_rank0,
            observation
                .order
                .iter()
                .map(u8::to_string)
                .collect::<Vec<_>>()
                .join(",")
        ));
        context.patch08_permutation_observation = Some(observation);
        context.metrics.bump("patch08.applied");
        Ok(())
    }
}

/// Bounded Stage16 successor subroute after the accepted Stage15 PATCH07 probe.
pub fn observe_order_patch08(
    calculation_day: BigInt,
    target_day: BigInt,
    ordinal: usize,
    drop_value: BigInt,
) -> Result<MonsterContext, MonsterError> {
    let mut context =
        crate::patch07_grind_probe::observe_corrected_grind(calculation_day, target_day, ordinal)?;
    let handler = PermutationPatch08 { drop_value };
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    handler.handle(&mut context)?;
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
