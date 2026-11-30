BEGIN;
CREATE TEMP TABLE discovery04_results AS
SELECT e.i,e.legacy,e.normative,t.stone_values AS actual
FROM discovery04_expected e FULL JOIN pastafari_sql_tamil.stone_table_through_legacy_builder() t ON t.stone_index=e.i;
SELECT i,actual,legacy,normative,actual=normative AS normative_match FROM discovery04_results ORDER BY i;
SELECT 1/((count(*)=46 AND count(DISTINCT i)=46 AND bool_and(actual IS NOT NULL AND legacy IS NOT NULL AND normative IS NOT NULL AND actual=legacy AND cardinality(actual)=5)
 AND count(*) FILTER (WHERE actual<>normative)=45
 AND count(*) FILTER (WHERE actual=normative)=1)::integer) AS discovery04_expected_red_rows_45_of_46 FROM discovery04_results;
SELECT 1/((count(*)=230 AND count(*) FILTER(WHERE actual[k]<>normative[k])=224
 AND count(*) FILTER(WHERE actual[k]=normative[k])=6
 AND bool_and(actual[k] IS NOT NULL AND actual[k]=trunc(actual[k]) AND actual[k] BETWEEN 1 AND 170141183460469231731687303715884105727::numeric))::integer)
 AS discovery04_expected_red_fields_224_of_230 FROM discovery04_results CROSS JOIN generate_series(1,5) g(k);
SELECT 1/((count(*)=1 AND bool_and(actual=ARRAY[17,29,43,71,101]::numeric[]))::integer) AS seed_control FROM discovery04_results WHERE i=1;
SELECT 1/((count(*)=1 AND bool_and(actual[1]=normative[1] AND actual[2:5]<>normative[2:5]))::integer) AS first_transition_control FROM discovery04_results WHERE i=2;
SELECT 1/((count(*)>0 AND bool_and(def=pg_get_functiondef(oid)))::integer) AS all_previous_definitions_unchanged FROM discovery04_before;
SELECT 1/((position('stone_legacy_handler' IN pg_get_functiondef('pastafari_sql_tamil.stone_table_through_legacy_builder()'::regprocedure))>0
 AND position('mutate_stones_wrong' IN pg_get_functiondef('pastafari_sql_tamil.stone_legacy_handler(integer,numeric[])'::regprocedure))>0
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f')=(SELECT count(*)+3 FROM discovery04_before)
 AND NOT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='pastafari_sql_tamil' AND p.proname LIKE 'stone_patch%'))::integer) AS discovery04_route_scope;
SELECT 1/((NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.stone_table_through_legacy_builder() a FULL JOIN discovery04_results b ON a.stone_index=b.i WHERE a.stone_values IS DISTINCT FROM b.actual OR a.stone_index IS NULL OR b.i IS NULL
))::integer) AS repeated_invocation_exact;
COMMIT;
