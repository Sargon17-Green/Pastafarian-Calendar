#![forbid(unsafe_code)]

/// Köhnə modulo seçicisinin M_OLD sahəsi.
pub const M_OLD: u128 = (1_u128 << 127) - 1;

/// Köhnə seçicinin birbaşa xəritələməsi.
/// Bu funksiya yalnız DISCOVERY13 müşahidə modelidir; istehsala qoşulmur.
pub fn legacy_pick(x: u128, n: u128) -> Option<u128> {
    if x == 0 || x > M_OLD || n == 0 || n > M_OLD {
        return None;
    }
    Some(((x - 1) % n) + 1)
}

/// Tam bölmə, qalıq və PATCH13 üçün yalnız istinad həddi.
pub fn quotient_remainder_limit(n: u128) -> Option<(u128, u128, u128)> {
    if n == 0 || n > M_OLD {
        return None;
    }
    let q = M_OLD / n;
    let r = M_OLD % n;
    let limit = q * n;
    Some((q, r, limit))
}

/// Köhnə seçicinin j nəticəsi üçün dəqiq ilkin qiymət sayı.
pub fn preimage_count(j: u128, n: u128) -> Option<u128> {
    if j == 0 || j > n {
        return None;
    }
    let (q, r, _) = quotient_remainder_limit(n)?;
    Some(if j <= r { q + 1 } else { q })
}

/// Bütün N nəticələrinin ilkin qiymətlərinin cəmi.
pub fn total_preimages(n: u128) -> Option<u128> {
    let (q, r, _) = quotient_remainder_limit(n)?;
    Some(r * (q + 1) + (n - r) * q)
}

/// Eyni cavab halqasının k-cı elementi.
/// Hesablama yalnız qeyri-mənfi u128 modulu ilə aparılır; signed remainder istifadə edilmir.
pub fn ring_answer(first: u128, step: i8, offset: u128) -> Option<u128> {
    if first == 0 || first > M_OLD || (step != -1 && step != 1) {
        return None;
    }
    let base = first - 1;
    let offset = offset % M_OLD;
    let zero_based = if step == 1 {
        (base + offset) % M_OLD
    } else {
        (base + M_OLD - offset) % M_OLD
    };
    Some(zero_based + 1)
}
