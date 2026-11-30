-- Frozen input corpus: equal, forward, reverse, and one full SAVE-modulus gap.
CREATE TEMP TABLE discovery05_case_offsets(
    case_id text PRIMARY KEY,
    calc_offset numeric NOT NULL,
    target_offset numeric NOT NULL
);
INSERT INTO discovery05_case_offsets(case_id,calc_offset,target_offset) VALUES
('foundation_equal',0,0),
('before_after',-3,2),
('after_before',2,-3),
('modulus_gap',0,170141183460469231731687303715884105727::numeric);
