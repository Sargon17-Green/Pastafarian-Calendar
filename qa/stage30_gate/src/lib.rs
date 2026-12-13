#![forbid(unsafe_code)]

use num_bigint::BigInt;
use num_traits::{Signed, Zero};

const FOUNDATION: i64 = -15_055_671;

// Tarixi qüsur ayrıca QA yolunda qəsdən saxlanır.
fn old_gate_question_day(magnitude: &BigInt) -> BigInt {
    BigInt::from(FOUNDATION) + magnitude
}

// Faktiki QA çağırışında istiqamət itirilir; düzəliş Stage31-ə aiddir.
pub fn legacy_gate_query<T>(
    signed_step: &BigInt,
    query: impl FnOnce(&BigInt, &BigInt) -> T,
) -> Option<T> {
    if signed_step.is_zero() {
        return None;
    }
    let base = BigInt::from(FOUNDATION);
    let day = old_gate_question_day(&signed_step.abs());
    Some(query(&base, &day))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn observe(step: &BigInt) -> (BigInt, BigInt) {
        legacy_gate_query(step, |base, day| (base.clone(), day.clone()))
            .expect("Sıfır olmayan darvaza addımı")
    }

    #[test]
    fn direction_matrix() {
        let mut id = 0;
        println!();
        for magnitude in [
            BigInt::from(1),
            BigInt::from(2),
            BigInt::from(3),
            BigInt::from(922),
            BigInt::from(1u8) << 64usize,
            BigInt::from(1u8) << 127usize,
            BigInt::from(1u8) << 256usize,
        ] {
            for direction in [1i8, -1i8] {
                let signed = &magnitude * direction;
                let (base, actual) = observe(&signed);
                let expected = BigInt::from(FOUNDATION) + &signed;
                assert_eq!(base, BigInt::from(FOUNDATION));
                if direction > 0 {
                    assert_eq!(actual, expected);
                } else {
                    assert_ne!(actual, expected);
                    assert_eq!(&actual - &expected, &magnitude * 2u8);
                }
                id += 1;
                println!("DISCOVERY15_ROW\t{id}\t{signed}\t{base}\t{actual}\t{expected}");
            }
        }
        assert_eq!(id, 14);
        assert_eq!(
            legacy_gate_query(&BigInt::zero(), |_, _| panic!("Sıfırda çağırış yoxdur")),
            None::<()>
        );
    }

    #[test]
    #[ignore = "Normativ istiqamətlə ayrıca qırmızı sınaq"]
    fn strict_negative_gate_question() {
        let signed = BigInt::from(-1);
        let (_, actual) = observe(&signed);
        let expected = BigInt::from(FOUNDATION) - BigInt::from(1);
        assert_eq!(actual, expected, "DISCOVERY15_NEGATIVE_GATE_QUESTION");
    }
}
