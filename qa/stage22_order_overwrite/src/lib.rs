//! DISCOVERY11: sonrakı qarışdırma sıranı əvəz edir (qəsdən saxlanan qüsur).
use num_bigint::BigInt;
use pastafarian_calendar_rust_az::patch01_save::normative_save;
use pastafarian_calendar_rust_az::patch08_permutation_rank::order_patch_from_value;
use pastafarian_calendar_rust_az::patch10_snapshot_stir::observe_snapshot_stir;

pub type Bowls = [BigInt; 6];

#[derive(Debug)]
pub struct Round {
    pub sum: BigInt,
    pub order: [u8; 6],
    pub bowls: Bowls,
}

#[derive(Debug)]
pub struct LegacyResult {
    pub drop46_order: [u8; 6],
    pub drop46_bowls: Bowls,
    pub rounds: Vec<Round>,
    pub query_order: [u8; 6],
}

pub fn legacy_order_overwrite(rank: usize) -> LegacyResult {
    let stones = [2u8, 3, 5, 7, 11].map(BigInt::from);
    let bowls = [11u8, 23, 37, 53, 71, 97].map(BigInt::from);
    let context = observe_snapshot_stir(
        0u8.into(),
        1u8.into(),
        1,
        rank.into(),
        46,
        stones,
        bowls,
    )
    .expect("PATCH10 müşahidəsi");
    let obs = context.patch10_snapshot_stir_observation.unwrap();
    let drop46_order = obs.alias;
    let drop46_bowls = obs.after;
    let mut working_order = drop46_order;
    let mut bowls = drop46_bowls.clone();
    let mut rounds = Vec::with_capacity(12);
    for stir in 1usize..=12 {
        let old = bowls;
        let raw = old.iter().fold(BigInt::from(149 * stir), |a, b| a + b);
        let sum = normative_save(&raw);
        // Qüsur: sorğu üçün nəzərdə tutulan dəyişən də əvəz edilir.
        working_order = order_patch_from_value(&sum).unwrap().order;
        let mut next = old.clone();
        for p in 0..6 {
            let id = usize::from(working_order[p] - 1);
            let left = usize::from(working_order[(p + 5) % 6] - 1);
            let right = usize::from(working_order[(p + 1) % 6] - 1);
            let z = &old[id]
                + BigInt::from(3u8) * &old[left]
                + BigInt::from(5u8) * &old[right]
                + &sum
                + BigInt::from(stir + (p + 1) * (p + 1));
            next[id] = normative_save(&(&z * &z + BigInt::from(7u8) * &old[left] * &old[right]));
        }
        rounds.push(Round {
            sum,
            order: working_order,
            bowls: next.clone(),
        });
        bowls = next;
    }
    LegacyResult {
        drop46_order,
        drop46_bowls,
        rounds,
        query_order: working_order,
    }
}
