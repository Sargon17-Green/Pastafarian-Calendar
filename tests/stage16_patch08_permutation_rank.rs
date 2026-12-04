use num_bigint::BigInt;
use num_traits::ToPrimitive;
use pastafarian_calendar_rust_az::discovery07_grind_probe::GrindObservation;
use pastafarian_calendar_rust_az::patch07_grind_probe::observe_corrected_grind;
use pastafarian_calendar_rust_az::patch08_permutation_rank::{
    observe_order_patch08, old_permutation_unrank0, PermutationPatch08,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};
use std::collections::HashSet;

fn order_csv(order: [u8; 6]) -> String {
    order
        .iter()
        .map(u8::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

#[test]
fn stage16_exhaustive_zero_based_unrank() {
    let mut previous: Option<[u8; 6]> = None;
    let mut seen = HashSet::new();

    for rank0 in 0..720 {
        let order = old_permutation_unrank0(rank0).unwrap();
        let mut sorted = order;
        sorted.sort_unstable();
        assert_eq!(sorted, [1, 2, 3, 4, 5, 6]);
        if let Some(prior) = previous {
            assert!(
                prior < order,
                "rank0={rank0} is not lexicographically increasing"
            );
        }
        assert!(seen.insert(order), "duplicate permutation at rank0={rank0}");
        println!("STAGE16_UNRANK rank0={rank0} order={}", order_csv(order));
        previous = Some(order);
    }

    assert_eq!(seen.len(), 720);
    assert_eq!(old_permutation_unrank0(0).unwrap(), [1, 2, 3, 4, 5, 6]);
    assert_eq!(old_permutation_unrank0(719).unwrap(), [6, 5, 4, 3, 2, 1]);
}

#[test]
fn stage16_explicit_wrap_and_bigint_chain() {
    let huge = BigInt::from(1u8) << 180usize;
    let huge_cycle = &huge * BigInt::from(720u16);
    let cases: Vec<(&str, BigInt, Option<(u16, u16)>)> = vec![
        ("v1", BigInt::from(1u8), Some((1, 0))),
        ("v720", BigInt::from(720u16), Some((720, 719))),
        ("v721", BigInt::from(721u16), Some((1, 0))),
        ("v0", BigInt::from(0u8), Some((720, 719))),
        ("v_minus1", BigInt::from(-1i8), Some((719, 718))),
        ("v_minus719", BigInt::from(-719i32), Some((1, 0))),
        ("v_minus720", BigInt::from(-720i32), Some((720, 719))),
        ("v_minus721", BigInt::from(-721i32), Some((719, 718))),
        ("v1441", BigInt::from(1441u16), Some((1, 0))),
        ("v1440", BigInt::from(1440u16), Some((720, 719))),
        ("huge_pos", &huge + BigInt::from(123u16), None),
        ("huge_neg", -(&huge + BigInt::from(123u16)), None),
        (
            "huge_cycle_plus1",
            &huge_cycle + BigInt::from(1u8),
            Some((1, 0)),
        ),
        (
            "huge_cycle_plus720",
            &huge_cycle + BigInt::from(720u16),
            Some((720, 719)),
        ),
    ];

    for (case, value, expected) in cases {
        let context =
            observe_order_patch08(BigInt::from(0u8), BigInt::from(1u8), 1, value.clone()).unwrap();
        let observation = context.patch08_permutation_observation.as_ref().unwrap();
        assert_eq!(observation.drop_value, value);
        if let Some((one_based, rank0)) = expected {
            assert_eq!(observation.one_based_rank, BigInt::from(one_based));
            assert_eq!(observation.legacy_rank0, BigInt::from(rank0));
        }
        let rank0 = observation.legacy_rank0.to_usize().unwrap();
        assert_eq!(observation.order, old_permutation_unrank0(rank0).unwrap());
        assert_eq!(context.metrics.get("discovery07.grind.calls"), 1);
        assert_eq!(context.metrics.get("patch07.applied"), 1);
        assert_eq!(context.metrics.get("patch08.applied"), 1);
        assert_eq!(
            context.current_handler.as_deref(),
            Some("PATCH08:ZERO-BASED-PERMUTATION-RANK")
        );
        assert_eq!(
            context.previous_handler.as_deref(),
            Some("PATCH07:SENTINEL-GRIND-INDEX")
        );
        println!(
            "STAGE16_RAW case={case} value={} one_based={} legacy_rank0={} order={}",
            observation.drop_value,
            observation.one_based_rank,
            observation.legacy_rank0,
            order_csv(observation.order)
        );
    }
}

#[test]
fn stage16_invalid_rank_and_handler_atomicity() {
    for rank0 in [720, 721, usize::MAX] {
        assert!(old_permutation_unrank0(rank0).is_err());
    }

    let handler = PermutationPatch08 {
        drop_value: BigInt::from(1u8),
    };
    let mut missing = MonsterContext::new(BigInt::from(0u8), BigInt::from(1u8));
    let before = missing.clone();
    assert!(handler.handle(&mut missing).is_err());
    assert_eq!(missing, before);

    let mut wrong_predecessor =
        observe_corrected_grind(BigInt::from(0u8), BigInt::from(1u8), 1).unwrap();
    wrong_predecessor.patch07_grind_observation = Some(GrindObservation {
        ordinal: 1,
        physical_index: 2,
        row: None,
    });
    let before = wrong_predecessor.clone();
    assert!(handler.handle(&mut wrong_predecessor).is_err());
    assert_eq!(wrong_predecessor, before);

    let mut wrong_legacy =
        observe_corrected_grind(BigInt::from(0u8), BigInt::from(1u8), 1).unwrap();
    wrong_legacy.discovery07_grind_observation = Some(GrindObservation {
        ordinal: 1,
        physical_index: 1,
        row: None,
    });
    let before = wrong_legacy.clone();
    assert!(handler.handle(&mut wrong_legacy).is_err());
    assert_eq!(wrong_legacy, before);

    let mut duplicate = observe_order_patch08(
        BigInt::from(0u8),
        BigInt::from(1u8),
        1,
        BigInt::from(721u16),
    )
    .unwrap();
    let before = duplicate.clone();
    assert!(handler.handle(&mut duplicate).is_err());
    assert_eq!(duplicate, before);
}
