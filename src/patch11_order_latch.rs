//! Stage23 / PATCH11: 46-cı damcının sırasını dəyişməz saxla.
use crate::patch08_permutation_rank::order_patch_from_value;
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct OrderLatchObservation {
    pub drop_ordinal: usize,
    pub drop46_order: [u8; 6],
    pub latched_order: [u8; 6],
    pub post_stir_orders: Vec<[u8; 6]>,
    pub final_legacy_order: [u8; 6],
    pub query_order: [u8; 6],
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH11: {message}"),
    }
}

fn valid_order(order: &[u8; 6]) -> bool {
    let mut sorted = *order;
    sorted.sort_unstable();
    sorted == [1, 2, 3, 4, 5, 6]
}

/// 46-cı damcıdan sonra, on iki qarışdırmadan əvvəl ayrıca sıra nüsxəsi yaradır.
#[derive(Clone, Debug)]
pub struct OrderLatchPatch11 {
    pub drop_ordinal: usize,
    pub post_stir_orders: Vec<[u8; 6]>,
}

impl PhaseHandler for OrderLatchPatch11 {
    fn name(&self) -> &'static str {
        "PATCH11:46-CI-DAMCI-SIRASININ-LATCH-I"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if self.drop_ordinal != 46 {
            return Err(invalid("yalnız 46-cı damcının sırası saxlanıla bilər"));
        }
        if context.order_at_46_latch.is_some()
            || context.post_stir_order_diagnostic.is_some()
            || context.patch11_order_latch_observation.is_some()
            || context.metrics.get("patch11.order_latch.calls") != 0
        {
            return Err(invalid("latch təkrar tətbiq edilə bilməz"));
        }
        if context.discovery10_in_place_stir_observation.is_some()
            || context.metrics.get("discovery10.in_place_stir.calls") != 0
        {
            return Err(invalid(
                "Stage20 yerində yazma müşahidəsi ilə qarışdırmaq olmaz",
            ));
        }
        if self.post_stir_orders.len() != 12 {
            return Err(invalid("dəqiq 12 sonrakı qarışdırma sırası tələb olunur"));
        }
        if self
            .post_stir_orders
            .iter()
            .any(|order| !valid_order(order))
        {
            return Err(invalid(
                "sonrakı qarışdırma sıralarından biri 1..=6 permutasiyası deyil",
            ));
        }

        for key in [
            "discovery07.grind.calls",
            "patch07.applied",
            "patch08.applied",
            "discovery09.fixed_bowl_pours.calls",
            "patch09.applied",
            "patch10.snapshot_stir.calls",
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
        let snapshot = context
            .patch10_snapshot_stir_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH10 snapshot müşahidəsi yoxdur"))?;
        let input = context
            .patch10_snapshot_stir_input
            .as_ref()
            .ok_or_else(|| invalid("PATCH10 giriş snapshotı yoxdur"))?;

        if !valid_order(&rank.order)
            || &order_patch_from_value(&rank.drop_value)? != rank
            || legacy.drop_value != rank.drop_value
            || legacy.order != rank.order
            || legacy.drop_ordinal != 46
            || legacy.fixed_bowl_ids != [1, 2, 3]
            || patch.bowl_alias != rank.order
            || snapshot.drop_ordinal != 46
            || snapshot.drop_value != rank.drop_value
            || snapshot.alias != rank.order
            || snapshot.pours != patch.pours
            || snapshot.stones != input.stones
            || snapshot.before != input.bowls
        {
            return Err(invalid("PATCH08–PATCH10 sələf müşahidələri uyğun deyil"));
        }

        // Latch köhnə dəyişən qarışdırılmamışdan əvvəl bir dəfə yazılır.
        let drop46_order = rank.order;
        let latched_order = drop46_order;
        context.order_at_46_latch = Some(latched_order);

        // Legacy davranış saxlanılır: hər post-stir addımı dəyişən sıranı əvəz edir.
        let mut legacy_order = drop46_order;
        for order in &self.post_stir_orders {
            legacy_order = *order;
            context.post_stir_order_diagnostic = Some(legacy_order);
        }

        context.patch11_order_latch_observation = Some(OrderLatchObservation {
            drop_ordinal: 46,
            drop46_order,
            latched_order,
            post_stir_orders: self.post_stir_orders.clone(),
            final_legacy_order: legacy_order,
            query_order: latched_order,
        });
        context.logs.push(
            "PATCH11: 46-cı damcının sırası on iki post-stir addımından əvvəl ayrıca saxlanıldı."
                .to_owned(),
        );
        context.metrics.bump("patch11.order_latch.calls");
        Ok(())
    }
}

/// Dəyişməz 46-cı damcı sırasının nüsxəsini qaytarır.
pub fn latched_order_at_46(context: &MonsterContext) -> Option<[u8; 6]> {
    context.order_at_46_latch
}

