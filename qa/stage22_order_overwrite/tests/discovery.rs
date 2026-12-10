use rust_az_stage22_qa::legacy_order_overwrite;

fn csv<T: ToString>(a: &[T]) -> String {
    a.iter()
        .map(ToString::to_string)
        .collect::<Vec<_>>()
        .join(",")
}

#[test]
fn observed_matrix() {
    let mut divergence = 0;
    let mut round_diff = [0usize; 12];
    for rank in 1..=720 {
        let v = legacy_order_overwrite(rank);
        assert_eq!(v.rounds.len(), 12);
        println!(
            "D46 {} {} {}",
            rank,
            csv(&v.drop46_order),
            csv(&v.drop46_bowls)
        );
        for (i, r) in v.rounds.iter().enumerate() {
            if r.order != v.drop46_order {
                round_diff[i] += 1;
            }
            println!(
                "POST {} {} {} {} {}",
                rank,
                i + 1,
                r.sum,
                csv(&r.order),
                csv(&r.bowls)
            );
        }
        assert_eq!(v.query_order, v.rounds[11].order);
        if v.query_order != v.drop46_order {
            divergence += 1;
        }
        println!("FINAL {} {}", rank, csv(&v.query_order));
    }
    assert_eq!(divergence, 718);
    assert_eq!(
        round_diff,
        [720, 720, 720, 720, 717, 720, 719, 720, 719, 719, 719, 718]
    );
    println!("STAGE22_MATRIX=PASS ROWS=720 ROUNDS=8640 DIVERGENCE=718 EQUAL=2");
}

#[test]
#[ignore = "qəsdən RED: ayrıca icra edilir"]
fn strict_order46_regression() {
    let v = legacy_order_overwrite(1);
    assert_eq!(
        v.query_order, v.drop46_order,
        "DISCOVERY11_ORDER46_OVERWRITE"
    );
}
