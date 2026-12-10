//! Stage21 / PATCH10: bütün mövqeləri dəyişməz başlanğıc kasalardan hesabla.
use num_bigint::BigInt;

use crate::discovery09_fixed_bowl_pours::legacy_fixed_bowl_pours;
use crate::patch01_save::normative_save;
use crate::patch08_permutation_rank::order_patch_from_value;
use crate::patch09_bowl_alias::{corrected_bowl_pours, observe_bowl_alias_patch09};
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct SnapshotStirInput {
    pub stones: [BigInt; 5],
    pub bowls: [BigInt; 6],
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct SnapshotStirObservation {
    pub drop_ordinal: usize,
    pub drop_value: BigInt,
    pub stones: [BigInt; 5],
    pub alias: [u8; 6],
    pub pours: [BigInt; 6],
    pub before: [BigInt; 6],
    pub after: [BigInt; 6],
    pub positions: [BigInt; 6],
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH10: {message}"),
    }
}

fn first_three(stones: &[BigInt; 5]) -> [BigInt; 3] {
    std::array::from_fn(|position| stones[position].clone())
}

/// Altı nəticəni yalnız başlanğıc nüsxəsindən hesablayır; fiziki kasalar sonda yazılır.
pub fn snapshot_stir(
    drop_value: &BigInt,
    drop_ordinal: usize,
    stones: &[BigInt; 5],
    bowls: &[BigInt; 6],
    alias: [u8; 6],
    pours: &[BigInt; 6],
) -> Result<SnapshotStirObservation, MonsterError> {
    if !(1..=46).contains(&drop_ordinal) {
        return Err(invalid("damcı sırası 1..=46 olmalıdır"));
    }

    let mut sorted_alias = alias;
    sorted_alias.sort_unstable();
    if sorted_alias != [1, 2, 3, 4, 5, 6] {
        return Err(invalid("kasa aliası 1..=6 permutasiyası deyil"));
    }

    let expected_pours =
        corrected_bowl_pours(drop_value, drop_ordinal, &first_three(stones), bowls, alias)?;
    if &expected_pours.pours != pours {
        return Err(invalid("tökmələr PATCH09 müşahidəsi ilə uyğun deyil"));
    }

    let vault_old = bowls.clone();
    let positions = std::array::from_fn(|position| {
        let bowl = usize::from(alias[position] - 1);
        let left = usize::from(alias[(position + 5) % 6] - 1);
        let right = usize::from(alias[(position + 1) % 6] - 1);
        let stone = [0usize, 1, 2, 3, 4, 0][position];

        let sum = &vault_old[bowl]
            + (BigInt::from(2u8) * &vault_old[left])
            + (BigInt::from(3u8) * &vault_old[right])
            + &pours[position]
            + drop_value
            + &stones[stone];
        let raw = (&sum * &sum)
            + (BigInt::from(5u8) * &vault_old[left] * &vault_old[right])
            + BigInt::from(drop_ordinal * (position + 1));
        normative_save(&raw)
    });

    let mut after = vault_old.clone();
    for position in 0..6 {
        let bowl = usize::from(alias[position] - 1);
        after[bowl] = positions[position].clone();
    }

    Ok(SnapshotStirObservation {
        drop_ordinal,
        drop_value: drop_value.clone(),
        stones: stones.clone(),
        alias,
        pours: pours.clone(),
        before: vault_old,
        after,
        positions,
    })
}

pub struct SnapshotStirPatch10 {
    pub drop_ordinal: usize,
    pub stones: [BigInt; 5],
    pub old_bowls: [BigInt; 6],
}

impl PhaseHandler for SnapshotStirPatch10 {
    fn name(&self) -> &'static str {
        "PATCH10:SABIT-SNAPSHOT-QARISDIRMA"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.patch10_snapshot_stir_observation.is_some()
            || context.metrics.get("patch10.snapshot_stir.calls") != 0
        {
            return Err(invalid("təkrar tətbiq"));
        }
        if context.discovery10_in_place_stir_observation.is_some()
            || context.metrics.get("discovery10.in_place_stir.calls") != 0
        {
            return Err(invalid(
                "Stage20 yerində yazma müşahidəsi ilə qarışdırmaq olmaz",
            ));
        }

