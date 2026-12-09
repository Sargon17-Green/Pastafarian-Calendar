use num_bigint::BigInt;
use num_integer::Integer;
use pastafarian_calendar_rust_az::discovery10_in_place_stir::{
    legacy_in_place_stir, observe_in_place_stir, InPlaceStirDiscovery10,
};
use pastafarian_calendar_rust_az::patch09_bowl_alias::observe_bowl_alias_patch09;
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};

fn stones() -> [BigInt; 5] {
    [2u8, 3, 5, 7, 11].map(BigInt::from)
}

fn bowls() -> [BigInt; 6] {
    [11u8, 23, 37, 53, 71, 97].map(BigInt::from)
}

fn save(x: BigInt) -> BigInt {
    let m = (BigInt::from(1u8) << 127usize) - BigInt::from(1u8);
    BigInt::from(1u8) + (x - BigInt::from(1u8)).mod_floor(&m)
}

fn pours(d: &BigInt, i: usize, s: &[BigInt; 5], b: &[BigInt; 6], a: [u8; 6]) -> [BigInt; 6] {
    std::array::from_fn(|p| {
        if p < 3 {
            save(d * d + &s[p] * &b[usize::from(a[p] - 1)] + BigInt::from((2 * p + 3) * i))
        } else {
            BigInt::from(0u8)
        }
    })
}

fn oracle(
    d: &BigInt,
    i: usize,
    s: &[BigInt; 5],
    b: &[BigInt; 6],
    a: [u8; 6],
    in_place: bool,
) -> ([BigInt; 6], [BigInt; 6]) {
    let p = pours(d, i, s, b, a);
    let indices = a.map(|x| usize::from(x - 1));
    let mut work = b.clone();
    let mut values = std::array::from_fn(|_| BigInt::from(0u8));
    let q = [0, 1, 2, 3, 4, 0];
    for (j, &id) in indices.iter().enumerate() {
        let l = indices[(j + 5) % 6];
        let r = indices[(j + 1) % 6];
        let read = if in_place { &work } else { b };
        let u = &read[id] + 2u8 * &read[l] + 3u8 * &read[r] + &p[j] + d + &s[q[j]];
        let v = save(&u * &u + 5u8 * &read[l] * &read[r] + BigInt::from(i * (j + 1)));
        work[id] = v.clone();
        values[j] = v;
    }
    (values, work)
}

fn next_order(a: &mut [u8; 6]) -> bool {
    let Some(p) = (0..5).rev().find(|&j| a[j] < a[j + 1]) else {
        return false;
    };
    let q = (p + 1..6).rev().find(|&j| a[j] > a[p]).unwrap();
    a.swap(p, q);
    a[p + 1..].reverse();
    true
}

