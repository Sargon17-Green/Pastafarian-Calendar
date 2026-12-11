#![forbid(unsafe_code)]

use pastafarian_calendar_rust_az::patch11_order_latch::{
    discovery12_fixed_next_bowl::old_next_bowl_fixed_name, latched_order_at_46,
    legacy_order_diagnostic, next_bowl_from_latch,
};
use pastafarian_calendar_rust_az::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH12: {message}"),
    }
}

/// Köhnə sabit xəritə yalnız diaqnostikaya yazılır.
pub fn next_bowl_query_patch12(
    context: &mut MonsterContext,
    queried_bowl_id: u8,
) -> Result<u8, MonsterError> {
    let latch =
        latched_order_at_46(context).ok_or_else(|| invalid("46-cı damcının latch-i yoxdur"))?;
    let observation = context
        .patch11_order_latch_observation
        .as_ref()
        .ok_or_else(|| invalid("PATCH11 müşahidəsi yoxdur"))?;
    if observation.latched_order != latch
        || observation.drop46_order != latch
        || observation.query_order != latch
        || observation.drop_ordinal != 46
        || observation.post_stir_orders.len() != 12
        || observation.post_stir_orders.last() != Some(&observation.final_legacy_order)
        || legacy_order_diagnostic(context) != Some(observation.final_legacy_order)
        || context.metrics.get("patch11.order_latch.calls") != 1
        || context.metrics.get("patch10.snapshot_stir.calls") != 1
        || context.metrics.get("discovery12.fixed_next_bowl.calls") != 0
        || context.metrics.get("patch12.latched_next_bowl.calls") != 0
    {
        return Err(invalid("sələf və ya həyat dövrü uyğun deyil"));
    }

    // Bütün yoxlamalar dəyişiklikdən əvvəl tamamlanır.
    let authoritative = next_bowl_from_latch(context, queried_bowl_id)?;
    let fixed = old_next_bowl_fixed_name(queried_bowl_id);
    context.diagnostics.push(format!(
        "PATCH12_LATCHED_NEXT_BOWL queried={} fixed_next={} authoritative={}",
        queried_bowl_id, fixed, authoritative
    ));
    context
        .logs
        .push("PATCH12: növbəti kasa dəyişməz latch sırasından seçildi");
    context.metrics.bump("patch12.latched_next_bowl.calls");
    Ok(authoritative)
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct LatchedNextBowlPatch12 {
    pub queried_bowl_id: u8,
}

impl LatchedNextBowlPatch12 {
    pub fn query(&self, context: &mut MonsterContext) -> Result<u8, MonsterError> {
        next_bowl_query_patch12(context, self.queried_bowl_id)
    }
}

impl PhaseHandler for LatchedNextBowlPatch12 {
    fn name(&self) -> &'static str {
        "PATCH12:LATCHED-NEXT-BOWL"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        self.query(context).map(|_| ())
    }
}