/// Köhnə dəyişənin son post-stir sırasını diaqnostika üçün qaytarır.
pub fn legacy_order_diagnostic(context: &MonsterContext) -> Option<[u8; 6]> {
    context.post_stir_order_diagnostic
}

/// Növbəti kasa seçimini yalnız dəyişməz latch-dən hesablayır.
pub fn next_bowl_from_latch(
    context: &MonsterContext,
    queried_bowl_id: u8,
) -> Result<u8, MonsterError> {
    if !(1..=6).contains(&queried_bowl_id) {
        return Err(invalid("soruşulan kasa identifikatoru 1..=6 olmalıdır"));
    }
    let order = latched_order_at_46(context)
        .ok_or_else(|| invalid("46-cı damcı üçün latch hələ yaradılmayıb"))?;
    if !valid_order(&order) {
        return Err(invalid("saxlanmış latch etibarlı permutasiya deyil"));
    }
    let position = order
        .iter()
        .position(|&bowl_id| bowl_id == queried_bowl_id)
        .ok_or_else(|| invalid("soruşulan kasa latch-də yoxdur"))?;
    Ok(order[(position + 1) % 6])
}

/// Stage24 / DISCOVERY12: sabit kasa ID-si üzrə köhnə növbəti-kasa yolu.
pub mod discovery12_fixed_next_bowl {
    use super::{latched_order_at_46, valid_order};
    use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

    fn invalid(message: &str) -> MonsterError {
        MonsterError {
            code: MonsterErrorCode::InvalidState,
            message: format!("DISCOVERY12: {message}"),
        }
    }

    /// Köhnə qayda: kasa ID-si 6-dırsa 1, əks halda ID + 1.
    ///
    /// Bu funksiya qəsdən order_at_46_latch sırasını nəzərə almır.
    pub fn old_next_bowl_fixed_name(id: u8) -> u8 {
        if id == 6 {
            1
        } else {
            id + 1
        }
    }

    /// Stage24-ün faktiki sorğu yolu. Latch yalnız predecessor-un hazır
    /// olduğunu yoxlamaq və müşahidə izinə yazmaq üçün oxunur; seçim isə
    /// köhnə sabit ID qaydasından edilir.
    pub fn next_bowl_query_discovery12(
        context: &mut MonsterContext,
        queried_bowl_id: u8,
    ) -> Result<u8, MonsterError> {
        if !(1..=6).contains(&queried_bowl_id) {
            return Err(invalid("sorğu kasa ID-si 1..=6 aralığında olmalıdır"));
        }

        let latch = latched_order_at_46(context)
            .ok_or_else(|| invalid("46-cı damcı sırası əvvəlcədən latch edilməyib"))?;
        if !valid_order(&latch) {
            return Err(invalid("latch sırası 1..=6 permutasiyası deyil"));
        }

        let observation = context
            .patch11_order_latch_observation
            .as_ref()
            .ok_or_else(|| invalid("PATCH11 müşahidəsi yoxdur"))?;

        if observation.latched_order != latch
            || observation.query_order != latch
            || observation.post_stir_orders.len() != 12
            || context.post_stir_order_diagnostic != Some(observation.final_legacy_order)
            || context.metrics.get("patch11.order_latch.calls") != 1
            || context.metrics.get("patch10.snapshot_stir.calls") != 1
        {
            return Err(invalid(
                "PATCH11 predecessor müşahidəsi və sayğacları uyğun gəlmir",
            ));
        }

        if context.metrics.get("discovery12.fixed_next_bowl.calls") != 0 {
            return Err(invalid(
                "sabit-ID sorğusu eyni kontekstdə yalnız bir dəfə icra edilə bilər",
            ));
        }

        let fixed_next = old_next_bowl_fixed_name(queried_bowl_id);
        let latch_text = latch
            .iter()
            .map(u8::to_string)
            .collect::<Vec<_>>()
            .join(",");

        context.diagnostics.push(format!(
            "DISCOVERY12_FIXED_NEXT_BOWL queried={} fixed_next={} order_at_46_latch={}",
            queried_bowl_id, fixed_next, latch_text
        ));
        context
            .logs
            .push("DISCOVERY12: növbəti kasa köhnə sabit ID qaydası ilə seçildi");
        context.metrics.bump("discovery12.fixed_next_bowl.calls");
        Ok(fixed_next)
    }

    #[derive(Clone, Debug, PartialEq, Eq)]
    pub struct Discovery12FixedNextBowl {
        pub queried_bowl_id: u8,
    }

    impl Discovery12FixedNextBowl {
        pub fn query(&self, context: &mut MonsterContext) -> Result<u8, MonsterError> {
            next_bowl_query_discovery12(context, self.queried_bowl_id)
        }
    }

    impl PhaseHandler for Discovery12FixedNextBowl {
        fn name(&self) -> &'static str {
            "DISCOVERY12:SABIT-ID-NEXT-BOWL"
        }

        fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
            self.query(context).map(|_| ())
        }
    }
}
