-- எதிர்பார்க்கப்படும் வேறுபாடுகளும் கட்டுப்பாடுகளும்.
BEGIN;
CREATE TEMP TABLE discovery02_results AS
WITH cases(case_id,day,legacy_expected,expected) AS (VALUES
 ('d1',-1000000000000000000000015055671::numeric,2000000000000000000000000000000::numeric,2000000000000000000000000000000::numeric),
 ('d2',-15055674::numeric,6::numeric,6::numeric),
 ('d3',-15055673::numeric,4::numeric,4::numeric),
 ('d4',-15055672::numeric,2::numeric,2::numeric),
 ('d5',-15055671::numeric,0::numeric,1::numeric),
 ('d6',-15055670::numeric,2::numeric,3::numeric),
 ('d7',-15055669::numeric,4::numeric,5::numeric),
 ('d8',-15055668::numeric,6::numeric,7::numeric),
 ('d9',999999999999999999999984944329::numeric,2000000000000000000000000000000::numeric,2000000000000000000000000000001::numeric)
)
SELECT *,pastafari_sql_tamil.old_day_tag(day) AS legacy,
 pastafari_sql_tamil.day_tag(day) AS actual FROM cases;
SELECT case_id,day,legacy,actual,expected,actual=expected AS normative_match
FROM discovery02_results ORDER BY case_id;
SELECT 1/((count(*)=9 AND count(DISTINCT case_id)=9
 AND bool_and(legacy IS NOT NULL AND actual IS NOT NULL AND legacy=legacy_expected AND actual=legacy)
 AND count(*) FILTER (WHERE actual<>expected)=5
 AND count(*) FILTER (WHERE actual=expected)=4
 AND bool_and(CASE WHEN day>=-15055671 THEN expected-actual=1 ELSE expected=actual END))::integer) AS discovery02_expected_red_5_control_4
FROM discovery02_results;
SELECT 1/((position('pastafari_sql_tamil.old_day_tag' in pg_get_functiondef('pastafari_sql_tamil.day_tag(numeric)'::regprocedure))>0
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*)=0 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ~ '(^|_)(old|legacy|patch|detour|ghost|latch)($|_)'
 AND p.proname NOT IN ('old_remainder','save_patch','old_day_tag')))::integer) AS discovery02_route_scope;
SELECT 1/((count(*)=5 AND bool_and(pastafari_sql_tamil.day_tag(x) IS NULL
 AND pastafari_sql_tamil.old_day_tag(x) IS NULL))::integer) AS invalid_5_of_5
FROM (VALUES (NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) v(x);
SELECT 1/((count(*)=9 AND bool_and(pastafari_sql_tamil.save_value(day)=1+mod(mod(day-1,170141183460469231731687303715884105727::numeric)+170141183460469231731687303715884105727::numeric,170141183460469231731687303715884105727::numeric)))::integer) AS save_after_discovery_9_of_9 FROM discovery02_results;
COMMIT;