        let input = context
            .patch10_snapshot_stir_input
            .as_ref()
            .ok_or_else(|| invalid("PATCH10 giriş snapshotı yoxdur"))?;
        if &input.stones != &self.stones || &input.bowls != &self.old_bowls {
            return Err(invalid(
                "PATCH10 giriş snapshotı handler girişləri ilə uyğun deyil",
            ));
        }

        for key in [
            "discovery07.grind.calls",
            "patch07.applied",
            "patch08.applied",
            "discovery09.fixed_bowl_pours.calls",
            "patch09.applied",
        ] {
            if context.metrics.get(key) != 1 {
                return Err(invalid("sələf sayğacları natamam və ya təkrardır"));
            }
        }

        let rank = context
            .patch08_permutation_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH08 dərəcə müşahidəsi yoxdur"))?;
        let legacy = context
            .discovery09_fixed_bowl_pours_observation
            .as_ref()
            .ok_or_else(|| invalid("DISCOVERY09 sabit-kasa müşahidəsi yoxdur"))?;
        let patch = context
            .patch09_bowl_alias_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH09 alias müşahidəsi yoxdur"))?;

        if &order_patch_from_value(&rank.drop_value)? != rank
            || legacy.drop_value != rank.drop_value
            || legacy.order != rank.order
            || legacy.drop_ordinal != self.drop_ordinal
            || legacy.fixed_bowl_ids != [1, 2, 3]
        {
            return Err(invalid(
                "PATCH08/DISCOVERY09 sələf müşahidələri uyğun deyil",
            ));
        }

        let stones = first_three(&self.stones);
        let expected_legacy = legacy_fixed_bowl_pours(
            &rank.drop_value,
            self.drop_ordinal,
            &stones,
            &self.old_bowls,
        )?;
        if legacy.pours != expected_legacy {
            return Err(invalid("DISCOVERY09 tökmələri girişlərlə uyğun deyil"));
        }

        let expected_patch = corrected_bowl_pours(
            &rank.drop_value,
            self.drop_ordinal,
            &stones,
            &self.old_bowls,
            rank.order,
        )?;
        if patch != &expected_patch {
            return Err(invalid("PATCH09 alias və tökmələri girişlərlə uyğun deyil"));
        }

        let observation = snapshot_stir(
            &rank.drop_value,
            self.drop_ordinal,
            &self.stones,
            &self.old_bowls,
            patch.bowl_alias,
            &patch.pours,
        )?;

        context.logs.push(format!(
            "PATCH10: damcı={} altı mövqe sabit başlanğıc kasalardan hesablandı",
            observation.drop_ordinal
        ));
        context.patch10_snapshot_stir_observation = Some(observation);
        context.metrics.bump("patch10.snapshot_stir.calls");
        Ok(())
    }
}

/// Stage19 sələf zəncirindən sonra ayrıca QA-only PATCH10 yolunu işə salır.
pub fn observe_snapshot_stir(
    calculation_day: BigInt,
    target_day: BigInt,
    grind_ordinal: usize,
    drop_value: BigInt,
    drop_ordinal: usize,
    stones: [BigInt; 5],
    old_bowls: [BigInt; 6],
) -> Result<MonsterContext, MonsterError> {
    let mut context = observe_bowl_alias_patch09(
        calculation_day,
        target_day,
        grind_ordinal,
        drop_value,
        drop_ordinal,
        first_three(&stones),
        old_bowls.clone(),
    )?;
    context.patch10_snapshot_stir_input = Some(SnapshotStirInput {
        stones: stones.clone(),
        bowls: old_bowls.clone(),
    });
    let handler = SnapshotStirPatch10 {
        drop_ordinal,
        stones,
        old_bowls,
    };
    handler.handle(&mut context)?;
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
