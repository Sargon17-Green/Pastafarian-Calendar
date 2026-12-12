#![forbid(unsafe_code)]

pub const M: u128 = (1_u128 << 127) - 1;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Selection {
    pub accepted: u128,
    pub rejected_steps: u128,
    pub rank: u128,
}

/// Eyni normativ halqanın ilk qəbul edilən qiyməti; qərəzsizlik iddiası yoxdur.
pub fn canonical_pick(first: u128, step: i8, n: u128) -> Option<Selection> {
    pick_in(M, first, step, n)
}

/// Kiçildilmiş müstəqil QA sahəsi daxil olmaqla dəqiq hesab.
pub fn pick_in(m: u128, first: u128, step: i8, n: u128) -> Option<Selection> {
    if m == 0 || m > M || first == 0 || first > m || n == 0 || n > m {
        return None;
    }
    if step != 1 && step != -1 {
        return None;
    }

    let limit = m - m % n;
    let (accepted, rejected_steps) = if first <= limit {
        (first, 0)
    } else if step == 1 {
        (1, m - first + 1)
    } else {
        (limit, first - limit)
    };

    Some(Selection {
        accepted,
        rejected_steps,
        rank: (accepted - 1) % n + 1,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn domain() {
        for (m, first, step, n) in [
            (0, 1, 1, 1),
            (M + 1, 1, 1, 1),
            (M, 0, 1, 5),
            (M, M + 1, 1, 5),
            (M, 1, 0, 5),
            (M, 1, 2, 5),
            (M, 1, -2, 5),
            (M, 1, 1, 0),
            (M, 1, 1, M + 1),
        ] {
            assert_eq!(pick_in(m, first, step, n), None);
        }
        assert_eq!(
            canonical_pick(1, -1, 1),
            Some(Selection {
                accepted: 1,
                rejected_steps: 0,
                rank: 1,
            })
        );
    }

    #[test]
    fn exact_bias_witness() {
        let q = M / 5;
        assert_eq!(M % 5, 2);
        assert_eq!(canonical_pick(M, 1, 5).unwrap().rank, 1);
        assert_eq!(canonical_pick(M, -1, 5).unwrap().rank, 5);
        assert_eq!(canonical_pick(M - 1, 1, 5).unwrap().rejected_steps, 2);
        assert_eq!(canonical_pick(M, -1, 5).unwrap().rejected_steps, 2);
        assert_eq!(5 * q + 2, M);
    }

    #[test]
    fn large_offset_without_iteration() {
        let n = 1_u128 << 126;
        let positive = canonical_pick(n + 1, 1, n).unwrap();
        let negative = canonical_pick(M, -1, n).unwrap();
        assert_eq!(positive.accepted, 1);
        assert_eq!(positive.rank, 1);
        assert_eq!(positive.rejected_steps, n - 1);
        assert_eq!(negative.accepted, n);
        assert_eq!(negative.rank, n);
        assert_eq!(negative.rejected_steps, n - 1);
        assert!(negative.rejected_steps > u64::MAX as u128);
    }
}
