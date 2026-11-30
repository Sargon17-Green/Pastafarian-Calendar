use num_bigint::BigInt;
use pastafarian_calendar_rust_az::discovery07_grind_probe::{
    legacy_grind_row, observe_legacy_grind, GrindRow, LegacyGrindDiscovery07,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};

#[test]
fn stage14_raw_grind_matrix() {
    for ordinal in 1..=11 {
        let context = observe_legacy_grind(BigInt::from(0), BigInt::from(1), ordinal).unwrap();
        let observed = context.discovery07_grind_observation.unwrap();
        assert_eq!(context.metrics.get("patch06.applied"), 1);
        assert_eq!(context.metrics.get("discovery07.grind.calls"), 1);
        assert_eq!(observed.ordinal, ordinal);
        assert_eq!(observed.physical_index, ordinal);
        let actual = match observed.row {
            Some(GrindRow(a, b, c, d, kind)) => format!("{a},{b},{c},{d},{kind}"),
            None => "MISSING".to_owned(),
        };
        println!(
            "STAGE14_RAW ordinal={ordinal} physical={} actual={actual}",
            observed.physical_index
        );
    }
}

#[test]
fn stage14_guard_atomicity() {
    for ordinal in [0, 12, usize::MAX] {
        assert!(legacy_grind_row(ordinal).is_err());
    }
    let handler = LegacyGrindDiscovery07 { ordinal: 1 };
    let mut missing = MonsterContext::new(BigInt::from(0), BigInt::from(1));
    let before = missing.clone();
    assert!(handler.handle(&mut missing).is_err());
    assert_eq!(missing, before);
    let mut valid = observe_legacy_grind(BigInt::from(0), BigInt::from(1), 11).unwrap();
    assert!(valid
        .discovery07_grind_observation
        .as_ref()
        .unwrap()
        .row
        .is_none());
    let before = valid.clone();
    assert!(handler.handle(&mut valid).is_err());
    assert_eq!(valid, before);
}

#[test]
#[ignore = "strict normative RED witness; execute separately"]
fn stage14_strict_red_first_grind() {
    let context = observe_legacy_grind(BigInt::from(0), BigInt::from(1), 1).unwrap();
    assert_eq!(
        context.discovery07_grind_observation.unwrap().row,
        Some(GrindRow(3, 5, 7, 11, 0)),
        "STAGE14 strict normative grind assertion"
    );
}
