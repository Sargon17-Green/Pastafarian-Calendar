-- Stage07 PATCH03: 16 exact integer cases; the historical legacy route remains inspectable.
BEGIN;

CREATE TEMP TABLE patch03_results AS
WITH cases(case_id, c_day, t_day, legacy_expected, chronological_expected, expected) AS (VALUES
    ('pre_same_3_1', -15055674::numeric, -15055672::numeric, 4::numeric, 2::numeric, 3::numeric),
    ('post_same_1_3', -15055670::numeric, -15055668::numeric, 4::numeric, 2::numeric, 3::numeric),
    ('cross_near', -15055672::numeric, -15055670::numeric, 1::numeric, 2::numeric, 3::numeric),
    ('from_foundation', -15055671::numeric, -15055670::numeric, 2::numeric, 1::numeric, 2::numeric),
    ('to_foundation', -15055672::numeric, -15055671::numeric, 1::numeric, 1::numeric, 2::numeric),
    ('cross_equal_3', -15055672::numeric, -15055669::numeric, 3::numeric, 3::numeric, 4::numeric),
    ('same_day', -15055671::numeric, -15055671::numeric, 0::numeric, 0::numeric, 1::numeric),
    ('post_2_5', -15055669::numeric, -15055666::numeric, 6::numeric, 3::numeric, 4::numeric),
    ('pre_5_2', -15055676::numeric, -15055673::numeric, 6::numeric, 3::numeric, 4::numeric),
    ('reverse_cross', -15055670::numeric, -15055672::numeric, 1::numeric, 2::numeric, 3::numeric),
    ('far_cross', -1000000000000000000000015055671::numeric, 999999999999999999999984944329::numeric,
        1::numeric, 2000000000000000000000000000000::numeric, 2000000000000000000000000000001::numeric),
    ('far_after', 999999999999999999999984944329::numeric, 999999999999999999999984944330::numeric,
        2::numeric, 1::numeric, 2::numeric),
    ('post_to_pre', -15055669::numeric, -15055673::numeric, 1::numeric, 4::numeric, 5::numeric),
    ('far_after_2', 999999999999999999999984944329::numeric, 999999999999999999999984944332::numeric,
        6::numeric, 3::numeric, 4::numeric),
    ('foundation_wide_cross', -15055675::numeric, -15055667::numeric, 1::numeric, 8::numeric, 9::numeric),
    ('reverse_wide_pre', -15055678::numeric, -15055674::numeric, 8::numeric, 4::numeric, 5::numeric)
)
SELECT *,
       pastafari_sql_tamil.old_distance(c_day, t_day) AS legacy,
       pastafari_sql_tamil.distance_legacy_handler(c_day, t_day) AS legacy_handler,
       pastafari_sql_tamil.distance_patch(c_day, t_day) AS patch_actual,
       pastafari_sql_tamil.distance(c_day, t_day) AS actual,
       pastafari_sql_tamil.distance(t_day, c_day) AS reverse_actual
FROM cases;

SELECT case_id, c_day, t_day, legacy, legacy_handler, chronological_expected,
       patch_actual, actual, expected, reverse_actual,
       actual = expected AS normative_match
FROM patch03_results
ORDER BY case_id;

SELECT 1/((count(*) = 16
    AND count(DISTINCT case_id) = 16
    AND bool_and(legacy IS NOT NULL
                 AND legacy = legacy_expected
                 AND legacy_handler = legacy_expected
                 AND patch_actual = expected
                 AND actual = expected
                 AND reverse_actual = expected
                 AND expected = chronological_expected + 1::numeric
                 AND actual = trunc(actual)))::integer)
    AS patch03_green_16_of_16
FROM patch03_results;

-- The Stage06 RED evidence was captured before this patch and must remain auditable.
SELECT 1/((count(*) = 12
    AND count(DISTINCT case_id) = 12
    AND count(*) FILTER (WHERE actual <> chronological_expected) = 9
    AND count(*) FILTER (WHERE actual = chronological_expected) = 3
    AND bool_and(actual = legacy))::integer)
    AS stage06_red_evidence_preserved_9_of_12
