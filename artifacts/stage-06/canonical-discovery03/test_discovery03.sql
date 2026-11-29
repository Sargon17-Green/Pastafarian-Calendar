-- Stage06: הוכחת ה-RED הצפוי של מרחק בין tags; שלבים קודמים נשארים GREEN.
BEGIN;

CREATE TEMP TABLE discovery03_results AS
WITH cases(case_id,c_day,t_day,tag_c_expected,tag_t_expected,legacy_expected,chronological_expected) AS (VALUES
    ('pre_same_3_1',-15055674::numeric,-15055672::numeric,6::numeric,2::numeric,4::numeric,2::numeric),
    ('post_same_1_3',-15055670::numeric,-15055668::numeric,3::numeric,7::numeric,4::numeric,2::numeric),
    ('cross_near',-15055672::numeric,-15055670::numeric,2::numeric,3::numeric,1::numeric,2::numeric),
    ('from_foundation',-15055671::numeric,-15055670::numeric,1::numeric,3::numeric,2::numeric,1::numeric),
    ('to_foundation',-15055672::numeric,-15055671::numeric,2::numeric,1::numeric,1::numeric,1::numeric),
    ('cross_equal_3',-15055672::numeric,-15055669::numeric,2::numeric,5::numeric,3::numeric,3::numeric),
    ('same_day',-15055671::numeric,-15055671::numeric,1::numeric,1::numeric,0::numeric,0::numeric),
    ('post_2_5',-15055669::numeric,-15055666::numeric,5::numeric,11::numeric,6::numeric,3::numeric),
    ('pre_5_2',-15055676::numeric,-15055673::numeric,10::numeric,4::numeric,6::numeric,3::numeric),
    ('reverse_cross',-15055670::numeric,-15055672::numeric,3::numeric,2::numeric,1::numeric,2::numeric),
    ('far_cross',-1000000000000000000000015055671::numeric,999999999999999999999984944329::numeric,
        2000000000000000000000000000000::numeric,2000000000000000000000000000001::numeric,
        1::numeric,2000000000000000000000000000000::numeric),
    ('far_after',999999999999999999999984944329::numeric,999999999999999999999984944330::numeric,
        2000000000000000000000000000001::numeric,2000000000000000000000000000003::numeric,
        2::numeric,1::numeric)
)
SELECT *,
       pastafari_sql_tamil.day_tag(c_day) AS tag_c,
       pastafari_sql_tamil.day_tag(t_day) AS tag_t,
       pastafari_sql_tamil.old_distance(c_day,t_day) AS legacy,
       pastafari_sql_tamil.distance(c_day,t_day) AS actual
FROM cases;

SELECT case_id,c_day,t_day,tag_c,tag_t,legacy,actual,chronological_expected,
       actual=chronological_expected AS normative_match
FROM discovery03_results
ORDER BY case_id;

SELECT 1/((count(*)=12
 AND count(DISTINCT case_id)=12
 AND bool_and(tag_c IS NOT NULL AND tag_t IS NOT NULL
              AND legacy IS NOT NULL AND actual IS NOT NULL
              AND tag_c=tag_c_expected AND tag_t=tag_t_expected
              AND legacy=legacy_expected
              AND legacy=abs(tag_c-tag_t)
              AND actual=legacy)
 AND count(*) FILTER (WHERE actual<>chronological_expected)=9
 AND count(*) FILTER (WHERE actual=chronological_expected)=3)::integer)
 AS discovery03_expected_red_9_of_12_control_3
FROM discovery03_results;

SELECT 1/((count(*)=7
 AND bool_and(pastafari_sql_tamil.old_distance(c_day,t_day) IS NULL
              AND pastafari_sql_tamil.distance(c_day,t_day) IS NULL))::integer)
 AS discovery03_invalid_7_of_7
FROM (VALUES
    (NULL::numeric,1::numeric),
    (1::numeric,NULL::numeric),
    (0.5::numeric,1::numeric),
    (1::numeric,0.5::numeric),
    ('NaN'::numeric,1::numeric),
    ('Infinity'::numeric,1::numeric),
    ('-Infinity'::numeric,1::numeric)
) v(c_day,t_day);

SELECT 1/((count(*)=6
 AND bool_and(def=pg_get_functiondef(name::regprocedure)))::integer)
 AS unchanged_prior_functions_6_of_6
FROM discovery03_before;

SELECT 1/((position('pastafari_sql_tamil.distance_legacy_handler'
                    in pg_get_functiondef('pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure))>0
 AND position('pastafari_sql_tamil.old_distance'
              in pg_get_functiondef('pastafari_sql_tamil.distance_legacy_handler(numeric,numeric)'::regprocedure))>0
 AND position('pastafari_sql_tamil.day_tag'
              in pg_get_functiondef('pastafari_sql_tamil.old_distance(numeric,numeric)'::regprocedure))>0
 AND position('abs'
              in pg_get_functiondef('pastafari_sql_tamil.old_distance(numeric,numeric)'::regprocedure))>0
 AND position('MATERIALIZED'
              in upper(pg_get_functiondef('pastafari_sql_tamil.distance_legacy_handler(numeric,numeric)'::regprocedure)))>0
 AND position('chronological'
              in lower(pg_get_functiondef('pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure)))=0
 AND position('pastafari_sql_tamil_test'
              in pg_get_functiondef('pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure))=0
 AND (SELECT count(*)=3 AND bool_and(l.lanname='sql')
      FROM pg_proc p JOIN pg_language l ON l.oid=p.prolang
      WHERE p.oid IN (
        'pastafari_sql_tamil.old_distance(numeric,numeric)'::regprocedure,
        'pastafari_sql_tamil.distance_legacy_handler(numeric,numeric)'::regprocedure,
        'pastafari_sql_tamil.distance(numeric,numeric)'::regprocedure))
 AND to_regprocedure('pastafari_sql_tamil.distance_patch(numeric,numeric)') IS NULL
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*)=0
      FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil'
        AND p.proname ~ '(^|_)(old|legacy|patch|detour|ghost|latch)($|_)'
        AND p.proname NOT IN ('old_remainder','save_patch','old_day_tag','day_tag_patch',
                              'old_distance','distance_legacy_handler')))::integer)
 AS discovery03_route_scope;

COMMIT;
