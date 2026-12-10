use num_bigint::BigInt;
use num_integer::Integer;
use std::collections::BTreeSet;

use pastafarian_calendar_rust_az::discovery10_in_place_stir::legacy_in_place_stir;
use pastafarian_calendar_rust_az::patch09_bowl_alias::observe_bowl_alias_patch09;
use pastafarian_calendar_rust_az::patch10_snapshot_stir::{
    observe_snapshot_stir, snapshot_stir, SnapshotStirInput, SnapshotStirPatch10,
};
use pastafarian_calendar_rust_az::{MonsterContext, MonsterMetrics, PhaseHandler};

fn stones() -> [BigInt; 5] {
    [2u8, 3, 5, 7, 11].map(BigInt::from)
}

fn bowls() -> [BigInt; 6] {
    [11u8, 23, 37, 53, 71, 97].map(BigInt::from)
}

fn save(value: BigInt) -> BigInt {
    let modulus = (BigInt::from(1u8) << 127usize) - BigInt::from(1u8);
    BigInt::from(1u8) + (value - BigInt::from(1u8)).mod_floor(&modulus)
}

fn pours(
    drop: &BigInt,
    ordinal: usize,
    stone_values: &[BigInt; 5],
    old_bowls: &[BigInt; 6],
    alias: [u8; 6],
) -> [BigInt; 6] {
    let square = drop * drop;
    std::array::from_fn(|position| {
        if position >= 3 {
            return BigInt::from(0u8);
        }
        let input = &square
            + (&stone_values[position] * &old_bowls[usize::from(alias[position] - 1)])
            + BigInt::from((2 * position + 3) * ordinal);
        save(input)
    })
}

fn snapshot_oracle(
    drop: &BigInt,
    ordinal: usize,
    stone_values: &[BigInt; 5],
    old_bowls: &[BigInt; 6],
    alias: [u8; 6],
) -> ([BigInt; 6], [BigInt; 6]) {
    let expected_pours = pours(drop, ordinal, stone_values, old_bowls, alias);
    let vault_old = old_bowls.clone();
    let pending = std::array::from_fn(|position| {
        let bowl = usize::from(alias[position] - 1);
        let left = usize::from(alias[(position + 5) % 6] - 1);
        let right = usize::from(alias[(position + 1) % 6] - 1);
        let stone = [0usize, 1, 2, 3, 4, 0][position];
        let sum = &vault_old[bowl]
            + (BigInt::from(2u8) * &vault_old[left])
            + (BigInt::from(3u8) * &vault_old[right])
            + &expected_pours[position]
            + drop
            + &stone_values[stone];
        let raw = (&sum * &sum)
            + (BigInt::from(5u8) * &vault_old[left] * &vault_old[right])
            + BigInt::from(ordinal * (position + 1));
        save(raw)
    });
    let mut after = vault_old;
    for position in 0..6 {
        after[usize::from(alias[position] - 1)] = pending[position].clone();
    }
    (pending, after)
}

fn next_order(alias: &mut [u8; 6]) -> bool {
    let Some(pivot) = (0..5)
        .rev()
        .find(|&position| alias[position] < alias[position + 1])
    else {
        return false;
    };
    let successor = (pivot + 1..6)
        .rev()
        .find(|&position| alias[position] > alias[pivot])
        .unwrap();
    alias.swap(pivot, successor);
    alias[pivot + 1..].reverse();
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
    let mut context = observe_bowl_alias_patch09(
        0u8.into(),
        1u8.into(),
        1,
        drop,
        ordinal,
        [2u8, 3, 5].map(BigInt::from),
        bowls(),
    )
    .unwrap();
    context.patch10_snapshot_stir_input = Some(SnapshotStirInput {
        stones: stones(),
        bowls: bowls(),
    });
    context
}

fn route(drop: BigInt, ordinal: usize) -> MonsterContext {
    observe_snapshot_stir(0u8.into(), 1u8.into(), 1, drop, ordinal, stones(), bowls()).unwrap()
}

