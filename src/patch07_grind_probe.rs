//! Stage15 / PATCH07: sentinel-backed direct indexing.
use num_bigint::BigInt;

use crate::discovery07_grind_probe::{
    legacy_grind_row, observe_legacy_grind, GrindObservation, GrindRow, LEGACY_ROWS,
};
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

/// Physical index 0 is reserved; valid one-based ordinals map to slots 1..=11.
pub const SENTINEL: GrindRow = GrindRow(0, 0, 0, 0, u8::MAX);
pub const PATCHED_ROWS: [GrindRow; 12] = {
    let mut rows = [SENTINEL; 12];
    let mut i = 0;
    while i < LEGACY_ROWS.len() {
        rows[i + 1] = LEGACY_ROWS[i];
        i += 1;
    }
    rows
};

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("PATCH07: {message}"),
    }
}

pub fn corrected_grind_row(ordinal: usize) -> Result<GrindObservation, MonsterError> {
    if !(1..=11).contains(&ordinal) {
        return Err(invalid("ordinal outside 1..=11"));
    }
    Ok(GrindObservation {
        ordinal,
        physical_index: ordinal,
        row: Some(PATCHED_ROWS[ordinal]),
    })
}

pub struct GrindPatch07 {
    pub ordinal: usize,
}

impl PhaseHandler for GrindPatch07 {
    fn name(&self) -> &'static str {
        "PATCH07:SENTINEL-GRIND-INDEX"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.patch07_grind_observation.is_some()
            || context.metrics.get("patch07.applied") != 0
        {
            return Err(invalid("duplicate application"));
        }
        let legacy = legacy_grind_row(self.ordinal)?;
        if context.metrics.get("discovery07.grind.calls") != 1
            || context.metrics.get("patch06.applied") != 1
            || context.discovery07_grind_observation.as_ref() != Some(&legacy)
        {
            return Err(invalid("missing or inconsistent predecessor"));
        }
        let corrected = corrected_grind_row(self.ordinal)?;
        context.logs.push(format!(
            "PATCH07: ordinal={} physical_index={}",
            corrected.ordinal, corrected.physical_index
        ));
        context.patch07_grind_observation = Some(corrected);
        context.metrics.bump("patch07.applied");
        Ok(())
    }
}

pub fn observe_corrected_grind(
    calculation_day: BigInt,
    target_day: BigInt,
    ordinal: usize,
) -> Result<MonsterContext, MonsterError> {
    let mut context = observe_legacy_grind(calculation_day, target_day, ordinal)?;
    let handler = GrindPatch07 { ordinal };
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    handler.handle(&mut context)?;
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
