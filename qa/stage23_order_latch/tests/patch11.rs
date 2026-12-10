use num_bigint::BigInt;
use pastafarian_calendar_rust_az::patch10_snapshot_stir::observe_snapshot_stir;
use pastafarian_calendar_rust_az::patch11_order_latch::{
    latched_order_at_46, legacy_order_diagnostic, next_bowl_from_latch, OrderLatchPatch11,
};
use pastafarian_calendar_rust_az::{MonsterContext, MonsterMetrics, PhaseHandler};
use rust_az_stage22_qa::{legacy_order_overwrite, LegacyResult};

fn stones() -> [BigInt; 5] {
    [2u8, 3, 5, 7, 11].map(BigInt::from)
}

fn bowls() -> [BigInt; 6] {
    [11u8, 23, 37, 53, 71, 97].map(BigInt::from)
}

fn predecessor(rank: usize) -> MonsterContext {
    observe_snapshot_stir(
        0u8.into(),
        1u8.into(),
        1,
        BigInt::from(rank),
        46,
        stones(),
        bowls(),
    )
    .unwrap()
}

fn post_orders(legacy: &LegacyResult) -> Vec<[u8; 6]> {
    legacy.rounds.iter().map(|round| round.order).collect()
}

fn csv(order: &[u8; 6]) -> String {
    order
        .iter()
        .map(u8::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

fn posts_csv(orders: &[[u8; 6]]) -> String {
    orders.iter().map(csv).collect::<Vec<_>>().join("/")
}

fn next_csv(order: &[u8; 6]) -> String {
    (1u8..=6)
        .map(|id| {
            let position = order.iter().position(|&value| value == id).unwrap();
            order[(position + 1) % 6].to_string()
        })
        .collect::<Vec<_>>()
        .join(",")
}

fn apply(
    rank: usize,
) -> (
    LegacyResult,
    MonsterContext,
    OrderLatchPatch11,
    MonsterContext,
) {
    let legacy = legacy_order_overwrite(rank);
    let mut context = predecessor(rank);
    let prior = context.clone();
    let handler = OrderLatchPatch11 {
        drop_ordinal: 46,
        post_stir_orders: post_orders(&legacy),
    };
    handler.handle(&mut context).unwrap();
    (legacy, context, handler, prior)
}

fn reject(handler: &OrderLatchPatch11, mut context: MonsterContext) {
    let before = context.clone();
    assert!(handler.handle(&mut context).is_err());
    assert_eq!(context, before);
}

#[test]
fn stage23_latch_matrix() {
    let mut divergence = 0usize;
    let mut round_divergence = [0usize; 12];
    let mut post_stir_count = 0usize;
    let mut next_bowl_count = 0usize;

    println!("STAGE23_BEGIN");
    for rank in 1..=720usize {
        let legacy = legacy_order_overwrite(rank);
        let mut context = predecessor(rank);
        let prior = context.clone();
        let handler = OrderLatchPatch11 {
            drop_ordinal: 46,
            post_stir_orders: post_orders(&legacy),
        };
        handler.handle(&mut context).unwrap();

        let observation = context.patch11_order_latch_observation.as_ref().unwrap();
        assert_eq!(latched_order_at_46(&context), Some(legacy.drop46_order));
        assert_eq!(legacy_order_diagnostic(&context), Some(legacy.query_order));
        assert_eq!(observation.drop_ordinal, 46);
        assert_eq!(observation.drop46_order, legacy.drop46_order);
        assert_eq!(observation.latched_order, legacy.drop46_order);
        assert_eq!(observation.query_order, legacy.drop46_order);
        assert_eq!(observation.final_legacy_order, legacy.query_order);
        assert_eq!(legacy.query_order, legacy.rounds[11].order);
        assert_eq!(observation.post_stir_orders, post_orders(&legacy));
        assert_eq!(observation.post_stir_orders.len(), 12);

        for round in 0..12 {
            assert_eq!(
                observation.post_stir_orders[round],
                legacy.rounds[round].order
            );
            round_divergence[round] +=
                usize::from(legacy.rounds[round].order != legacy.drop46_order);
            post_stir_count += 1;
        }
        divergence += usize::from(legacy.query_order != legacy.drop46_order);

        for id in 1u8..=6 {
            let position = legacy
                .drop46_order
                .iter()
                .position(|&value| value == id)
                .unwrap();
            let expected = legacy.drop46_order[(position + 1) % 6];
            assert_eq!(next_bowl_from_latch(&context, id).unwrap(), expected);
            next_bowl_count += 1;
        }

        assert_eq!(
            context.patch08_permutation_observation,
            prior.patch08_permutation_observation
        );
        assert_eq!(
            context.discovery09_fixed_bowl_pours_observation,
            prior.discovery09_fixed_bowl_pours_observation
        );
        assert_eq!(
            context.patch09_bowl_alias_observation,
            prior.patch09_bowl_alias_observation
        );
        assert_eq!(
            context.patch10_snapshot_stir_observation,
            prior.patch10_snapshot_stir_observation
        );
        assert_eq!(
            context.patch10_snapshot_stir_input,
            prior.patch10_snapshot_stir_input
        );
        assert_eq!(context.metrics.get("patch10.snapshot_stir.calls"), 1);
        assert_eq!(context.metrics.get("patch11.order_latch.calls"), 1);

        println!(
            "STAGE23 {} {} {} {} {} {} {}",
            rank,
            csv(&legacy.drop46_order),
            csv(&observation.latched_order),
            csv(&observation.query_order),
            csv(&observation.final_legacy_order),
            posts_csv(&observation.post_stir_orders),
            next_csv(&observation.latched_order)
        );
    }

    assert_eq!(post_stir_count, 8640);
    assert_eq!(next_bowl_count, 4320);
    assert_eq!(divergence, 718);
    assert_eq!(
        round_divergence,
        [720, 720, 720, 720, 717, 720, 719, 720, 719, 719, 719, 718]
    );
    println!(
        "STAGE23_MATRIX=PASS ROWS=720 LATCHES=720 POST_STIRS=8640 NEXT_BOWL=4320 DIVERGENCE=718 EQUAL=2"
    );
}

#[test]
fn stage23_lifecycle_guards() {
    let legacy = legacy_order_overwrite(1);
    let valid_orders = post_orders(&legacy);
    let valid = OrderLatchPatch11 {
        drop_ordinal: 46,
        post_stir_orders: valid_orders.clone(),
    };
    let base = predecessor(1);
    let mut cases = 0usize;

    reject(&valid, MonsterContext::new(0u8.into(), 1u8.into()));
    cases += 1;

    let wrong_ordinal = OrderLatchPatch11 {
        drop_ordinal: 45,
        post_stir_orders: valid_orders.clone(),
    };
    reject(&wrong_ordinal, base.clone());
    cases += 1;

    let mut missing = base.clone();
    missing.patch08_permutation_observation = None;
    reject(&valid, missing);
    cases += 1;

    let mut missing = base.clone();
    missing.discovery09_fixed_bowl_pours_observation = None;
    reject(&valid, missing);
    cases += 1;

    let mut missing = base.clone();
    missing.patch09_bowl_alias_observation = None;
    reject(&valid, missing);
    cases += 1;

    let mut missing = base.clone();
    missing.patch10_snapshot_stir_observation = None;
    reject(&valid, missing);
    cases += 1;

    let mut missing = base.clone();
    missing.patch10_snapshot_stir_input = None;
    reject(&valid, missing);
    cases += 1;

    let mut wrong_ordinal = base.clone();
    wrong_ordinal
        .patch10_snapshot_stir_observation
        .as_mut()
        .unwrap()
        .drop_ordinal = 45;
    reject(&valid, wrong_ordinal);
    cases += 1;

    let mut wrong_order = base.clone();
    wrong_order
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .order = [1, 1, 3, 4, 5, 6];
    reject(&valid, wrong_order);
    cases += 1;

    let mut wrong_drop = base.clone();
    wrong_drop
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .drop_value += 1u8;
    reject(&valid, wrong_drop);
    cases += 1;

    let mut wrong_bowls = base.clone();
    wrong_bowls
        .patch10_snapshot_stir_input
        .as_mut()
        .unwrap()
        .bowls[0] += 1u8;
    reject(&valid, wrong_bowls);
    cases += 1;

    let mut wrong_stones = base.clone();
    wrong_stones
        .patch10_snapshot_stir_input
        .as_mut()
        .unwrap()
        .stones[4] += 1u8;
    reject(&valid, wrong_stones);
    cases += 1;

    let mut missing_counter = base.clone();
    missing_counter.metrics = MonsterMetrics::default();
    reject(&valid, missing_counter);
    cases += 1;

    let mut duplicate_counter = base.clone();
    duplicate_counter.metrics.bump("patch08.applied");
    reject(&valid, duplicate_counter);
    cases += 1;

    let mut mixed_stage20 = base.clone();
    mixed_stage20
        .metrics
        .bump("discovery10.in_place_stir.calls");
    reject(&valid, mixed_stage20);
    cases += 1;

    let mut short = valid.clone();
    short.post_stir_orders.pop();
    reject(&short, base.clone());
    cases += 1;

    let mut long = valid.clone();
    long.post_stir_orders.push(valid_orders[0]);
    reject(&long, base.clone());
    cases += 1;

    let mut invalid_post = valid.clone();
    invalid_post.post_stir_orders[0] = [0, 2, 3, 4, 5, 6];
    reject(&invalid_post, base.clone());
    cases += 1;

    assert_eq!(cases, 18);
    println!("STAGE23_LIFECYCLE=PASS CASES=18");
}

#[test]
fn stage23_copy_independence_and_invocation_isolation() {
    let (legacy_a, mut context_a, mut handler_a, _) = apply(1);
    let (legacy_b, context_b, _, _) = apply(360);
    let latch_a = latched_order_at_46(&context_a).unwrap();
    let latch_b = latched_order_at_46(&context_b).unwrap();

    assert_ne!(latch_a, latch_b);
    let mut returned_copy = latch_a;
    returned_copy[0] = returned_copy[1];
    assert_eq!(latched_order_at_46(&context_a), Some(latch_a));

    handler_a.post_stir_orders[0] = [6, 5, 4, 3, 2, 1];
    assert_eq!(latched_order_at_46(&context_a), Some(latch_a));

    context_a
        .patch11_order_latch_observation
        .as_mut()
        .unwrap()
        .post_stir_orders[0] = [6, 5, 4, 3, 2, 1];
    assert_eq!(latched_order_at_46(&context_a), Some(latch_a));
    assert_eq!(latched_order_at_46(&context_b), Some(latch_b));

    assert!(next_bowl_from_latch(&context_a, 0).is_err());
    assert!(next_bowl_from_latch(&context_a, 7).is_err());

    let before_repeat = context_a.clone();
    assert!(handler_a.handle(&mut context_a).is_err());
    assert_eq!(context_a, before_repeat);

    assert_eq!(legacy_a.query_order, legacy_a.rounds[11].order);
    assert_eq!(legacy_b.query_order, legacy_b.rounds[11].order);
    println!("STAGE23_COPY_INDEPENDENCE=PASS POSITIONS=6");
    println!("STAGE23_INVOCATION_ISOLATION=PASS CONTEXTS=2");
    println!("STAGE23_REPEAT_GUARD=PASS");
}

#[test]
fn stage23_legacy_overwrite_preserved() {
    for rank in [1usize, 360, 720] {
        let (legacy, context, _, _) = apply(rank);
        let observation = context.patch11_order_latch_observation.unwrap();
        assert_eq!(legacy.query_order, legacy.rounds[11].order);
        assert_eq!(observation.final_legacy_order, legacy.query_order);
        assert_eq!(observation.latched_order, legacy.drop46_order);
        assert_ne!(observation.final_legacy_order, observation.latched_order);
    }
    println!("STAGE23_LEGACY_OVERWRITE=PASS CASES=3");
}