FROM discovery03_results;

SELECT 1/((count(*) = 7
    AND bool_and(
        pastafari_sql_tamil.old_distance(c_day, t_day) IS NULL
        AND pastafari_sql_tamil.distance_legacy_handler(c_day, t_day) IS NULL
        AND pastafari_sql_tamil.distance_patch(c_day, t_day) IS NULL
        AND pastafari_sql_tamil.distance(c_day, t_day) IS NULL
    ))::integer)
    AS patch03_invalid_7_of_7
FROM (VALUES
    (NULL::numeric, 1::numeric),
    (1::numeric, NULL::numeric),
    (0.5::numeric, 1::numeric),
    (1::numeric, 0.5::numeric),
    ('NaN'::numeric, 1::numeric),
    ('Infinity'::numeric, 1::numeric),
    ('-Infinity'::numeric, 1::numeric)
) v(c_day, t_day);

SELECT 1/((count(*) = 8
    AND bool_and(def = pg_get_functiondef(name::regprocedure)))::integer)
    AS unchanged_previous_functions_8_of_8
FROM patch03_before;

SELECT 1/((position('pastafari_sql_tamil.distance_patch'
                    IN pg_get_functiondef('pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure)) > 0
    AND position('pastafari_sql_tamil.old_distance'
                 IN pg_get_functiondef('pastafari_sql_tamil.distance_patch(numeric,numeric)'::regprocedure)) > 0
    AND position('MATERIALIZED'
                 IN upper(pg_get_functiondef('pastafari_sql_tamil.distance_patch(numeric,numeric)'::regprocedure))) > 0
    AND position('abs'
                 IN lower(pg_get_functiondef('pastafari_sql_tamil.distance_patch(numeric,numeric)'::regprocedure))) > 0
    AND position('distance_legacy_handler'
                 IN pg_get_functiondef('pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure)) = 0
    AND position('pastafari_sql_tamil_test'
                 IN pg_get_functiondef('pastafari_sql_tamil.distance_patch(numeric,numeric)'::regprocedure)) = 0
    AND to_regprocedure('pastafari_sql_tamil.distance_patch(numeric,numeric)') IS NOT NULL
    AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
    AND (SELECT count(*) = 2
                AND bool_and(l.lanname = 'sql' AND p.provolatile = 'i' AND p.proisstrict)
         FROM pg_proc p
         JOIN pg_namespace n ON n.oid = p.pronamespace
         JOIN pg_language l ON l.oid = p.prolang
         WHERE n.nspname = 'pastafari_sql_tamil'
           AND p.proname IN ('distance_patch', 'distance'))
    AND (SELECT count(*) = 0
         FROM pg_proc p
         JOIN pg_namespace n ON n.oid = p.pronamespace
         WHERE n.nspname = 'pastafari_sql_tamil'
           AND p.proname ~ '(^|_)(old|legacy|patch|detour|ghost|latch)($|_)'
           AND p.proname NOT IN ('old_remainder', 'save_patch', 'old_day_tag',
                                 'day_tag_patch', 'old_distance',
                                 'distance_legacy_handler', 'distance_patch')))::integer)
    AS patch03_route_scope;

SELECT 1/(((SELECT count(*) = 0 FROM pastafari_sql_tamil.calendar_date_spaghetti(0, 0))
    AND (pastafari_sql_tamil.new_monster_context(11, 22)).calculation_day = 11
    AND (pastafari_sql_tamil.new_monster_context(11, 22)).target_day = 22
    AND (pastafari_sql_tamil.base_dispatch(
            pastafari_sql_tamil.new_monster_context(11, 22))).status = 'READY')::integer)
    AS patch03_bootstrap_compatibility;

COMMIT;
