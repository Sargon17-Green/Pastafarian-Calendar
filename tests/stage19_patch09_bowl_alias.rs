use num_bigint::BigInt;
use num_integer::Integer;
use pastafarian_calendar_rust_az::discovery09_fixed_bowl_pours::observe_legacy_fixed_bowl_pours;
use pastafarian_calendar_rust_az::patch09_bowl_alias::{
    corrected_bowl_pours, observe_bowl_alias_patch09, BowlAliasPatch09,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};

fn stones() -> [BigInt; 3] {
    [2u8, 3, 5].map(BigInt::from)
}

fn bowls() -> [BigInt; 6] {
    [11u8, 23, 37, 53, 71, 97].map(BigInt::from)
}

fn oracle(
    drop: &BigInt,
    ordinal: usize,
    stones: &[BigInt; 3],
    bowls: &[BigInt; 6],
    order: [u8; 6],
) -> [BigInt; 6] {
    let modulus = (BigInt::from(1u8) << 127usize) - BigInt::from(1u8);
    std::array::from_fn(|p| {
        if p >= 3 {
            return BigInt::from(0u8);
        }
        let value = drop * drop
            + &stones[p] * &bowls[usize::from(order[p]) - 1]
            + BigInt::from((2 * p + 3) * ordinal);
        BigInt::from(1u8) + (value - BigInt::from(1u8)).mod_floor(&modulus)
    })
}

fn next_order(order: &mut [u8; 6]) -> bool {
    let Some(pivot) = (0..5).rev().find(|&i| order[i] < order[i + 1]) else {
        return false;
    };
    let successor = (pivot + 1..6)
        .rev()
        .find(|&i| order[i] > order[pivot])
        .unwrap();
    order.swap(pivot, successor);
    order[pivot + 1..].reverse();
    true
}

fn csv<T: ToString>(values: &[T]) -> String {
    values
        .iter()
        .map(ToString::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

fn predecessor(drop: BigInt, ordinal: usize) -> MonsterContext {
    observe_legacy_fixed_bowl_pours(0u8.into(), 1u8.into(), 1, drop, ordinal, stones(), bowls())
        .unwrap()
}

#[test]
fn stage19_matrix() {
    let mut order = [1u8, 2, 3, 4, 5, 6];
    let mut divergent = 0;
    let mut equal = 0;
    for rank in 1..=720usize {
        let drop = BigInt::from(rank);
        let before = predecessor(drop.clone(), 46);
        let context = observe_bowl_alias_patch09(
            0u8.into(),
            1u8.into(),
            1,
            drop.clone(),
            46,
            stones(),
            bowls(),
        )
        .unwrap();
        let legacy = context
            .discovery09_fixed_bowl_pours_observation
            .as_ref()
            .unwrap();
        let result = context.patch09_bowl_alias_observation.as_ref().unwrap();
        assert_eq!(
            context.discovery09_fixed_bowl_pours_observation,
            before.discovery09_fixed_bowl_pours_observation
        );
        assert_eq!(result.bowl_alias, order);
        assert_eq!(result.drop_ordinal, 46);
        assert_eq!(result.drop_value, drop);
        assert_eq!(result.pours, oracle(&drop, 46, &stones(), &bowls(), order));
        assert_eq!(context.metrics.get("patch09.applied"), 1);
        assert_eq!(context.metrics.get("discovery09.fixed_bowl_pours.calls"), 1);
        assert_eq!(
            context.metrics.get("dispatcher.handler.completed"),
            before.metrics.get("dispatcher.handler.completed") + 1
        );
        if legacy.pours == result.pours {
            equal += 1;
        } else {
            divergent += 1;
        }
        println!(
            "STAGE19_RAW rank={} alias={} legacy={} corrected={}",
            rank,
            csv(&result.bowl_alias),
            csv(&legacy.pours),
            csv(&result.pours)
        );
        assert_eq!(next_order(&mut order), rank < 720);
    }
    assert_eq!((divergent, equal), (714, 6));
    println!(
        "STAGE19_MATRIX=PASS ROWS=720 ALIASES=4320 ACTIVE=2160 ZERO=2160 DIVERGENCE=714 EQUAL=6"
    );
}

#[test]
fn stage19_boundaries() {
    let wide = BigInt::from(1u8) << 300usize;
    for drop in [-&wide, BigInt::from(0u8), wide.clone()] {
        for ordinal in [1, 46] {
            let order = [6, 5, 4, 3, 2, 1];
            let s = [-&wide, wide.clone(), BigInt::from(0u8)];
            let b = [
                wide.clone(),
                -&wide,
                0u8.into(),
                1u8.into(),
                2u8.into(),
                3u8.into(),
            ];
            let actual = corrected_bowl_pours(&drop, ordinal, &s, &b, order).unwrap();
            assert_eq!(actual.pours, oracle(&drop, ordinal, &s, &b, order));
        }
    }
    for order in [[0, 2, 3, 4, 5, 6], [7, 2, 3, 4, 5, 6], [1, 1, 3, 4, 5, 6]] {
        assert!(corrected_bowl_pours(&7u8.into(), 1, &stones(), &bowls(), order).is_err());
    }
    for ordinal in [0, 47, usize::MAX] {
        assert!(corrected_bowl_pours(
            &7u8.into(),
            ordinal,
            &stones(),
            &bowls(),
            [1, 2, 3, 4, 5, 6]
        )
        .is_err());
    }
}

fn reject(handler: &BowlAliasPatch09, mut context: MonsterContext) {
    let before = context.clone();
    assert!(handler.handle(&mut context).is_err());
    assert_eq!(context, before);
}

#[test]
fn stage19_atomicity() {
    let handler = BowlAliasPatch09 {
        drop_ordinal: 46,
        stone_values: stones(),
        old_bowls: bowls(),
    };
    let base = predecessor(7u8.into(), 46);
    reject(&handler, MonsterContext::new(0u8.into(), 1u8.into()));
    let mut missing = base.clone();
    missing.discovery09_fixed_bowl_pours_observation = None;
    reject(&handler, missing);
    let mut missing = base.clone();
    missing.patch08_permutation_observation = None;
    reject(&handler, missing);
    let mut corrupt = base.clone();
    corrupt
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .order = [1, 1, 3, 4, 5, 6];
    reject(&handler, corrupt);
    let mut corrupt = base.clone();
    corrupt
        .discovery09_fixed_bowl_pours_observation
        .as_mut()
        .unwrap()
        .pours[0] += 1u8;
    reject(&handler, corrupt);
    let mut corrupt = base.clone();
    corrupt
        .discovery09_fixed_bowl_pours_observation
        .as_mut()
        .unwrap()
        .drop_ordinal = 1;
    reject(&handler, corrupt);
    let mut corrupt = base.clone();
    corrupt.metrics.bump("patch09.applied");
    reject(&handler, corrupt);
    let mut applied = base;
    handler.handle(&mut applied).unwrap();
    reject(&handler, applied);
}
