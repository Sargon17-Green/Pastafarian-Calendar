//! Mərhələ 19 — PATCH09: mövqeləri fiziki kasa identifikatorlarına yönəlt.
use num_bigint::BigInt;

use crate::discovery09_fixed_bowl_pours::{
    legacy_fixed_bowl_pours, observe_legacy_fixed_bowl_pours,
};
use crate::patch01_save::normative_save;
use crate::patch08_permutation_rank::order_patch_from_value;
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct BowlAliasObservation {
    pub drop_ordinal: usize,
    pub drop_value: BigInt,
    pub bowl_alias: [u8; 6],
    pub pours: [BigInt; 6],
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH09: {message}"),
    }
}

pub fn corrected_bowl_pours(
    drop_value: &BigInt,
    drop_ordinal: usize,
    stones: &[BigInt; 3],
    bowls: &[BigInt; 6],
    order: [u8; 6],
) -> Result<BowlAliasObservation, MonsterError> {
    if !(1..=46).contains(&drop_ordinal) {
        return Err(invalid("damcı sırası 1..=46 olmalıdır"));
    }
    let mut sorted = order;
    sorted.sort_unstable();
    if sorted != [1, 2, 3, 4, 5, 6] {
        return Err(invalid("kasa sırası etibarlı permutasiya deyil"));
    }
    let square = drop_value * drop_value;
    let ordinal = BigInt::from(drop_ordinal);
    let coefficients = [3u8, 5, 7];
    let mut pours = std::array::from_fn(|_| BigInt::from(0u8));
    for position in 0..3 {
        let bowl_index = usize::from(order[position] - 1);
        let input = &square
            + (&stones[position] * &bowls[bowl_index])
            + (BigInt::from(coefficients[position]) * &ordinal);
        pours[position] = normative_save(&input);
    }
    Ok(BowlAliasObservation {
        drop_ordinal,
        drop_value: drop_value.clone(),
        bowl_alias: order,
        pours,
    })
}

pub struct BowlAliasPatch09 {
    pub drop_ordinal: usize,
    pub stone_values: [BigInt; 3],
    pub old_bowls: [BigInt; 6],
}

impl PhaseHandler for BowlAliasPatch09 {
    fn name(&self) -> &'static str {
        "PATCH09:KASA-ALIASI"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.patch09_bowl_alias_observation.is_some()
            || context.metrics.get("patch09.applied") != 0
        {
            return Err(invalid("təkrar tətbiq"));
        }
        for key in [
            "discovery07.grind.calls",
            "patch07.applied",
            "patch08.applied",
            "discovery09.fixed_bowl_pours.calls",
        ] {
            if context.metrics.get(key) != 1 {
                return Err(invalid("natamam sələf zənciri"));
            }
        }
        let rank = context
            .patch08_permutation_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH08 müşahidəsi yoxdur"))?;
        let legacy = context
            .discovery09_fixed_bowl_pours_observation
            .as_ref()
            .ok_or_else(|| invalid("DISCOVERY09 müşahidəsi yoxdur"))?;
        if &order_patch_from_value(&rank.drop_value)? != rank
            || legacy.drop_value != rank.drop_value
            || legacy.order != rank.order
            || legacy.drop_ordinal != self.drop_ordinal
            || legacy.fixed_bowl_ids != [1, 2, 3]
        {
            return Err(invalid("sələf müşahidələri uyğun deyil"));
        }
        let expected_legacy = legacy_fixed_bowl_pours(
            &rank.drop_value,
            self.drop_ordinal,
            &self.stone_values,
            &self.old_bowls,
        )?;
        if legacy.pours != expected_legacy {
            return Err(invalid("tarixi tökmə müşahidəsi uyğun deyil"));
        }
        let observation = corrected_bowl_pours(
            &rank.drop_value,
            self.drop_ordinal,
            &self.stone_values,
            &self.old_bowls,
            rank.order,
        )?;
        context.logs.push(format!(
            "PATCH09: damcı={} kasa_aliası={:?}",
            observation.drop_ordinal, observation.bowl_alias
        ));
        context.patch09_bowl_alias_observation = Some(observation);
        context.metrics.bump("patch09.applied");
        Ok(())
    }
}

pub fn observe_bowl_alias_patch09(
    calculation_day: BigInt,
    target_day: BigInt,
    grind_ordinal: usize,
    drop_value: BigInt,
    drop_ordinal: usize,
    stone_values: [BigInt; 3],
    old_bowls: [BigInt; 6],
) -> Result<MonsterContext, MonsterError> {
    let mut context = observe_legacy_fixed_bowl_pours(
        calculation_day,
        target_day,
        grind_ordinal,
        drop_value,
        drop_ordinal,
        stone_values.clone(),
        old_bowls.clone(),
    )?;
    let handler = BowlAliasPatch09 {
        drop_ordinal,
        stone_values,
        old_bowls,
    };
    handler.handle(&mut context)?;
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
