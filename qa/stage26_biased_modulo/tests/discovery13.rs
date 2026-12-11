use rust_az_stage26_biased_modulo_qa::{
    legacy_pick, preimage_count, quotient_remainder_limit, ring_answer, total_preimages, M_OLD,
};

#[test]
fn domain_and_legacy_mapping_guards() {
    assert_eq!(legacy_pick(0, 5), None);
    assert_eq!(legacy_pick(M_OLD + 1, 5), None);
    assert_eq!(legacy_pick(1, 0), None);
    assert_eq!(legacy_pick(1, M_OLD + 1), None);
    assert_eq!(legacy_pick(1, 5), Some(1));
    assert_eq!(legacy_pick(2, 5), Some(2));
    assert_eq!(legacy_pick(5, 5), Some(5));
    assert_eq!(legacy_pick(6, 5), Some(1));
    assert_eq!(legacy_pick(M_OLD, 5), Some(2));
    assert_eq!(legacy_pick(M_OLD, M_OLD), Some(M_OLD));
    println!("STAGE26_DOMAIN_AND_MAPPING=PASS");
}

#[test]
fn exact_distribution_cases() {
    let cases = [1_u128, 2, 3, 5, M_OLD - 1, M_OLD];
    for n in cases {
        let (q, r, limit) = quotient_remainder_limit(n).expect("N diapazonu düzgündür");
        let first = preimage_count(1, n).expect("ilk nəticə mövcuddur");
        let last = preimage_count(n, n).expect("son nəticə mövcuddur");
        let total = total_preimages(n).expect("cəmi mövcuddur");
        assert_eq!(total, M_OLD, "bütün ilkin qiymətlər hesablanmalıdır");
        assert_eq!(first, if r > 0 { q + 1 } else { q });
        assert_eq!(last, if n <= r { q + 1 } else { q });
        println!(
            "STAGE26_CASE N={} Q={} R={} LIMIT={} FIRST={} LAST={} TOTAL={}",
            n, q, r, limit, first, last, total
        );
    }
    println!("STAGE26_NORMAL=PASS CASES=6");
}

#[test]
fn n5_exact_bias_witness() {
    let counts: Vec<u128> = (1..=5)
        .map(|j| preimage_count(j, 5).expect("N=5 nəticəsi mövcuddur"))
        .collect();
    let q = M_OLD / 5;
    assert_eq!(counts, vec![q + 1, q + 1, q, q, q]);
    assert_eq!(counts.iter().sum::<u128>(), M_OLD);
    assert_eq!(legacy_pick(1, 5), Some(1));
    assert_eq!(legacy_pick(M_OLD, 5), Some(2));
    let rendered = counts
        .iter()
        .map(|value| value.to_string())
        .collect::<Vec<_>>()
        .join(",");
    println!("STAGE26_N5_COUNTS={}", rendered);
}

#[test]
fn rejection_boundary_and_same_ring_witnesses() {
    let (_, _, limit5) = quotient_remainder_limit(5).expect("N=5 düzgündür");
    assert_eq!(limit5, M_OLD - 2);
    let accepted = |x: u128| x <= limit5;
    assert!(accepted(limit5));
    assert!(!accepted(limit5 + 1));
    println!(
        "STAGE26_BOUNDARY_N5=PASS LIMIT={} ACCEPTED_AT_LIMIT=1 REJECTED_AT_LIMIT_PLUS_ONE=1",
        limit5
    );

    let plus = [
        ring_answer(M_OLD, 1, 0).unwrap(),
        ring_answer(M_OLD, 1, 1).unwrap(),
    ];
    assert_eq!(plus, [M_OLD, 1]);
    assert!(plus[0] > limit5 && plus[1] <= limit5);
    println!(
        "STAGE26_RING_N5_PLUS=PASS STEP=1 VALUES={},{} ACCEPT=0,1",
        plus[0], plus[1]
    );

    let minus = [
        ring_answer(M_OLD, -1, 0).unwrap(),
        ring_answer(M_OLD, -1, 1).unwrap(),
        ring_answer(M_OLD, -1, 2).unwrap(),
    ];
    assert_eq!(minus, [M_OLD, M_OLD - 1, M_OLD - 2]);
    assert!(minus[0] > limit5 && minus[1] > limit5 && minus[2] <= limit5);
    println!(
        "STAGE26_RING_N5_MINUS=PASS STEP=-1 VALUES={},{},{} ACCEPT=0,0,1",
        minus[0], minus[1], minus[2]
    );

    let (_, _, limit2) = quotient_remainder_limit(2).expect("N=2 düzgündür");
    let minus2 = [
        ring_answer(M_OLD, -1, 0).unwrap(),
        ring_answer(M_OLD, -1, 1).unwrap(),
    ];
    assert_eq!(limit2, M_OLD - 1);
    assert_eq!(minus2, [M_OLD, M_OLD - 1]);
    assert!(minus2[0] > limit2 && minus2[1] <= limit2);
    println!(
        "STAGE26_RING_N2_MINUS=PASS STEP=-1 VALUES={},{} ACCEPT=0,1",
        minus2[0], minus2[1]
    );

    let (_, _, limit1) = quotient_remainder_limit(1).unwrap();
    let (_, _, limit_m) = quotient_remainder_limit(M_OLD).unwrap();
    assert_eq!(limit1, M_OLD);
    assert_eq!(limit_m, M_OLD);
    println!(
        "STAGE26_NO_REJECTION_N1_M=PASS N1_LIMIT={} NM_LIMIT={}",
        limit1, limit_m
    );
    println!("STAGE26_BOUNDARIES=PASS");
}

#[test]
#[ignore = "Gözlənilən RED: köhnə modulo seçicisinin N=5 paylanması qərəzlidir."]
fn discovery13_biased_modulo_expected_red() {
    let actual: Vec<u128> = (1..=5)
        .map(|j| preimage_count(j, 5).expect("N=5 nəticəsi mövcuddur"))
        .collect();
    let q = M_OLD / 5;
    let expected = vec![q; 5];
    println!(
        "DISCOVERY13_BIASED_MODULO_SELECTION N=5 ACTUAL={:?} EXPECTED={:?}",
        actual, expected
    );
    assert_eq!(
        actual, expected,
        "DISCOVERY13_BIASED_MODULO_SELECTION: bərabər saylar gözlənirdi"
    );
}
