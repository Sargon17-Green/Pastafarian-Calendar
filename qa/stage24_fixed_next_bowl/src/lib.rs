#![forbid(unsafe_code)]

// Stage24 üçün yalnız ölçülə bilən sınaq ölçüləri.
pub const RANKS: usize = 720;
pub const BOWL_IDS: usize = 6;
pub const QUERIES: usize = RANKS * BOWL_IDS;
