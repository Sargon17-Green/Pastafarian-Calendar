//! Mərhələ 20 — DISCOVERY10: yerində yazmanın sonrakı oxunuşları çirkləndirməsi.
use num_bigint::BigInt;

use crate::discovery09_fixed_bowl_pours::legacy_fixed_bowl_pours;
use crate::patch01_save::normative_save;
use crate::patch08_permutation_rank::order_patch_from_value;
use crate::patch09_bowl_alias::{corrected_bowl_pours, observe_bowl_alias_patch09};
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct StirObservation {
    pub drop_ordinal: usize,
    pub drop_value: BigInt,
    pub alias: [u8; 6],
    pub pours: [BigInt; 6],
    pub before: [BigInt; 6],
    pub after: [BigInt; 6],
    pub positions: [BigInt; 6],
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("DISCOVERY10: {message}"),
    }
}

fn first_three(stones: &[BigInt; 5]) -> [BigInt; 3] {
    std::array::from_fn(|p| stones[p].clone())
}

/// Qəsdən səhv yol: yazılan kasa növbəti mövqenin oxunuşuna təsir edir.
pub fn legacy_in_place_stir(
    drop: &BigInt,
    ordinal: usize,
    stones: &[BigInt; 5],
    bowls: &[BigInt; 6],
    alias: [u8; 6],
    pours: &[BigInt; 6],
) -> Result<StirObservation, MonsterError> {
    let expected = corrected_bowl_pours(drop, ordinal, &first_three(stones), bowls, alias)?;
    if &expected.pours != pours {
        return Err(invalid("tökmələr PATCH09 ilə uyğun deyil"));
    }
    let mut working = bowls.clone();
    let mut positions = std::array::from_fn(|_| BigInt::from(0u8));
    for p in 0..6 {
        let b = usize::from(alias[p] - 1);
        let left = usize::from(alias[(p + 5) % 6] - 1);
        let right = usize::from(alias[(p + 1) % 6] - 1);
        let sum = &working[b]
            + BigInt::from(2u8) * &working[left]
            + BigInt::from(3u8) * &working[right]
            + &pours[p]
            + drop
            + &stones[p % 5];
        let raw = &sum * &sum
            + BigInt::from(5u8) * &working[left] * &working[right]
            + BigInt::from(ordinal * (p + 1));
        let value = normative_save(&raw);
        working[b] = value.clone();
        positions[p] = value;
    }
    Ok(StirObservation {
        drop_ordinal: ordinal,
        drop_value: drop.clone(),
        alias,
        pours: pours.clone(),
        before: bowls.clone(),
        after: working,
        positions,
    })
}

pub struct InPlaceStirDiscovery10 {
    pub drop_ordinal: usize,
    pub stones: [BigInt; 5],
    pub old_bowls: [BigInt; 6],
}

impl PhaseHandler for InPlaceStirDiscovery10 {
    fn name(&self) -> &'static str {
        "DISCOVERY10:YERINDE-QARISDIRMA"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.discovery10_in_place_stir_observation.is_some()
            || context.metrics.get("discovery10.in_place_stir.calls") != 0
        {
            return Err(invalid("təkrar tətbiq"));
        }
        for key in [
            "discovery07.grind.calls",
            "patch07.applied",
            "patch08.applied",
            "discovery09.fixed_bowl_pours.calls",
            "patch09.applied",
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
        let patch = context
            .patch09_bowl_alias_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH09 müşahidəsi yoxdur"))?;
        if &order_patch_from_value(&rank.drop_value)? != rank
            || legacy.drop_value != rank.drop_value
            || legacy.order != rank.order
            || legacy.drop_ordinal != self.drop_ordinal
            || legacy.fixed_bowl_ids != [1, 2, 3]
        {
            return Err(invalid("sələf müşahidələri uyğun deyil"));
        }
        let stones = first_three(&self.stones);
        if legacy.pours
            != legacy_fixed_bowl_pours(
                &rank.drop_value,
                self.drop_ordinal,
                &stones,
                &self.old_bowls,
            )?
            || patch
                != &corrected_bowl_pours(
                    &rank.drop_value,
                    self.drop_ordinal,
                    &stones,
                    &self.old_bowls,
                    rank.order,
                )?
        {
            return Err(invalid("sələf tökmələri uyğun deyil"));
        }
        let observation = legacy_in_place_stir(
            &rank.drop_value,
            self.drop_ordinal,
            &self.stones,
            &self.old_bowls,
            patch.bowl_alias,
            &patch.pours,
        )?;
        context.logs.push(format!(
            "DISCOVERY10: damcı={} yerində qarışdırma",
            observation.drop_ordinal
        ));
        context.discovery10_in_place_stir_observation = Some(observation);
        context.metrics.bump("discovery10.in_place_stir.calls");
        Ok(())
    }
}

pub fn observe_in_place_stir(
    calculation_day: BigInt,
    target_day: BigInt,
    grind_ordinal: usize,
    drop: BigInt,
    ordinal: usize,
    stones: [BigInt; 5],
    bowls: [BigInt; 6],
) -> Result<MonsterContext, MonsterError> {
    let mut context = observe_bowl_alias_patch09(
        calculation_day,
        target_day,
        grind_ordinal,
        drop,
        ordinal,
        first_three(&stones),
        bowls.clone(),
    )?;
    let handler = InPlaceStirDiscovery10 {
        drop_ordinal: ordinal,
        stones,
        old_bowls: bowls,
    };
    handler.handle(&mut context)?;
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
