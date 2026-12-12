#![forbid(unsafe_code)]

// Qısa yolun qəbul sərhədi. Hər iki kitabxana əvvəlki, dəyişməz QA mənbəyidir.
use legacy::{legacy_pick, ring_answer, M_OLD};
use ring::{canonical_pick, Selection};
use std::io::{self, BufRead};

fn select(
    first: u128,
    step: i8,
    n: u128,
    pick: impl FnOnce(u128, u128) -> Option<u128>,
) -> Option<Selection> {
    let mut result = canonical_pick(first, step, n)?;
    let x = ring_answer(first, step, result.rejected_steps)?;
    let limit = M_OLD / n * n;
    assert_eq!(x, result.accepted);
    assert!(x <= limit);
    if result.rejected_steps > 0 {
        assert!(first > limit);
        assert!(ring_answer(first, step, result.rejected_steps - 1)? > limit);
    }
    // Köhnə seçici yalnız ilk qəbul edilən qiymətə tətbiq olunur.
    let rank = pick(x, n)?;
    assert_eq!(rank, result.rank);
    result.rank = rank;
    Some(result)
}

fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let mut fields = line.split('\t');
        let id = fields.next().unwrap();
        let n: u128 = fields.next().unwrap().parse().unwrap();
        let first: u128 = fields.next().unwrap().parse().unwrap();
        let step: i8 = fields.next().unwrap().parse().unwrap();
        assert!(fields.next().is_none());
        let mut calls = 0;
        let result = select(first, step, n, |x, bound| {
            calls += 1;
            assert_eq!(bound, n);
            assert!(x <= M_OLD / bound * bound);
            legacy_pick(x, bound)
        });
        match result {
            Some(s) => {
                assert_eq!(calls, 1);
                let (x, k, r) = (s.accepted, s.rejected_steps, s.rank);
                println!("{id}\t{x}\t{k}\t{r}\t{calls}");
            }
            None => {
                assert_eq!(calls, 0);
                println!("{id}\tERR\t{calls}");
            }
        }
    }
}
