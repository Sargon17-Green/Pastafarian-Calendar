-- முந்தைய நான்கு உள்ளீடுகளும் எல்லை மதிப்புகளும்; பழைய வழி இன்னும் மாறவில்லை.
BEGIN;
CREATE TEMP TABLE patch01_results (
 case_id text PRIMARY KEY, x numeric NOT NULL, legacy numeric NOT NULL,
 actual numeric NOT NULL, expected_legacy numeric NOT NULL, expected numeric NOT NULL
);
WITH c AS (SELECT 170141183460469231731687303715884105727::numeric AS m),
cases AS (
 SELECT v.* FROM c CROSS JOIN LATERAL (VALUES
 ('M',m,0::numeric,m),('2M',2*m,0::numeric,m),('3M',3*m,0::numeric,m),
 ('M+1',m+1,1::numeric,1::numeric),('zero',0::numeric,0::numeric,m),
 ('negative_M',-m,0::numeric,m),('negative_2M',-2*m,0::numeric,m),
 ('negative_one',-1::numeric,m-1,m-1),('one',1::numeric,1::numeric,1::numeric),
 ('M-1',m-1,m-1,m-1),('negative_M_minus_one',-m-1,m-1,m-1),
 ('large_multiple',m*m,0::numeric,m)
 ) v(case_id,x,expected_legacy,expected)
)
INSERT INTO patch01_results
SELECT case_id,x,pastafari_sql_tamil.old_remainder(x),
 pastafari_sql_tamil.save_value(x),expected_legacy,expected FROM cases;
SELECT case_id,x,legacy,actual,expected,actual=expected AS normative_match
FROM patch01_results ORDER BY case_id;
SELECT 1/((count(*)=12 AND bool_and(legacy=expected_legacy AND actual=expected))::integer) AS patch01_green_12_of_12 FROM patch01_results;
SELECT 1/((count(*)=4 AND count(*) FILTER (WHERE legacy<>expected)=3
 AND bool_and(actual=expected))::integer) AS discovery01_green_4_of_4
FROM patch01_results WHERE case_id IN ('M','2M','3M','M+1');
SELECT 1/((to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND position('pastafari_sql_tamil.save_patch' in pg_get_functiondef('pastafari_sql_tamil.save_value(numeric)'::regprocedure))>0
 AND position('pastafari_sql_tamil.old_remainder' in pg_get_functiondef('pastafari_sql_tamil.save_patch(numeric)'::regprocedure))>0
 AND (SELECT count(*)=0 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ~ '(^|_)(old|legacy|patch|detour|ghost|latch)($|_)'
 AND p.proname NOT IN ('old_remainder','save_patch')))::integer) AS patch_route_and_scope;
SELECT 1/((count(*)=5 AND bool_and(pastafari_sql_tamil.save_value(x) IS NULL
 AND pastafari_sql_tamil.old_remainder(x) IS NULL))::integer) AS invalid_5_of_5
FROM (VALUES (NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) v(x);
SELECT 1/(((SELECT count(*)=0 FROM pastafari_sql_tamil.calendar_date_spaghetti(0,0))
 AND (pastafari_sql_tamil.new_monster_context(11,22)).calculation_day=11
 AND (pastafari_sql_tamil.new_monster_context(11,22)).target_day=22
 AND (pastafari_sql_tamil.base_dispatch(pastafari_sql_tamil.new_monster_context(11,22))).status='READY')::integer) AS bootstrap_compatibility;
COMMIT;
