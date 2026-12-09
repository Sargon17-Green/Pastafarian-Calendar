//! Mərhələ 18 / DISCOVERY09: sabit kasa mövqelərindən oxuyan köhnə tökmə yolu.
use num_bigint::BigInt;
use num_traits::ToPrimitive;

use crate::patch01_save::normative_save;
use crate::patch08_permutation_rank::{observe_order_patch08, old_permutation_unrank0};
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct FixedBowlPourObservation {
    pub drop_ordinal: usize,
    pub drop_value: BigInt,
    pub order: [u8; 6],
    pub fixed_bowl_ids: [u8; 3],
    pub pours: [BigInt; 6],
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("DISCOVERY09: {message}"),
    }
}

/// Legacy qüsuru qəsdən saxlanılır: ilk üç tökmə fiziki 1, 2, 3 kasasını oxuyur.
/// Sıra permutasiyası bu üç oxunuşa tətbiq edilmir; PATCH09 alias-ı burada yoxdur.
pub fn legacy_fixed_bowl_pours(
    drop_value: &BigInt,
    drop_ordinal: usize,
    stone_values: &[BigInt; 3],
    old_bowls: &[BigInt; 6],
) -> Result<[BigInt; 6], MonsterError> {
    if !(1..=46).contains(&drop_ordinal) {
        return Err(invalid("damcı sırası 1..=46 intervalında olmalıdır"));
    }

    let ordinal = BigInt::from(drop_ordinal);
    let square = drop_value * drop_value;

    let first_input = &square + (&stone_values[0] * &old_bowls[0]) + (BigInt::from(3u8) * &ordinal);
    let second_input =
        &square + (&stone_values[1] * &old_bowls[1]) + (BigInt::from(5u8) * &ordinal);
    let third_input = &square + (&stone_values[2] * &old_bowls[2]) + (BigInt::from(7u8) * &ordinal);

    let first = normative_save(&first_input);
    let second = normative_save(&second_input);
    let third = normative_save(&third_input);
    let zero = BigInt::from(0u8);

    Ok([first, second, third, zero.clone(), zero.clone(), zero])
}

pub struct LegacyFixedBowlPours09 {
    pub drop_ordinal: usize,
    pub stone_values: [BigInt; 3],
    pub old_bowls: [BigInt; 6],
}

impl PhaseHandler for LegacyFixedBowlPours09 {
    fn name(&self) -> &'static str {
        "DISCOVERY09:SABIT-KASA-TOKMELERI"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.discovery09_fixed_bowl_pours_observation.is_some()
            || context.metrics.get("discovery09.fixed_bowl_pours.calls") != 0
        {
            return Err(invalid("təkrar tətbiq"));
        }

        if context.metrics.get("discovery07.grind.calls") != 1
            || context.metrics.get("patch07.applied") != 1
            || context.metrics.get("patch08.applied") != 1
        {
            return Err(invalid("DISCOVERY07/PATCH07/PATCH08 sələf zənciri yoxdur"));
        }

        let predecessor = context
            .patch08_permutation_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH08 permutasiya müşahidəsi yoxdur"))?;

        let mut sorted_order = predecessor.order;
        sorted_order.sort_unstable();
        if sorted_order != [1, 2, 3, 4, 5, 6] {
            return Err(invalid("PATCH08 sırası 1..=6 permutasiyası deyil"));
        }

        let rank0 = predecessor
            .legacy_rank0
            .to_usize()
            .ok_or_else(|| invalid("PATCH08 legacyRank0 usize sahəsinə çevrilmir"))?;
        if old_permutation_unrank0(rank0)? != predecessor.order {
            return Err(invalid(
                "PATCH08 sırası öz dərəcə müşahidəsi ilə uyğun deyil",
            ));
        }

        let one = BigInt::from(1u8);
        let maximum_rank = BigInt::from(720u16);
        let maximum_rank0 = BigInt::from(719u16);
        let expected_rank0 = &predecessor.one_based_rank - &one;
        if predecessor.one_based_rank < one
            || predecessor.one_based_rank > maximum_rank
            || predecessor.legacy_rank0 < BigInt::from(0u8)
            || predecessor.legacy_rank0 > maximum_rank0
            || predecessor.legacy_rank0 != expected_rank0
        {
            return Err(invalid("PATCH08 dərəcə zənciri uyğunsuzdur"));
        }

        let pours = legacy_fixed_bowl_pours(
            &predecessor.drop_value,
            self.drop_ordinal,
            &self.stone_values,
            &self.old_bowls,
        )?;

        let observation = FixedBowlPourObservation {
            drop_ordinal: self.drop_ordinal,
            drop_value: predecessor.drop_value.clone(),
            order: predecessor.order,
            fixed_bowl_ids: [1, 2, 3],
            pours,
        };

        context.logs.push(format!(
            "DISCOVERY09: damcı={} sabit_kasalar=1,2,3 sıra={:?}",
            observation.drop_ordinal, observation.order
        ));
        context.discovery09_fixed_bowl_pours_observation = Some(observation);
        context.metrics.bump("discovery09.fixed_bowl_pours.calls");
        Ok(())
    }
}

/// PATCH08-dən sonrakı məhdud sələf marşrutu; normativ alias qəsdən əlavə edilmir.
pub fn observe_legacy_fixed_bowl_pours(
    calculation_day: BigInt,
    target_day: BigInt,
    grind_ordinal: usize,
    drop_value: BigInt,
    drop_ordinal: usize,
    stone_values: [BigInt; 3],
    old_bowls: [BigInt; 6],
) -> Result<MonsterContext, MonsterError> {
    let mut context =
        observe_order_patch08(calculation_day, target_day, grind_ordinal, drop_value)?;

    let handler = LegacyFixedBowlPours09 {
        drop_ordinal,
        stone_values,
        old_bowls,
    };
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    handler.handle(&mut context)?;
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
