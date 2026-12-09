use num_bigint::BigInt;
use num_integer::Integer;
use pastafarian_calendar_rust_az::discovery09_fixed_bowl_pours::{
    legacy_fixed_bowl_pours, observe_legacy_fixed_bowl_pours, LegacyFixedBowlPours09,
};
use pastafarian_calendar_rust_az::patch08_permutation_rank::observe_order_patch08;
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};

fn stone_values() -> [BigInt; 3] {
    [BigInt::from(2u8), BigInt::from(3u8), BigInt::from(5u8)]
}

fn old_bowls() -> [BigInt; 6] {
    [
        BigInt::from(11u8),
        BigInt::from(23u8),
        BigInt::from(37u8),
        BigInt::from(53u8),
        BigInt::from(71u8),
        BigInt::from(97u8),
    ]
}

/// Sınaq oracle-ı SAVE-i ayrıca hesablayır; istehsal köməkçisini çağırmır.
fn oracle_save(value: &BigInt) -> BigInt {
    let one = BigInt::from(1u8);
    let modulus = (BigInt::from(1u8) << 127usize) - BigInt::from(1u8);
    &one + (value - &one).mod_floor(&modulus)
}

fn oracle_fixed_pours(
    drop_value: &BigInt,
    drop_ordinal: usize,
    stones: &[BigInt; 3],
    bowls: &[BigInt; 6],
) -> [BigInt; 6] {
    let square = drop_value * drop_value;
    let ordinal = BigInt::from(drop_ordinal);
    let p1 = oracle_save(&(&square + (&stones[0] * &bowls[0]) + (BigInt::from(3u8) * &ordinal)));
    let p2 = oracle_save(&(&square + (&stones[1] * &bowls[1]) + (BigInt::from(5u8) * &ordinal)));
    let p3 = oracle_save(&(&square + (&stones[2] * &bowls[2]) + (BigInt::from(7u8) * &ordinal)));
    let zero = BigInt::from(0u8);
    [p1, p2, p3, zero.clone(), zero.clone(), zero]
}

fn oracle_ordered_pours(
    drop_value: &BigInt,
    drop_ordinal: usize,
    stones: &[BigInt; 3],
    bowls: &[BigInt; 6],
    order: &[u8; 6],
) -> [BigInt; 6] {
    let square = drop_value * drop_value;
    let ordinal = BigInt::from(drop_ordinal);
    let first_id = usize::from(order[0] - 1);
    let second_id = usize::from(order[1] - 1);
    let third_id = usize::from(order[2] - 1);

    let p1 =
        oracle_save(&(&square + (&stones[0] * &bowls[first_id]) + (BigInt::from(3u8) * &ordinal)));
    let p2 =
        oracle_save(&(&square + (&stones[1] * &bowls[second_id]) + (BigInt::from(5u8) * &ordinal)));
    let p3 =
        oracle_save(&(&square + (&stones[2] * &bowls[third_id]) + (BigInt::from(7u8) * &ordinal)));
    let zero = BigInt::from(0u8);
    [p1, p2, p3, zero.clone(), zero.clone(), zero]
}

/// Permutasiyaları factoradic unrank-dən asılı olmayan leksikoqrafik keçidlə yaradır.
fn next_lexicographic_permutation(order: &mut [u8; 6]) -> bool {
    let mut pivot = 5usize;
    while pivot > 0 && order[pivot - 1] >= order[pivot] {
        pivot -= 1;
    }
    if pivot == 0 {
        return false;
    }

    let left = pivot - 1;
    let mut successor = 5usize;
    while order[successor] <= order[left] {
        successor -= 1;
    }

    order.swap(left, successor);
    order[pivot..].reverse();
    true
}

