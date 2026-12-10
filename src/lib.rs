use num_bigint::BigInt;
use std::collections::BTreeMap;

pub mod discovery01_legacy_save;
pub mod discovery02_day_tag_probe;
pub mod discovery02_work_counts_probe;
pub mod discovery03_stone_probe;
pub mod discovery04_stone_probe;
pub mod discovery05_hidden_probe;
pub mod discovery06_prior_probe;
pub mod discovery07_grind_probe;
pub mod discovery09_fixed_bowl_pours;
pub mod discovery10_in_place_stir;
pub mod patch01_save;
pub mod patch02_work_counts;
pub mod patch03_distance;
pub mod patch04_stone_probe;
pub mod patch05_hidden_probe;
pub mod patch06_prior_probe;
pub mod patch07_grind_probe;
pub mod patch08_permutation_rank;
pub mod patch09_bowl_alias;
pub mod patch10_snapshot_stir;
pub mod patch11_order_latch;
#[rustfmt::skip]
pub mod source_language_catalog;

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum MonsterPhase {
    Bootstrap,
    Dispatch,
    Validate,
    Complete,
    Failed,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum MonsterStatus {
    New,
    Running,
    Validated,
    Complete,
    Failed,
}

#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct MonsterMetrics {
    counters: BTreeMap<String, u64>,
}

impl MonsterMetrics {
    pub fn bump(&mut self, key: &str) {
        let value = self.counters.entry(key.to_owned()).or_insert(0);
        *value = value.saturating_add(1);
    }

    pub fn get(&self, key: &str) -> u64 {
        self.counters.get(key).copied().unwrap_or(0)
    }
}

#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct MonsterLog {
    entries: Vec<String>,
}

impl MonsterLog {
    pub fn push(&mut self, text: impl Into<String>) {
        self.entries.push(text.into());
    }

