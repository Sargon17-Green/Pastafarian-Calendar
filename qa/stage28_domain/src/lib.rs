#![forbid(unsafe_code)]
#![cfg(test)]

// Əvvəlki normativ istinad öz mənbəyindən, dəyişiklik edilmədən yüklənir.
#[allow(dead_code)]
#[rustfmt::skip]
#[path = "../../../tests/support/normative_oracle.rs"]
mod normative_oracle;

use normative_oracle::{choose_rank, AnswerStream};
use num_bigint::BigUint;
use num_traits::ToPrimitive;
use rust_az_stage26_biased_modulo_qa::{legacy_pick, M_OLD};
use rust_az_stage27_canonical_ring_qa::{canonical_pick, M};

fn observe(n: u128, first: u128, step: i8) -> (Option<u128>, Option<u128>, u128) {
    let legacy = legacy_pick(first, n);
    let short = canonical_pick(first, step, n).map(|s| s.rank);
    let stream = AnswerStream {
        first: BigUint::from(first),
        direction_step: step,
    };
    let rank = choose_rank(&stream, &BigUint::from(n));
    let normative = rank.to_u128().expect("Dərəcə u128 sahəsinə sığmalıdır");
    assert!((1..=n).contains(&normative));
    (legacy, short, normative)
}

fn field(rank: Option<u128>) -> String {
    match rank {
        Some(value) => value.to_string(),
        None => "NONE".to_owned(),
    }
}

fn check_row(id: usize, n: u128, first: u128, step: i8) {
    let (legacy, short, normative) = observe(n, first, step);
    if n <= M {
        assert!(legacy.is_some());
        assert_eq!(short, Some(normative));
    } else {
        assert_eq!(legacy, None);
        assert_eq!(short, None);
    }
    let legacy = field(legacy);
    let short = field(short);
    println!("DISCOVERY14_ROW\t{id}\t{n}\t{first}\t{step}\t{legacy}\t{short}\t{normative}");
}

#[test]
fn domain_matrix() {
    assert_eq!(M_OLD, M);
    assert_eq!(normative_oracle::m_biguint(), BigUint::from(M));
    let mut id = 0;
    // Yalnız bu sabit girişlərdə istinad dövrü ən çox iki imtina edir.
    println!();
    for n in [M - 1, M, M + 1, M + 2, 2 * M, 2 * M + 1] {
        for first in [1, 2, M - 1, M] {
            for step in [-1, 1] {
                id += 1;
                check_row(id, n, first, step);
            }
        }
    }
    assert_eq!(id, 48);
}

#[test]
#[ignore = "Qısa seçimin sərhədini normativ dispetçerlə ayrıca tutuşdur"]
fn strict_short_domain() {
    let n = M + 1;
    let (legacy, short, normative) = observe(n, 1, 1);
    assert_eq!(legacy, None);
    assert_eq!(normative, n);
    assert_eq!(short, Some(normative), "DISCOVERY14_SHORT_DOMAIN");
}