fn order_text(order: &[u8; 6]) -> String {
    order
        .iter()
        .map(u8::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

fn pours_text(pours: &[BigInt; 6]) -> String {
    pours
        .iter()
        .map(ToString::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

#[test]
fn stage18_discovery09_matrix() {
    let stones = stone_values();
    let bowls = old_bowls();
    let mut oracle_order = [1u8, 2, 3, 4, 5, 6];
    let mut divergence = 0usize;
    let mut equality = 0usize;

    for rank1 in 1..=720usize {
        let drop_value = BigInt::from(rank1);
        let context = observe_legacy_fixed_bowl_pours(
            BigInt::from(0u8),
            BigInt::from(1u8),
            1,
            drop_value.clone(),
            46,
            stones.clone(),
            bowls.clone(),
        )
        .unwrap();

        let predecessor = context.patch08_permutation_observation.as_ref().unwrap();
        let observed = context
            .discovery09_fixed_bowl_pours_observation
            .as_ref()
            .unwrap();

        assert_eq!(predecessor.order, oracle_order, "rank1={rank1}");
        assert_eq!(observed.order, oracle_order, "rank1={rank1}");
        assert_eq!(observed.drop_value, drop_value, "rank1={rank1}");
        assert_eq!(observed.fixed_bowl_ids, [1, 2, 3]);
        assert_eq!(
            observed.pours,
            oracle_fixed_pours(&drop_value, 46, &stones, &bowls),
            "legacy fixed-bowl implementation differs from its direct oracle at rank1={rank1}"
        );

        let normative = oracle_ordered_pours(&drop_value, 46, &stones, &bowls, &oracle_order);
        if observed.pours == normative {
            equality += 1;
        } else {
            divergence += 1;
        }

        assert_eq!(context.metrics.get("discovery07.grind.calls"), 1);
        assert_eq!(context.metrics.get("patch07.applied"), 1);
        assert_eq!(context.metrics.get("patch08.applied"), 1);
        assert_eq!(context.metrics.get("discovery09.fixed_bowl_pours.calls"), 1);

        println!(
            "STAGE18_RAW rank1={} order={} legacy={} normative={}",
            rank1,
            order_text(&oracle_order),
            pours_text(&observed.pours),
            pours_text(&normative)
        );

        if rank1 < 720 {
            assert!(next_lexicographic_permutation(&mut oracle_order));
        }
    }

    assert_eq!(divergence, 714);
    assert_eq!(equality, 6);
    println!("STAGE18_DISCOVERY09_ORACLE=PASS ROWS=720 DIVERGENCE=714 EQUAL=6");
}

#[test]
fn stage18_discovery09_guards_and_atomicity() {
    let stones = stone_values();
    let bowls = old_bowls();
    for invalid_ordinal in [0usize, 47usize, usize::MAX] {
        assert!(
            legacy_fixed_bowl_pours(&BigInt::from(7u8), invalid_ordinal, &stones, &bowls).is_err()
        );
    }

    let handler = LegacyFixedBowlPours09 {
        drop_ordinal: 46,
        stone_values: stones.clone(),
        old_bowls: bowls.clone(),
    };

    let mut missing = MonsterContext::new(BigInt::from(0u8), BigInt::from(1u8));
    let before_missing = missing.clone();
    assert!(handler.handle(&mut missing).is_err());
    assert_eq!(missing, before_missing);

    let mut invalid_order =
        observe_order_patch08(BigInt::from(0u8), BigInt::from(1u8), 1, BigInt::from(7u8)).unwrap();
    invalid_order
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .order = [1, 1, 3, 4, 5, 6];
    let before_invalid_order = invalid_order.clone();
    assert!(handler.handle(&mut invalid_order).is_err());
    assert_eq!(invalid_order, before_invalid_order);

    let mut mismatched_order =
        observe_order_patch08(BigInt::from(0u8), BigInt::from(1u8), 1, BigInt::from(7u8)).unwrap();
    mismatched_order
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .order = [1, 2, 3, 4, 6, 5];
    let before_mismatched_order = mismatched_order.clone();
    assert!(handler.handle(&mut mismatched_order).is_err());
    assert_eq!(mismatched_order, before_mismatched_order);

    let mut invalid_ordinal_context =
        observe_order_patch08(BigInt::from(0u8), BigInt::from(1u8), 1, BigInt::from(7u8)).unwrap();
    let invalid_ordinal_handler = LegacyFixedBowlPours09 {
        drop_ordinal: 0,
        stone_values: stones,
        old_bowls: bowls,
    };
    let before_invalid_ordinal = invalid_ordinal_context.clone();
    assert!(invalid_ordinal_handler
        .handle(&mut invalid_ordinal_context)
        .is_err());
    assert_eq!(invalid_ordinal_context, before_invalid_ordinal);
}

#[test]
#[ignore = "normativ uyğunsuzluğun ayrıca təsdiqi üçün qəsdən RED"]
fn stage18_discovery09_strict_red_fixed_bowl() {
    let stones = stone_values();
    let bowls = old_bowls();
    let drop_value = BigInt::from(7u8);
    let context = observe_legacy_fixed_bowl_pours(
        BigInt::from(0u8),
        BigInt::from(1u8),
        1,
        drop_value.clone(),
        46,
        stones.clone(),
        bowls.clone(),
    )
    .unwrap();
    let observed = context
        .discovery09_fixed_bowl_pours_observation
        .as_ref()
        .unwrap();
    let normative = oracle_ordered_pours(&drop_value, 46, &stones, &bowls, &observed.order);

    assert_eq!(
        observed.pours, normative,
        "DISCOVERY09_FIXED_BOWL_POUR_DIVERGENCE"
    );
}