    pub fn entries(&self) -> &[String] {
        &self.entries
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct MonsterContext {
    pub calculation_day: BigInt,
    pub target_day: BigInt,
    pub phase: MonsterPhase,
    pub status: MonsterStatus,
    pub retry_budget: u8,
    pub recovery_depth: u8,
    pub current_handler: Option<String>,
    pub previous_handler: Option<String>,
    pub branch_trace: Vec<String>,
    pub metrics: MonsterMetrics,
    pub logs: MonsterLog,
    pub diagnostics: Vec<String>,
    pub warnings: Vec<String>,
    pub validation_failures: Vec<String>,
    // Stage2: məhz bu invocation-a aid, xam və qəsdən səhv SAVE qalığı.
    pub legacy_save_observation: Option<BigInt>,
    // Stage3: düzgün SAVE yalnız bu çağırışın kontekstində saxlanır.
    pub save_observation: Option<BigInt>,
    // Stage05: yalnız bu çağırışa aid normativ iki-gün iş sayları.
    pub work_counts_observation: Option<patch02_work_counts::WorkCounts>,
    // Stage07: PATCH03 nəticəsi ayrıca saxlanır; Stage06 legacy məsafəsi dəyişdirilmir.
    pub patch03_distance_observation: Option<patch03_distance::Patch03DistanceObservation>,
    pub discovery04_stone_observation: Option<discovery04_stone_probe::Discovery04StoneObservation>,
    pub patch04_stone_observation: Option<patch04_stone_probe::Patch04StoneObservation>,
    // Stage10: reversed physical hidden-drop storage and the intentionally wrong direct read.
    pub discovery05_stone_rows: Option<Vec<discovery03_stone_probe::Stone>>,
    pub discovery05_patch04_legacy_calls: usize,
    pub discovery05_backward_storage: Option<Vec<BigInt>>,
    pub discovery05_hidden_count: usize,
    pub discovery05_requested_k: Option<usize>,
    pub discovery05_actual: Option<BigInt>,
    pub patch05_hidden_observation: Option<patch05_hidden_probe::Patch05HiddenObservation>,
    pub discovery06_prior_observation: Option<discovery06_prior_probe::PriorObservation>,
    pub patch06_prior_observation: Option<discovery06_prior_probe::PriorObservation>,
    pub discovery07_grind_observation: Option<discovery07_grind_probe::GrindObservation>,
    pub patch07_grind_observation: Option<discovery07_grind_probe::GrindObservation>,
    // Stage16: explicit one-based to legacy zero-based permutation-rank chain.
    pub patch08_permutation_observation:
        Option<patch08_permutation_rank::PermutationOrderObservation>,
    pub discovery09_fixed_bowl_pours_observation:
        Option<discovery09_fixed_bowl_pours::FixedBowlPourObservation>,
    pub patch09_bowl_alias_observation: Option<patch09_bowl_alias::BowlAliasObservation>,
    pub discovery10_in_place_stir_observation: Option<discovery10_in_place_stir::StirObservation>,
    pub patch10_snapshot_stir_observation: Option<patch10_snapshot_stir::SnapshotStirObservation>,
    pub patch10_snapshot_stir_input: Option<patch10_snapshot_stir::SnapshotStirInput>,
    pub(crate) order_at_46_latch: Option<[u8; 6]>,
    pub(crate) post_stir_order_diagnostic: Option<[u8; 6]>,
    pub patch11_order_latch_observation: Option<patch11_order_latch::OrderLatchObservation>,
}

impl MonsterContext {
    pub fn new(calculation_day: BigInt, target_day: BigInt) -> Self {
        Self {
            calculation_day,
            target_day,
            phase: MonsterPhase::Bootstrap,
            status: MonsterStatus::New,
            retry_budget: 0,
            recovery_depth: 0,
            current_handler: None,
            previous_handler: None,
            branch_trace: Vec::new(),
            metrics: MonsterMetrics::default(),
            logs: MonsterLog::default(),
            diagnostics: Vec::new(),
            warnings: Vec::new(),
            validation_failures: Vec::new(),
            legacy_save_observation: None,
            save_observation: None,
            work_counts_observation: None,
            patch03_distance_observation: None,
            discovery04_stone_observation: None,
            patch04_stone_observation: None,
            discovery05_stone_rows: None,
            discovery05_patch04_legacy_calls: 0,
            discovery05_backward_storage: None,
            discovery05_hidden_count: 0,
            discovery05_requested_k: None,
            discovery05_actual: None,
            patch05_hidden_observation: None,
            discovery06_prior_observation: None,
            patch06_prior_observation: None,
            discovery07_grind_observation: None,
            patch07_grind_observation: None,
            patch08_permutation_observation: None,
            discovery09_fixed_bowl_pours_observation: None,
            patch09_bowl_alias_observation: None,
            discovery10_in_place_stir_observation: None,
            patch10_snapshot_stir_observation: None,
            patch10_snapshot_stir_input: None,
            order_at_46_latch: None,
            post_stir_order_diagnostic: None,
            patch11_order_latch_observation: None,
        }
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum MonsterErrorCode {
    InvalidState,
    BootstrapOnly,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct MonsterError {
    pub code: MonsterErrorCode,
    pub message: String,
}

impl MonsterError {
    pub fn bootstrap_only() -> Self {
        Self {
            code: MonsterErrorCode::BootstrapOnly,
            message: "Normativ istehsal yolu 1-ci mərhələdə qəsdən aktiv deyil.".to_owned(),
        }
    }
}

#[derive(Default)]
pub struct MonsterErrorBoundary;

impl MonsterErrorBoundary {
    pub fn wrap(&self, boundary: &str, error: MonsterError) -> MonsterError {
        MonsterError {
            code: error.code,
            message: format!("İlkin səhv sərhədi ({boundary}): {}", error.message),
        }
    }
}

pub trait PhaseHandler {
    fn name(&self) -> &'static str;
    fn handle(&self, context: &mut MonsterContext) -> Result<(), MonsterError>;
}

#[derive(Default)]
pub struct MonsterDispatcher {
    handlers: Vec<Box<dyn PhaseHandler + Send + Sync>>,
}

impl MonsterDispatcher {
    pub fn register<H>(&mut self, handler: H)
    where
        H: PhaseHandler + Send + Sync + 'static,
    {
        self.handlers.push(Box::new(handler));
    }

    pub fn dispatch_all(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        context.phase = MonsterPhase::Dispatch;
        context.status = MonsterStatus::Running;
        for handler in &self.handlers {
            context.previous_handler = context.current_handler.take();
            context.current_handler = Some(handler.name().to_owned());
            context.branch_trace.push(handler.name().to_owned());
            handler.handle(context)?;
            context.metrics.bump("dispatcher.handler.completed");
        }
        Ok(())
    }
}

#[derive(Default)]
pub struct MonsterValidationManager;

impl MonsterValidationManager {
    pub fn validate_base_context(&self, context: &mut MonsterContext) -> Result<(), MonsterError> {
        context.phase = MonsterPhase::Validate;
        if context.recovery_depth != 0 {
            let text = "Bootstrap kontekstində bərpa dərinliyi sıfır olmalıdır.".to_owned();
            context.validation_failures.push(text.clone());
            context.status = MonsterStatus::Failed;
            context.phase = MonsterPhase::Failed;
            return Err(MonsterError {
                code: MonsterErrorCode::InvalidState,
                message: text,
            });
        }
        context.status = MonsterStatus::Validated;
        Ok(())
    }
}

#[derive(Default)]
pub struct MonsterManager {
    dispatcher: MonsterDispatcher,
    validator: MonsterValidationManager,
    error_boundary: MonsterErrorBoundary,
}

impl MonsterManager {
    pub fn dispatcher_mut(&mut self) -> &mut MonsterDispatcher {
        &mut self.dispatcher
    }

    pub fn execute_bootstrap_shell(
        &self,
        calculation_day: BigInt,
        target_day: BigInt,
    ) -> Result<MonsterContext, MonsterError> {
        let mut context = MonsterContext::new(calculation_day, target_day);
        context.logs.push("İlkin quruluş çağırışı başladı.");
        context.metrics.bump("bootstrap.calls");
        if let Err(error) = self.dispatcher.dispatch_all(&mut context) {
            return Err(self.error_boundary.wrap("dispatcher", error));
        }
        if let Err(error) = self.validator.validate_base_context(&mut context) {
            return Err(self.error_boundary.wrap("validator", error));
        }
        context.status = MonsterStatus::Complete;
        context.phase = MonsterPhase::Complete;
        context.logs.push("İlkin quruluş çağırışı tamamlandı.");
        context.metrics.bump("bootstrap.success");
        Ok(context)
    }
}

pub fn calendar_date_spaghetti(
    _calculation_day: BigInt,
    _target_day: BigInt,
) -> Result<[String; 5], MonsterError> {
    Err(MonsterError::bootstrap_only())
}
