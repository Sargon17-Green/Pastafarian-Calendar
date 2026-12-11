use num_bigint::BigInt;
use pastafarian_calendar_rust_az::patch10_snapshot_stir::observe_snapshot_stir;
use pastafarian_calendar_rust_az::patch11_order_latch::{
    discovery12_fixed_next_bowl::{old_next_bowl_fixed_name, Discovery12FixedNextBowl},
    latched_order_at_46, OrderLatchPatch11,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};
use rust_az_stage22_qa::legacy_order_overwrite;
use rust_az_stage24_qa::{BOWL_IDS, QUERIES, RANKS};

fn stones() -> [BigInt; 5] {
    [2u8, 3, 5, 7, 11].map(BigInt::from)
}

fn bowls() -> [BigInt; 6] {
    [11u8, 23, 37, 53, 71, 97].map(BigInt::from)
}

fn predecessor(rank: usize) -> MonsterContext {
    let legacy = legacy_order_overwrite(rank);
    let mut context = observe_snapshot_stir(
        0u8.into(),
        1u8.into(),
        1,
        BigInt::from(rank),
        46,
        stones(),
        bowls(),
    )
    .expect("Stage21 müşahidəsi hazırlanmalıdır");

    let handler = OrderLatchPatch11 {
        drop_ordinal: 46,
        post_stir_orders: legacy.rounds.iter().map(|round| round.order).collect(),
    };
    handler
        .handle(&mut context)
        .expect("Stage23 latch predecessor-u qəbul etməlidir");
    context
}

fn correct_successor(order: &[u8; 6], queried_id: u8) -> u8 {
    let position = order
        .iter()
        .position(|candidate| *candidate == queried_id)
        .expect("sorğu ID-si latch sırasında olmalıdır");
    order[(position + 1) % order.len()]
}

#[test]
fn discovery12_legacy_fixed_name_mapping() {
    let actual: Vec<u8> = (1u8..=6u8).map(old_next_bowl_fixed_name).collect();
    assert_eq!(actual, vec![2, 3, 4, 5, 6, 1]);
    println!("DISCOVERY12_LEGACY_MAPPING=PASS IDS=6");
}

#[test]
fn discovery12_fixed_id_matrix_measures_divergence() {
    let mut divergence = 0usize;
    let mut equal = 0usize;

    for rank in 1..=RANKS {
        let base = predecessor(rank);
        let latch =
            latched_order_at_46(&base).expect("Stage23 latch hər rank üçün mövcud olmalıdır");

        for queried_id in 1u8..=BOWL_IDS as u8 {
            let mut context = base.clone();
            let handler = Discovery12FixedNextBowl {
                queried_bowl_id: queried_id,
            };
            let actual = handler
                .query(&mut context)
                .expect("sabit-ID sorğu yolu etibarlı predecessor-u qəbul etməlidir");
            let expected = correct_successor(&latch, queried_id);

            if actual == expected {
                equal += 1;
            } else {
                divergence += 1;
            }

            assert_eq!(latched_order_at_46(&context), Some(latch));
            assert_eq!(
                context.patch11_order_latch_observation,
                base.patch11_order_latch_observation
            );
            assert_eq!(
                context.patch10_snapshot_stir_observation,
                base.patch10_snapshot_stir_observation
            );
            assert_eq!(
                context.patch10_snapshot_stir_input,
                base.patch10_snapshot_stir_input
            );
            assert_eq!(context.metrics.get("patch11.order_latch.calls"), 1);
            assert_eq!(context.metrics.get("discovery12.fixed_next_bowl.calls"), 1);
            assert_eq!(context.diagnostics.len(), base.diagnostics.len() + 1);
            assert!(context
                .diagnostics
                .last()
                .unwrap()
                .contains("DISCOVERY12_FIXED_NEXT_BOWL"));
        }
    }

    assert_eq!(divergence + equal, QUERIES);
    assert_eq!(divergence, 3456);
    assert_eq!(equal, 864);
    println!("DISCOVERY12_MATRIX=PASS ROWS=720 QUERIES=4320 DIVERGENCE=3456 EQUAL=864");
}

#[test]
fn discovery12_handler_and_lifecycle_guards() {
    let handler = Discovery12FixedNextBowl { queried_bowl_id: 6 };

    let mut missing_latch = MonsterContext::new(0u8.into(), 1u8.into());
    let before_missing = missing_latch.clone();
    assert!(handler.query(&mut missing_latch).is_err());
    assert_eq!(missing_latch, before_missing);

    let base = predecessor(2);
    for invalid_id in [0u8, 7u8] {
        let mut invalid_context = base.clone();
        let before_invalid = invalid_context.clone();
        let invalid_handler = Discovery12FixedNextBowl {
            queried_bowl_id: invalid_id,
        };
        assert!(invalid_handler.query(&mut invalid_context).is_err());
        assert_eq!(invalid_context, before_invalid);
    }

    let mut repeated = base.clone();
    handler
        .handle(&mut repeated)
        .expect("PhaseHandler faktiki sorğu yolunu icra etməlidir");
    assert_eq!(repeated.metrics.get("discovery12.fixed_next_bowl.calls"), 1);
    assert!(repeated
        .logs
        .entries()
        .last()
        .unwrap()
        .contains("DISCOVERY12"));
    let before_repeat = repeated.clone();
    assert!(handler.handle(&mut repeated).is_err());
    assert_eq!(repeated, before_repeat);

    let mut corrupt_observation = base.clone();
    corrupt_observation
        .patch11_order_latch_observation
        .as_mut()
        .unwrap()
        .latched_order = [1, 1, 3, 4, 5, 6];
    let before_corrupt = corrupt_observation.clone();
    assert!(handler.query(&mut corrupt_observation).is_err());
    assert_eq!(corrupt_observation, before_corrupt);

    println!("DISCOVERY12_LIFECYCLE=PASS CASES=5");
}

#[test]
#[ignore = "Qəsdən gözlənilən RED: sabit ID successor-u latch sırasını nəzərə almır"]
fn discovery12_fixed_next_bowl_expected_red() {
    let mut context = predecessor(2);
    let latch = latched_order_at_46(&context).unwrap();
    assert_eq!(latch, [1, 2, 3, 4, 6, 5]);

    let handler = Discovery12FixedNextBowl { queried_bowl_id: 6 };
    let actual = handler.query(&mut context).unwrap();
    let expected = correct_successor(&latch, 6);
    assert_eq!(
        actual, expected,
        "DISCOVERY12_FIXED_NEXT_BOWL_DIVERGENCE rank=2 queried=6 expected={} actual={}",
        expected, actual
    );
}