#[test]
fn stage21_matrix() {
    let mut alias = [1u8, 2, 3, 4, 5, 6];
    let mut differences = [0usize; 6];
    let mut unique_raw = BTreeSet::new();
    let mut unique_physical = BTreeSet::new();

    for rank in 1..=720usize {
        let drop = BigInt::from(rank);
        let prior = predecessor(drop.clone(), 46);
        let actual = route(drop.clone(), 46);
        let observed = actual.patch10_snapshot_stir_observation.as_ref().unwrap();
        let expected_pours = pours(&drop, 46, &stones(), &bowls(), alias);
        let (expected_positions, expected_after) =
            snapshot_oracle(&drop, 46, &stones(), &bowls(), alias);
        let legacy =
            legacy_in_place_stir(&drop, 46, &stones(), &bowls(), alias, &expected_pours).unwrap();

        assert_eq!(observed.alias, alias);
        assert_eq!(observed.drop_ordinal, 46);
        assert_eq!(observed.drop_value, drop);
        assert_eq!(observed.stones, stones());
        assert_eq!(observed.before, bowls());
        assert_eq!(observed.pours, expected_pours);
        assert_eq!(observed.positions, expected_positions);
        assert_eq!(observed.after, expected_after);
        assert_ne!(observed.after, legacy.after);
        assert_eq!(
            actual.patch08_permutation_observation,
            prior.patch08_permutation_observation
        );
        assert_eq!(
            actual.discovery09_fixed_bowl_pours_observation,
            prior.discovery09_fixed_bowl_pours_observation
        );
        assert_eq!(
            actual.patch09_bowl_alias_observation,
            prior.patch09_bowl_alias_observation
        );
        assert_eq!(actual.metrics.get("patch10.snapshot_stir.calls"), 1);
        assert_eq!(
            actual.metrics.get("dispatcher.handler.completed"),
            prior.metrics.get("dispatcher.handler.completed") + 1
        );

        for position in 0..6 {
            if legacy.positions[position] != observed.positions[position] {
                differences[position] += 1;
            }
            unique_raw.insert(observed.positions[position].clone());
        }
        unique_physical.insert(observed.after.clone());

        println!(
            "STAGE21_RAW rank={} alias={} pours={} snapshot={} physical={} legacy={}",
            rank,
            csv(&observed.alias),
            csv(&observed.pours),
            csv(&observed.positions),
            csv(&observed.after),
            csv(&legacy.positions)
        );
        assert_eq!(next_order(&mut alias), rank < 720);
    }

    assert_eq!(differences, [0, 720, 720, 720, 720, 720]);
    assert_eq!(unique_raw.len(), 4181);
    assert_eq!(unique_physical.len(), 720);
    println!(
        "STAGE21_MATRIX=PASS ROWS=720 VALUES=4320 DIFFERENT_FROM_STAGE20=3600 EQUAL=720 PHYSICAL=720 UNIQUE_RAW=4181 BOUNDARIES=6"
    );
}

#[test]
fn stage21_boundaries() {
    let wide = BigInt::from(1u8) << 300usize;
    let stone_values = [
        -wide.clone(),
        wide.clone(),
        BigInt::from(0u8),
        BigInt::from(7u8),
        -wide.clone(),
    ];
    let old_bowls = [
        wide.clone(),
        -wide.clone(),
        BigInt::from(0u8),
        BigInt::from(1u8),
        BigInt::from(2u8),
        BigInt::from(3u8),
    ];
    let alias = [6u8, 1, 5, 2, 4, 3];

    for drop in [-wide.clone(), BigInt::from(0u8), wide.clone()] {
        for ordinal in [1usize, 46usize] {
            let expected_pours = pours(&drop, ordinal, &stone_values, &old_bowls, alias);
            let (expected_positions, expected_after) =
                snapshot_oracle(&drop, ordinal, &stone_values, &old_bowls, alias);
            let actual = snapshot_stir(
                &drop,
                ordinal,
                &stone_values,
                &old_bowls,
                alias,
                &expected_pours,
            )
            .unwrap();
            assert_eq!(actual.pours, expected_pours);
            assert_eq!(actual.stones, stone_values);
            assert_eq!(actual.positions, expected_positions);
            assert_eq!(actual.after, expected_after);
            println!(
                "STAGE21_BOUNDARY drop={} ordinal={} stones={} bowls={} alias={} pours={} snapshot={} physical={}",
                drop,
                ordinal,
                csv(&stone_values),
                csv(&old_bowls),
                csv(&alias),
                csv(&actual.pours),
                csv(&actual.positions),
                csv(&actual.after)
            );
        }
    }
}

fn reject(handler: &SnapshotStirPatch10, mut context: MonsterContext) {
    let before = context.clone();
    assert!(handler.handle(&mut context).is_err());
    assert_eq!(context, before);
}

fn handler(ordinal: usize) -> SnapshotStirPatch10 {
    SnapshotStirPatch10 {
        drop_ordinal: ordinal,
        stones: stones(),
        old_bowls: bowls(),
    }
}

