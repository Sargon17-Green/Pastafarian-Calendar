use num_bigint::BigInt;
use pastafarian_calendar_rust_az::patch08_permutation_rank::{
    old_permutation_unrank0, order_patch_from_value,
};

fn csv(order: [u8; 6]) -> String {
    order
        .iter()
        .map(u8::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

#[test]
fn reconstructed_rank_boundary_matrix() {
    for rank1 in 1..=720usize {
        // Reconstructed wrong caller, not a historical production execution.
        let legacy = old_permutation_unrank0(rank1);
        let corrected = order_patch_from_value(&BigInt::from(rank1)).unwrap();
        let legacy_text = match legacy {
            Ok(order) => csv(order),
            Err(_) => "ERR".to_owned(),
        };
        println!(
            "RECON08 rank1={rank1} legacy={legacy_text} corrected={}",
            csv(corrected.order)
        );
    }
}

#[test]
#[ignore = "isolated reconstructed RED; execute explicitly"]
fn reconstructed_rank_boundary_strict_red() {
    let legacy = old_permutation_unrank0(1).unwrap();
    assert_eq!(
        legacy,
        [1, 2, 3, 4, 5, 6],
        "RECON08_UNADJUSTED_RANK_DIVERGENCE"
    );
}
