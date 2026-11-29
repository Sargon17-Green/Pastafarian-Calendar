-- திருத்தம் 02: ஒன்பது முந்தைய சோதனைகள்; நான்கு கூடுதல் எல்லைகள்.
BEGIN;
CREATE TEMP TABLE patch02_results AS
WITH cases(case_id,day,legacy_expected,expected) AS (
 SELECT case_id,day,legacy_expected,expected FROM discovery02_results
 UNION ALL SELECT * FROM (VALUES ('b1',-15055675::numeric,8::numeric,8::numeric),
 ('b2',-15055667::numeric,8::numeric,9::numeric),
 ('b3',-1::numeric,30111340::numeric,30111341::numeric),
 ('b4',0::numeric,30111342::numeric,30111343::numeric)) b(case_id,day,legacy_expected,expected)
)
SELECT *,pastafari_sql_tamil.old_day_tag(day) AS legacy,
 pastafari_sql_tamil.day_tag(day) AS actual FROM cases;
SELECT case_id,day,legacy,actual,expected,actual=expected AS normative_match
FROM patch02_results ORDER BY case_id;
SELECT 1/((count(*)=13 AND count(DISTINCT case_id)=13 AND count(DISTINCT day)=13
 AND bool_and(legacy IS NOT NULL AND actual IS NOT NULL AND legacy=legacy_expected AND actual=expected)
 AND count(*) FILTER (WHERE case_id LIKE 'd%')=9
 AND count(*) FILTER (WHERE case_id LIKE 'b%')=4
 AND bool_and(CASE WHEN day>=-15055671 THEN actual-legacy=1 ELSE actual=legacy END))::integer) AS patch02_green_9_plus_4
FROM patch02_results;
SELECT 1/((count(*)=5 AND bool_and(pastafari_sql_tamil.day_tag(x) IS NULL
 AND pastafari_sql_tamil.day_tag_patch(x) IS NULL AND pastafari_sql_tamil.old_day_tag(x) IS NULL))::integer) AS patch02_invalid_5_of_5
FROM (VALUES (NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) v(x);
SELECT 1/((count(*)=2 AND bool_and(pastafari_sql_tamil.day_tag(x) IS NULL))::integer) AS patch02_fraction_boundary_2_of_2
FROM (VALUES (-15055671.5::numeric),(-15055670.5::numeric)) v(x);
SELECT 1/((count(*)=12 AND bool_and(pastafari_sql_tamil.save_value(x) IS NOT NULL AND pastafari_sql_tamil.save_value(x)=expected AND pastafari_sql_tamil.old_remainder(x)=expected_legacy))::integer) AS post_patch02_save_12_of_12 FROM patch01_results;
SELECT 1/((count(*)=4 AND bool_and(def=pg_get_functiondef(name::regprocedure)))::integer) AS unchanged_legacy_and_save_4_of_4 FROM patch02_before;
SELECT 1/((position('pastafari_sql_tamil.day_tag_patch' in pg_get_functiondef('pastafari_sql_tamil.day_tag(numeric)'::regprocedure))>0
 AND position('pastafari_sql_tamil.old_day_tag' in pg_get_functiondef('pastafari_sql_tamil.day_tag_patch(numeric)'::regprocedure))>0
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*)=0 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ~ '(^|_)(old|legacy|patch|detour|ghost|latch)($|_)'
 AND p.proname NOT IN ('old_remainder','save_patch','old_day_tag','day_tag_patch')))::integer) AS patch02_route_scope;
SELECT 1/(((SELECT count(*)=0 FROM pastafari_sql_tamil.calendar_date_spaghetti(0,0))
 AND (pastafari_sql_tamil.new_monster_context(11,22)).calculation_day=11
 AND (pastafari_sql_tamil.new_monster_context(11,22)).target_day=22
 AND (pastafari_sql_tamil.base_dispatch(pastafari_sql_tamil.new_monster_context(11,22))).status='READY')::integer) AS patch02_bootstrap;
SELECT 1/((position('p_day = -15055671' in pg_get_functiondef('pastafari_sql_tamil.day_tag_patch(numeric)'::regprocedure))>0
 AND position('n <> 1' in pg_get_functiondef('pastafari_sql_tamil.day_tag_patch(numeric)'::regprocedure))>0
 AND position('MATERIALIZED' in pg_get_functiondef('pastafari_sql_tamil.day_tag_patch(numeric)'::regprocedure))>0)::integer) AS patch02_required_foundation_guard;

COMMIT;