fn csv<T: ToString>(values: &[T]) -> String {
    values
        .iter()
        .map(ToString::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

fn predecessor(d: BigInt, ordinal: usize) -> MonsterContext {
    observe_bowl_alias_patch09(
        0u8.into(),
        1u8.into(),
        1,
        d,
        ordinal,
        [2u8, 3, 5].map(BigInt::from),
        bowls(),
    )
    .unwrap()
}

fn route(d: BigInt, ordinal: usize) -> MonsterContext {
    observe_in_place_stir(0u8.into(), 1u8.into(), 1, d, ordinal, stones(), bowls()).unwrap()
}

#[test]
fn stage20_matrix() {
    let mut alias = [1, 2, 3, 4, 5, 6];
    let mut counts = [0usize; 6];
    for rank in 1..=720usize {
        let d = BigInt::from(rank);
        let before = predecessor(d.clone(), 46);
        let actual = route(d.clone(), 46);
        let observed = actual
            .discovery10_in_place_stir_observation
            .as_ref()
            .unwrap();
        let expected = oracle(&d, 46, &stones(), &bowls(), alias, true);
        let snapshot = oracle(&d, 46, &stones(), &bowls(), alias, false);
        assert_eq!(observed.alias, alias);
        assert_eq!(observed.before, bowls());
        assert_eq!(observed.drop_ordinal, 46);
        assert_eq!(observed.drop_value, d);
        assert_eq!(observed.pours, pours(&d, 46, &stones(), &bowls(), alias));
        assert_eq!(
            (&observed.positions, &observed.after),
            (&expected.0, &expected.1)
        );
        assert_ne!(observed.after, snapshot.1);
        assert_eq!(
            actual.patch09_bowl_alias_observation,
            before.patch09_bowl_alias_observation
        );
        assert_eq!(actual.metrics.get("discovery10.in_place_stir.calls"), 1);
        assert_eq!(
            actual.metrics.get("dispatcher.handler.completed"),
            before.metrics.get("dispatcher.handler.completed") + 1
        );
        for (j, count) in counts.iter_mut().enumerate() {
            *count += usize::from(observed.positions[j] != snapshot.0[j]);
        }
        println!(
            "STAGE20_RAW rank={} alias={} pours={} legacy={} physical={} snapshot={}",
            rank,
            csv(&alias),
            csv(&observed.pours),
            csv(&observed.positions),
            csv(&observed.after),
            csv(&snapshot.0)
        );
        assert_eq!(next_order(&mut alias), rank < 720);
    }
    assert_eq!(counts, [0, 720, 720, 720, 720, 720]);
    println!("STAGE20_MATRIX=PASS ROWS=720 VALUES=4320 DIFFERENT=3600 EQUAL=720 PHYSICAL=720");
}

#[test]
fn stage20_boundaries() {
    let wide = BigInt::from(1u8) << 300usize;
    let s = [-&wide, wide.clone(), 0u8.into(), 7u8.into(), -&wide];
    let b = [
        wide.clone(),
        -&wide,
        0u8.into(),
        1u8.into(),
        2u8.into(),
        3u8.into(),
    ];
    let a = [6, 1, 5, 2, 4, 3];
    for d in [-&wide, 0u8.into(), wide.clone()] {
        for i in [1, 46] {
            let p = pours(&d, i, &s, &b, a);
            let actual = legacy_in_place_stir(&d, i, &s, &b, a, &p).unwrap();
            let expected = oracle(&d, i, &s, &b, a, true);
            assert_eq!(
                (&actual.positions, &actual.after),
                (&expected.0, &expected.1)
            );
            println!(
                "STAGE20_BOUNDARY drop={} ordinal={} stones={} bowls={} alias={} pours={} legacy={} physical={}",
                d, i, csv(&s), csv(&b), csv(&a), csv(&p), csv(&actual.positions), csv(&actual.after)
            );
        }
    }
    let d = BigInt::from(1u8);
    let p = pours(&d, 1, &s, &b, a);
    for bad in [[0, 1, 5, 2, 4, 3], [7, 1, 5, 2, 4, 3], [6, 6, 5, 2, 4, 3]] {
        assert!(legacy_in_place_stir(&d, 1, &s, &b, bad, &p).is_err());
    }
    for bad in [0, 47, usize::MAX] {
        assert!(legacy_in_place_stir(&d, bad, &s, &b, a, &p).is_err());
    }
    let mut wrong = p;
    wrong[5] += 1u8;
    assert!(legacy_in_place_stir(&d, 1, &s, &b, a, &wrong).is_err());
}

fn reject(h: &InPlaceStirDiscovery10, mut c: MonsterContext) {
    let before = c.clone();
    assert!(h.handle(&mut c).is_err());
    assert_eq!(c, before);
}

#[test]
fn stage20_atomicity() {
    let h = InPlaceStirDiscovery10 {
        drop_ordinal: 46,
        stones: stones(),
        old_bowls: bowls(),
    };
    let base = predecessor(7u8.into(), 46);
    reject(&h, MonsterContext::new(0u8.into(), 1u8.into()));
    let mut c = base.clone();
    c.patch09_bowl_alias_observation = None;
    reject(&h, c);
    let mut c = base.clone();
    c.patch08_permutation_observation = None;
    reject(&h, c);
    let mut c = base.clone();
    c.discovery09_fixed_bowl_pours_observation = None;
    reject(&h, c);
    let mut c = base.clone();
    c.patch09_bowl_alias_observation.as_mut().unwrap().pours[0] += 1u8;
    reject(&h, c);
    let mut c = base.clone();
    c.patch09_bowl_alias_observation
        .as_mut()
        .unwrap()
        .bowl_alias = [1, 1, 3, 4, 5, 6];
    reject(&h, c);
    let mut c = base.clone();
    c.metrics.bump("patch09.applied");
    reject(&h, c);
    let mut c = base.clone();
    c.metrics.bump("discovery10.in_place_stir.calls");
    reject(&h, c);
    let mut c = base;
    h.handle(&mut c).unwrap();
    reject(&h, c);
}

#[test]
#[ignore = "Qəsdən səhv tarixi yol normativ snapshot ilə uyğun gəlməməlidir"]
fn stage20_strict_red() {
    let c = route(1u8.into(), 46);
    let v = c.discovery10_in_place_stir_observation.unwrap();
    let snapshot = oracle(&1u8.into(), 46, &stones(), &bowls(), v.alias, false);
    assert_eq!(
        v.positions, snapshot.0,
        "DISCOVERY10_IN_PLACE_STIR_DIVERGENCE"
    );
}
