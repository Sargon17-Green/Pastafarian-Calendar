use num_bigint::BigInt;
use pastafarian_calendar_rust_az::discovery07_grind_probe::{
    legacy_grind_row, observe_legacy_grind, GrindRow,
};
use pastafarian_calendar_rust_az::patch07_grind_probe::{
    corrected_grind_row, observe_corrected_grind, GrindPatch07, PATCHED_ROWS, SENTINEL,
};
use pastafarian_calendar_rust_az::{MonsterContext, PhaseHandler};

fn raw(row: Option<GrindRow>) -> String {
    match row {
        Some(GrindRow(a, b, c, d, kind)) => format!("{a},{b},{c},{d},{kind}"),
        None => "MISSING".to_owned(),
    }
}

#[test]
fn stage15_raw_matrix() {
    assert_eq!(PATCHED_ROWS.len(), 12);
    assert_eq!(PATCHED_ROWS[0], SENTINEL);
    assert_eq!(SENTINEL, GrindRow(0, 0, 0, 0, u8::MAX));
    println!("STAGE15_SENTINEL {}", raw(Some(PATCHED_ROWS[0])));
    for g in 1..=11 {
        let ctx = observe_corrected_grind(BigInt::from(0), BigInt::from(1), g).unwrap();
        let old = ctx.discovery07_grind_observation.unwrap();
        let new = ctx.patch07_grind_observation.unwrap();
        assert_eq!(old, legacy_grind_row(g).unwrap());
        assert_eq!(new, corrected_grind_row(g).unwrap());
        assert_eq!(ctx.metrics.get("discovery07.grind.calls"), 1);
        assert_eq!(ctx.metrics.get("patch07.applied"), 1);
        println!(
            "STAGE15_RAW ordinal={g} physical={} legacy={} patched={}",
            new.physical_index,
            raw(old.row),
            raw(new.row)
        );
    }
}

#[test]
fn stage15_guard_atomicity() {
    for g in [0, 12, usize::MAX] {
        assert!(corrected_grind_row(g).is_err());
        let mut ctx = observe_legacy_grind(BigInt::from(0), BigInt::from(1), 1).unwrap();
        let before = ctx.clone();
        assert!(GrindPatch07 { ordinal: g }.handle(&mut ctx).is_err());
        assert_eq!(ctx, before);
    }
    let mut ctx = MonsterContext::new(BigInt::from(0), BigInt::from(1));
    let before = ctx.clone();
    assert!(GrindPatch07 { ordinal: 1 }.handle(&mut ctx).is_err());
    assert_eq!(ctx, before);
    let mut ctx = observe_legacy_grind(BigInt::from(0), BigInt::from(1), 1).unwrap();
    let before = ctx.clone();
    assert!(GrindPatch07 { ordinal: 2 }.handle(&mut ctx).is_err());
    assert_eq!(ctx, before);
    let mut ctx = observe_corrected_grind(BigInt::from(0), BigInt::from(1), 11).unwrap();
    let before = ctx.clone();
    assert!(GrindPatch07 { ordinal: 11 }.handle(&mut ctx).is_err());
    assert_eq!(ctx, before);
}
