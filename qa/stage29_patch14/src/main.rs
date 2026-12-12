#![forbid(unsafe_code)]

#[allow(dead_code)]
#[rustfmt::skip]
#[path = "../../../tests/support/normative_oracle.rs"]
mod normative_oracle;

use num_bigint::BigUint;
use num_traits::One;
use rust_az_stage26_biased_modulo_qa::legacy_pick;
use rust_az_stage27_canonical_ring_qa::{canonical_pick, M};
use rust_az_stage29_patch14_qa::{dispatch, dispatch_in};

fn row(id: &str, base: u128, n: &BigUint, first: u128, step: i8) -> BigUint {
    let r = if base == M {
        dispatch(first, step, n)
    } else {
        dispatch_in(base, first, step, n)
    }
    .expect("Qanuni giriş");
    println!(
        "{id}\t{base}\t{n}\t{first}\t{step}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
        r.digits, r.space, r.initial, r.limit, r.accepted, r.rejected, r.rank, r.route
    );
    r.rank
}

fn factorial(n: u32) -> BigUint {
    (1..=n).fold(BigUint::one(), |a, b| a * b)
}

fn names(k: u32) -> BigUint {
    (48 - k..=47).fold(BigUint::one(), |a, b| a * b)
}

fn main() {
    let mut id = 0;
    for m in 2u128..=8 {
        for n in 1..=m.pow(3).min(140) {
            for first in 1..=m {
                for step in [-1, 1] {
                    id += 1;
                    row(&format!("S{id}"), m, &BigUint::from(n), first, step);
                }
            }
        }
    }
    assert_eq!(id, 7836);
    id = 0;
    for n in [M - 1, M, M + 1, M + 2, 2 * M, 2 * M + 1] {
        for first in [1, 2, M - 1, M] {
            for step in [-1, 1] {
                id += 1;
                let size = BigUint::from(n);
                let rank = row(&format!("D{id}"), M, &size, first, step);
                let stream = normative_oracle::AnswerStream {
                    first: BigUint::from(first),
                    direction_step: step,
                };
                assert_eq!(rank, normative_oracle::choose_rank(&stream, &size));
                if n > M {
                    assert!(legacy_pick(first, n).is_none());
                    assert!(canonical_pick(first, step, n).is_none());
                } else {
                    assert_eq!(
                        rank,
                        BigUint::from(canonical_pick(first, step, n).unwrap().rank)
                    );
                }
            }
        }
    }
    assert_eq!(id, 48);
    let m = BigUint::from(M);
    let one = BigUint::one();
    let p2 = m.pow(2);
    let p3 = m.pow(3);
    let composition = BigUint::parse_bytes(
        b"88188610661218998730479348148499174290556866510515790050322945205040359156522439817076486280000",
        10,
    )
    .unwrap();
    let sizes = [
        BigUint::from(u128::MAX),
        &one << 128usize,
        &p2 - &one,
        p2.clone(),
        &p2 + &one,
        p3.clone(),
        &p3 + &one,
        names(25),
        names(26),
        names(47),
        composition,
        factorial(5640) / factorial(120).pow(47),
        BigUint::from(47u8).pow(5778),
    ];
    id = 0;
    for n in sizes {
        for first in [1, 2, M - 1, M] {
            for step in [-1, 1] {
                id += 1;
                row(&format!("B{id}"), M, &n, first, step);
            }
        }
    }
    assert_eq!(id, 104);
    println!("PATCH14_ROWS=7988");
}
