-- Independent normative oracle in a separate database; no candidate functions are called.
WITH cases(case_id, c_day, t_day, tag_c_expected, tag_t_expected,
           legacy_expected, chronological_expected, expected) AS (VALUES
    ('pre_same_3_1', -15055674::numeric, -15055672::numeric, 6::numeric, 2::numeric, 4::numeric, 2::numeric, 3::numeric),
    ('post_same_1_3', -15055670::numeric, -15055668::numeric, 3::numeric, 7::numeric, 4::numeric, 2::numeric, 3::numeric),
    ('cross_near', -15055672::numeric, -15055670::numeric, 2::numeric, 3::numeric, 1::numeric, 2::numeric, 3::numeric),
    ('from_foundation', -15055671::numeric, -15055670::numeric, 1::numeric, 3::numeric, 2::numeric, 1::numeric, 2::numeric),
    ('to_foundation', -15055672::numeric, -15055671::numeric, 2::numeric, 1::numeric, 1::numeric, 1::numeric, 2::numeric),
    ('cross_equal_3', -15055672::numeric, -15055669::numeric, 2::numeric, 5::numeric, 3::numeric, 3::numeric, 4::numeric),
    ('same_day', -15055671::numeric, -15055671::numeric, 1::numeric, 1::numeric, 0::numeric, 0::numeric, 1::numeric),
    ('post_2_5', -15055669::numeric, -15055666::numeric, 5::numeric, 11::numeric, 6::numeric, 3::numeric, 4::numeric),
    ('pre_5_2', -15055676::numeric, -15055673::numeric, 10::numeric, 4::numeric, 6::numeric, 3::numeric, 4::numeric),
    ('reverse_cross', -15055670::numeric, -15055672::numeric, 3::numeric, 2::numeric, 1::numeric, 2::numeric, 3::numeric),
    ('far_cross', -1000000000000000000000015055671::numeric, 999999999999999999999984944329::numeric,
        2000000000000000000000000000000::numeric, 2000000000000000000000000000001::numeric,
        1::numeric, 2000000000000000000000000000000::numeric, 2000000000000000000000000000001::numeric),
    ('far_after', 999999999999999999999984944329::numeric, 999999999999999999999984944330::numeric,
        2000000000000000000000000000001::numeric, 2000000000000000000000000000003::numeric,
        2::numeric, 1::numeric, 2::numeric),
    ('post_to_pre', -15055669::numeric, -15055673::numeric, 5::numeric, 4::numeric, 1::numeric, 4::numeric, 5::numeric),
    ('far_after_2', 999999999999999999999984944329::numeric, 999999999999999999999984944332::numeric,
        2000000000000000000000000000001::numeric, 2000000000000000000000000000007::numeric,
        6::numeric, 3::numeric, 4::numeric),
    ('foundation_wide_cross', -15055675::numeric, -15055667::numeric, 8::numeric, 9::numeric, 1::numeric, 8::numeric, 9::numeric),
    ('reverse_wide_pre', -15055678::numeric, -15055674::numeric, 14::numeric, 6::numeric, 8::numeric, 4::numeric, 5::numeric)
),
verified AS (
    SELECT *,
           pastafari_sql_tamil_test.day_count(c_day) AS oracle_tag_c,
           pastafari_sql_tamil_test.day_count(t_day) AS oracle_tag_t,
           abs(pastafari_sql_tamil_test.day_count(c_day)
               - pastafari_sql_tamil_test.day_count(t_day)) AS oracle_legacy,
           abs(t_day - c_day) AS oracle_chronological,
           abs(t_day - c_day) + 1::numeric AS oracle_distance
    FROM cases
)
SELECT 1/((count(*) = 16
    AND count(DISTINCT case_id) = 16
    AND bool_and(oracle_tag_c = tag_c_expected
                 AND oracle_tag_t = tag_t_expected
                 AND oracle_legacy = legacy_expected
                 AND oracle_chronological = chronological_expected
                 AND oracle_distance = expected
                 AND expected = chronological_expected + 1::numeric))::integer)
    AS independent_patch03_oracle_16_of_16
FROM verified;

WITH invalid_inputs(c_day, t_day) AS (VALUES
    (NULL::numeric, 1::numeric),
    (1::numeric, NULL::numeric),
    (0.5::numeric, 1::numeric),
    (1::numeric, 0.5::numeric),
    ('NaN'::numeric, 1::numeric),
    ('Infinity'::numeric, 1::numeric),
    ('-Infinity'::numeric, 1::numeric)
)
SELECT 1/((count(*) = 7
    AND bool_and(
        c_day IS NULL
        OR t_day IS NULL
        OR c_day <> trunc(c_day)
        OR t_day <> trunc(t_day)
        OR c_day IN ('NaN'::numeric, 'Infinity'::numeric, '-Infinity'::numeric)
        OR t_day IN ('NaN'::numeric, 'Infinity'::numeric, '-Infinity'::numeric)
    ))::integer)
    AS independent_patch03_invalid_domain_7_of_7
FROM invalid_inputs;