#[test]
fn stage21_atomicity_and_rejection() {
    let h = handler(46);
    let base = predecessor(7u8.into(), 46);

    reject(&h, MonsterContext::new(0u8.into(), 1u8.into()));

    let mut missing = base.clone();
    missing.patch08_permutation_observation = None;
    reject(&h, missing);

    let mut missing = base.clone();
    missing.discovery09_fixed_bowl_pours_observation = None;
    reject(&h, missing);

    let mut missing = base.clone();
    missing.patch09_bowl_alias_observation = None;
    reject(&h, missing);

    let mut missing_input = base.clone();
    missing_input.patch10_snapshot_stir_input = None;
    reject(&h, missing_input);

    let predecessor_counters = [
        "discovery07.grind.calls",
        "patch07.applied",
        "patch08.applied",
        "discovery09.fixed_bowl_pours.calls",
        "patch09.applied",
    ];
    for missing_counter in predecessor_counters {
        let mut context = base.clone();
        context.metrics = MonsterMetrics::default();
        for counter in predecessor_counters {
            if counter != missing_counter {
                context.metrics.bump(counter);
            }
        }
        reject(&h, context);

        let mut duplicate = base.clone();
        duplicate.metrics.bump(missing_counter);
        reject(&h, duplicate);
    }

    for invalid_alias in [
        [0u8, 2, 3, 4, 5, 6],
        [7u8, 2, 3, 4, 5, 6],
        [1u8, 1, 3, 4, 5, 6],
    ] {
        let mut context = base.clone();
        context
            .patch09_bowl_alias_observation
            .as_mut()
            .unwrap()
            .bowl_alias = invalid_alias;
        reject(&h, context);
    }

    let mut wrong_pour = base.clone();
    wrong_pour
        .patch09_bowl_alias_observation
        .as_mut()
        .unwrap()
        .pours[0] += 1u8;
    reject(&h, wrong_pour);

    let mut wrong_drop = base.clone();
    wrong_drop
        .patch08_permutation_observation
        .as_mut()
        .unwrap()
        .drop_value += 1u8;
    reject(&h, wrong_drop);

    let mut wrong_ordinal = base.clone();
    wrong_ordinal
        .discovery09_fixed_bowl_pours_observation
        .as_mut()
        .unwrap()
        .drop_ordinal = 45;
    reject(&h, wrong_ordinal);

    let mut wrong_fixed_ids = base.clone();
    wrong_fixed_ids
        .discovery09_fixed_bowl_pours_observation
        .as_mut()
        .unwrap()
        .fixed_bowl_ids = [2, 1, 3];
    reject(&h, wrong_fixed_ids);

    let mut mixed_stage20 = base.clone();
    mixed_stage20
        .metrics
        .bump("discovery10.in_place_stir.calls");
    reject(&h, mixed_stage20);

    let mut wrong_valid_alias = base.clone();
    wrong_valid_alias
        .patch09_bowl_alias_observation
        .as_mut()
        .unwrap()
        .bowl_alias = [6, 5, 4, 3, 2, 1];
    reject(&h, wrong_valid_alias);

    let mut wrong_input_bowls = base.clone();
    wrong_input_bowls
        .patch10_snapshot_stir_input
        .as_mut()
        .unwrap()
        .bowls[5] += 1u8;
    reject(&h, wrong_input_bowls);

    let mut wrong_input_stones = base.clone();
    wrong_input_stones
        .patch10_snapshot_stir_input
        .as_mut()
        .unwrap()
        .stones[4] += 1u8;
    reject(&h, wrong_input_stones);

    let mut wrong_handler_bowls = handler(46);
    wrong_handler_bowls.old_bowls[5] += 1u8;
    reject(&wrong_handler_bowls, base.clone());

    let mut wrong_handler_stones = handler(46);
    wrong_handler_stones.stones[4] += 1u8;
    reject(&wrong_handler_stones, base.clone());

    let seven = BigInt::from(7u8);
    for invalid_ordinal in [0usize, 47usize, usize::MAX] {
        reject(&handler(invalid_ordinal), base.clone());
        let valid_alias = [1u8, 2, 3, 4, 5, 6];
        let expected_pours = pours(&seven, 46, &stones(), &bowls(), valid_alias);
        assert!(snapshot_stir(
            &seven,
            invalid_ordinal,
            &stones(),
            &bowls(),
            valid_alias,
            &expected_pours
        )
        .is_err());
    }

    let expected_pours = pours(&seven, 46, &stones(), &bowls(), [1, 2, 3, 4, 5, 6]);
    for invalid_alias in [
        [0u8, 2, 3, 4, 5, 6],
        [7u8, 2, 3, 4, 5, 6],
        [1u8, 1, 3, 4, 5, 6],
    ] {
        assert!(snapshot_stir(
            &seven,
            46,
            &stones(),
            &bowls(),
            invalid_alias,
            &expected_pours
        )
        .is_err());
    }
    let mut corrupt_pours = expected_pours;
    corrupt_pours[5] += 1u8;
    assert!(snapshot_stir(
        &seven,
        46,
        &stones(),
        &bowls(),
        [1, 2, 3, 4, 5, 6],
        &corrupt_pours
    )
    .is_err());

    let mut applied = base;
    h.handle(&mut applied).unwrap();
    assert_eq!(applied.metrics.get("patch10.snapshot_stir.calls"), 1);
    reject(&h, applied);

    println!("STAGE21_ATOMICITY=PASS");
}
