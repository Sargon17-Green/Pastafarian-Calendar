//! Stage14 / DISCOVERY07: one-based ordinal applied directly to a zero-based table.
use num_bigint::BigInt;

use crate::discovery06_prior_probe::PriorOutcome;
use crate::patch06_prior_probe::observe_corrected_prior;
use crate::{MonsterContext, MonsterError, MonsterErrorCode, PhaseHandler};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct GrindRow(pub u8, pub u8, pub u8, pub u8, pub u8);

pub(crate) const LEGACY_ROWS: [GrindRow; 11] = [
    GrindRow(3, 5, 7, 11, 0),
    GrindRow(5, 7, 11, 13, 1),
    GrindRow(7, 11, 13, 17, 2),
    GrindRow(11, 13, 17, 19, 3),
    GrindRow(13, 17, 19, 23, 4),
    GrindRow(17, 19, 23, 29, 0),
    GrindRow(19, 23, 29, 31, 1),
    GrindRow(23, 29, 31, 37, 2),
    GrindRow(29, 31, 37, 41, 3),
    GrindRow(31, 37, 41, 43, 4),
    GrindRow(37, 41, 43, 47, 0),
];

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct GrindObservation {
    pub ordinal: usize,
    pub physical_index: usize,
    pub row: Option<GrindRow>,
}

fn invalid(message: &str) -> MonsterError {
    MonsterError {
        code: MonsterErrorCode::InvalidState,
        message: format!("DISCOVERY07: {message}"),
    }
}

/// No sentinel or index correction: index 11 is deliberately missing.
pub fn legacy_grind_row(ordinal: usize) -> Result<GrindObservation, MonsterError> {
    if !(1..=11).contains(&ordinal) {
        return Err(invalid("ordinal outside 1..=11"));
    }
    Ok(GrindObservation {
        ordinal,
        physical_index: ordinal,
        row: LEGACY_ROWS.get(ordinal).copied(),
    })
}

pub struct LegacyGrindDiscovery07 {
    pub ordinal: usize,
}

impl PhaseHandler for LegacyGrindDiscovery07 {
    fn name(&self) -> &'static str {
        "DISCOVERY07:DIRECT-GRIND-INDEX"
    }

    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        if context.discovery07_grind_observation.is_some()
            || context.metrics.get("discovery07.grind.calls") != 0
        {
            return Err(invalid("duplicate application"));
        }
        if context.metrics.get("patch06.applied") != 1
            || !matches!(
                context
                    .patch06_prior_observation
                    .as_ref()
                    .map(|p| &p.outcome),
                Some(PriorOutcome::Visible(_))
            )
        {
            return Err(invalid("missing corrected predecessor"));
        }
        let observed = legacy_grind_row(self.ordinal)?;
        context.logs.push(format!(
            "DISCOVERY07: ordinal={} physical_index={}",
            observed.ordinal, observed.physical_index
        ));
        context.discovery07_grind_observation = Some(observed);
        context.metrics.bump("discovery07.grind.calls");
        Ok(())
    }
}

/// Bounded successor subroute after PATCH06, not the full visible-drop builder.
pub fn observe_legacy_grind(
    calculation_day: BigInt,
    target_day: BigInt,
    ordinal: usize,
) -> Result<MonsterContext, MonsterError> {
    let mut context = observe_corrected_prior(calculation_day, target_day, Vec::new(), 1, 1)?;
    let handler = LegacyGrindDiscovery07 { ordinal };
    context.previous_handler = context.current_handler.take();
    context.current_handler = Some(handler.name().to_owned());
    context.branch_trace.push(handler.name().to_owned());
    handler.handle(&mut context)?;
    context.metrics.bump("dispatcher.handler.completed");
    Ok(context)
}
