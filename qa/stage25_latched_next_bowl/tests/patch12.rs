use num_bigint::BigInt;
use pastafarian_calendar_rust_az::patch10_snapshot_stir::observe_snapshot_stir;
use pastafarian_calendar_rust_az::patch11_order_latch::{
    discovery12_fixed_next_bowl::{old_next_bowl_fixed_name, Discovery12FixedNextBowl},
    latched_order_at_46, OrderLatchPatch11,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};
use rust_az_stage22_qa::legacy_order_overwrite;
use rust_az_stage25_qa::LatchedNextBowlPatch12;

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

#[test]
fn patch12_full_matrix() {
    let mut corrected = 0usize;
    let mut equal = 0usize;
    for rank in 1..=720 {
        let base = predecessor(rank);
        let latch = latched_order_at_46(&base).unwrap();
        for queried in 1u8..=6 {
            let mut context = base.clone();
            let actual = LatchedNextBowlPatch12 {
                queried_bowl_id: queried,
            }
            .query(&mut context)
            .unwrap();
            let pos = latch.iter().position(|&id| id == queried).unwrap();
            let expected = latch[(pos + 1) % 6];
            let fixed = old_next_bowl_fixed_name(queried);
            assert_eq!(actual, expected);
            assert_eq!(fixed, if queried == 6 { 1 } else { queried + 1 });
            assert_eq!(
                context.diagnostics.last().unwrap(),
                &format!(
                    "PATCH12_LATCHED_NEXT_BOWL queried={} fixed_next={} authoritative={}",
                    queried, fixed, actual
                )
            );
            assert_eq!(context.metrics.get("patch12.latched_next_bowl.calls"), 1);
            assert_eq!(context.metrics.get("discovery12.fixed_next_bowl.calls"), 0);
            assert_eq!(context.diagnostics.len(), base.diagnostics.len() + 1);
            assert_eq!(context.logs.entries().len(), base.logs.entries().len() + 1);
            let mut restored = context.clone();
            restored.metrics = base.metrics.clone();
            restored.logs = base.logs.clone();
            restored.diagnostics = base.diagnostics.clone();
            assert_eq!(restored, base);
            corrected += usize::from(actual != fixed);
            equal += usize::from(actual == fixed);
            let order = latch.map(|id| id.to_string()).join(",");
            println!("P25 {rank} {queried} {order} {actual} {fixed}");
        }
    }
    assert_eq!((corrected, equal), (3456, 864));
    println!("PATCH12_MATRIX=PASS ROWS=720 QUERIES=4320 CORRECTED=3456 EQUAL=864");
}

fn rejected(context: &mut MonsterContext, id: u8) {
    let before = context.clone();
    assert!(LatchedNextBowlPatch12 {
        queried_bowl_id: id
    }
    .query(context)
    .is_err());
    assert_eq!(*context, before);
}

#[test]
fn patch12_lifecycle_and_atomicity() {
    let mut missing = MonsterContext::new(0u8.into(), 1u8.into());
    rejected(&mut missing, 6);
    let base = predecessor(2);
    for id in [0, 7] {
        rejected(&mut base.clone(), id);
    }
    let mut corrupt = base.clone();
    corrupt
        .patch11_order_latch_observation
        .as_mut()
        .unwrap()
        .latched_order = [1, 1, 3, 4, 5, 6];
    rejected(&mut corrupt, 6);
    let mut mixed = base.clone();
    Discovery12FixedNextBowl { queried_bowl_id: 6 }
        .query(&mut mixed)
        .unwrap();
    rejected(&mut mixed, 6);
    let mut repeated = base.clone();
    let handler = LatchedNextBowlPatch12 { queried_bowl_id: 6 };
    handler.handle(&mut repeated).unwrap();
    assert_eq!(repeated.metrics.get("patch12.latched_next_bowl.calls"), 1);
    rejected(&mut repeated, 6);
    assert_eq!(handler.query(&mut base.clone()).unwrap(), 5);
    println!("PATCH12_LIFECYCLE=PASS CASES=6 WITNESS=5");
}
