#![forbid(unsafe_code)]

use num_bigint::BigUint;
use num_traits::{One, ToPrimitive, Zero};
use rust_az_stage27_canonical_ring_qa::{canonical_pick, pick_in, M};

pub const MAX_DIGITS: usize = 253;
pub const LITERAL_BUDGET: u64 = 1_000_000;

#[derive(Debug, PartialEq, Eq)]
pub struct Receipt {
    pub digits: usize,
    pub space: BigUint,
    pub initial: BigUint,
    pub limit: BigUint,
    pub accepted: BigUint,
    pub rejected: BigUint,
    pub rank: BigUint,
    pub route: &'static str,
}

// Köhnə qısa yol saxlanır. Geniş halqa ayrıca QA qatında işləyir.
pub fn dispatch(first: u128, step: i8, n: &BigUint) -> Option<Receipt> {
    dispatch_in(M, first, step, n)
}

// Kiçildilmiş halqalar müstəqil literal sınaq üçündür.
pub fn dispatch_in(base: u128, first: u128, step: i8, n: &BigUint) -> Option<Receipt> {
    if base < 2 || base > M || first == 0 || first > base || n.is_zero() {
        return None;
    }
    if step != -1 && step != 1 {
        return None;
    }
    let m = BigUint::from(base);
    if n <= &m {
        let size = n.to_u128()?;
        let old = if base == M {
            canonical_pick(first, step, size)?
        } else {
            pick_in(base, first, step, size)?
        };
        return Some(Receipt {
            digits: 1,
            space: m.clone(),
            initial: BigUint::from(first),
            limit: &m - &m % n,
            accepted: BigUint::from(old.accepted),
            rejected: BigUint::from(old.rejected_steps),
            rank: BigUint::from(old.rank),
            route: "SHORT",
        });
    }
    wide_layer(base, first, step, n, &m)
}

fn wide_layer(base: u128, first: u128, step: i8, n: &BigUint, m: &BigUint) -> Option<Receipt> {
    let one = BigUint::one();
    let mut digits = 1;
    let mut space = m.clone();
    while &space < n {
        if digits == MAX_DIGITS {
            return None;
        }
        digits += 1;
        space *= m;
    }
    // Eyni first/step sırası, aşağı mərtəbədən başlayaraq.
    let mut initial = one.clone();
    let mut weight = one.clone();
    let mut digit = first - 1;
    for _ in 0..digits {
        initial += &weight * BigUint::from(digit);
        weight *= m;
        digit = if step == 1 {
            if digit == base - 1 {
                0
            } else {
                digit + 1
            }
        } else if digit == 0 {
            base - 1
        } else {
            digit - 1
        };
    }
    assert_eq!(weight, space);
    let limit = (&space / n) * n;
    // Rədd edilənlər yalnız [L+1,S] vahid intervalındadır.
    let (target, distance) = if initial <= limit {
        (initial.clone(), BigUint::zero())
    } else if step == 1 {
        (one.clone(), &space - &initial + &one)
    } else {
        (limit.clone(), &initial - &limit)
    };
    // Kiçik məsafədə yazılı vahid addımlar həqiqətən icra olunur.
    // Böyük məsafədə sübut edilən ilk sərhəd və say saxlanır.
    let (accepted, rejected, route) = match distance.to_u64() {
        Some(d) if d <= LITERAL_BUDGET => {
            let mut w = initial.clone();
            let mut count = 0u64;
            while w > limit {
                if count == LITERAL_BUDGET {
                    return None;
                }
                if step == 1 {
                    if w == space {
                        w = one.clone();
                    } else {
                        w += &one;
                    }
                } else {
                    w -= &one;
                }
                count += 1;
            }
            assert_eq!(w, target);
            assert_eq!(count, d);
            (w, BigUint::from(count), "LITERAL")
        }
        _ => (target, distance, "JUMP"),
    };
    assert!(!accepted.is_zero() && accepted <= limit);
    let rank = (&accepted - &one) % n + &one;
    Some(Receipt {
        digits,
        space,
        initial,
        limit,
        accepted,
        rejected,
        rank,
        route,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn invalid_inputs() {
        let n = BigUint::from(5u8);
        assert!(dispatch(0, 1, &n).is_none());
        assert!(dispatch(M + 1, -1, &n).is_none());
        assert!(dispatch(1, 0, &n).is_none());
        assert!(dispatch(1, 2, &n).is_none());
        assert!(dispatch(1, -2, &n).is_none());
        assert!(dispatch(1, 1, &BigUint::zero()).is_none());
        assert!(dispatch_in(1, 1, 1, &n).is_none());
        assert!(dispatch_in(M + 1, 1, 1, &n).is_none());
        let beyond = BigUint::from(M).pow(MAX_DIGITS as u32) + BigUint::one();
        assert!(dispatch(1, 1, &beyond).is_none());
    }

    #[test]
    fn historical_red_stays_red() {
        let n = M + 1;
        assert_eq!(canonical_pick(1, 1, n), None);
        let result = dispatch(1, 1, &BigUint::from(n)).unwrap();
        assert_eq!(result.rank, BigUint::from(n));
        assert_eq!(result.digits, 2);
        assert_eq!(result.route, "LITERAL");
    }

    #[test]
    fn huge_rejection_is_exact() {
        let n = BigUint::parse_bytes(b"5062017463721299103805127922024448000000", 10).unwrap();
        let count =
            BigUint::parse_bytes(b"3330466264504608952828161368609574092803", 10).unwrap();
        let result = dispatch(1, -1, &n).unwrap();
        assert_eq!(result.rejected, count);
        assert_eq!(result.rank, n);
        assert_eq!(result.rejected.bits(), 132);
        assert_eq!(result.route, "JUMP");
    }
}
