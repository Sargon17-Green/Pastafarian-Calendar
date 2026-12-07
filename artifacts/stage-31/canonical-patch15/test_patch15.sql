\set ON_ERROR_STOP on
CREATE TEMP TABLE patch15_cases(signed_step numeric PRIMARY KEY,expected_day numeric NOT NULL,expected_legacy numeric NOT NULL);
INSERT INTO patch15_cases VALUES
(-1,-15055672,-15055670),
(1,-15055670,-15055670),
(-2,-15055673,-15055669),
(2,-15055669,-15055669),
(-3,-15055674,-15055668),
(3,-15055668,-15055668),
(-45,-15055716,-15055626),
(45,-15055626,-15055626),
(-922,-15056593,-15054749),
(922,-15054749,-15054749),
(-5778,-15061449,-15049893),
(5778,-15049893,-15049893),
(-15055671,-30111342,0),
(15055671,0,0),
(-15055672,-30111343,1),
(15055672,1,1),
(-170141183460469231731687303715884105727,-170141183460469231731687303715899161398,170141183460469231731687303715869050056),
(170141183460469231731687303715884105727,170141183460469231731687303715869050056,170141183460469231731687303715869050056),
(-10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000,-10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000015055671,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329),
(10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329);
CREATE TEMP TABLE patch15_actual AS
SELECT c.*,pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step) AS actual_day,
pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(signed_step) AS legacy_day,
pastafari_sql_tamil.old_gate_question_day_discovery15(abs(signed_step)) AS old_day
FROM patch15_cases c;
SELECT 1/((count(*)=20 AND count(*) FILTER (WHERE actual_day=expected_day AND legacy_day=expected_legacy AND old_day=expected_legacy)=20
AND count(*) FILTER(WHERE signed_step>0 AND actual_day=legacy_day)=10
AND count(*) FILTER(WHERE signed_step<0 AND legacy_day-actual_day=2*abs(signed_step))=10)::integer) AS patch15_coordinate_green FROM patch15_actual;
SELECT 1/((NOT EXISTS(SELECT 1 FROM patch15_actual WHERE actual_day IS DISTINCT FROM pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step)))::integer) AS patch15_repeat_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES(NULL::numeric),(0),(1.5),(-1.5),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) i(s) WHERE pastafari_sql_tamil.signed_gate_question_day_patch15(s) IS NOT NULL OR pastafari_sql_tamil.gate_gap_patch15(s) IS NOT NULL))::integer) AS patch15_invalid_inputs;
SELECT 1/((NOT EXISTS(SELECT 1 FROM patch15_prior_definitions b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS patch15_previous_definitions_unchanged;
SELECT 1/((count(*)=2 AND count(*) FILTER(WHERE p.proname='signed_gate_question_day_patch15' AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=1 AND count(*) FILTER(WHERE p.proname='gate_gap_patch15' AND p.provolatile='s' AND p.proisstrict AND l.lanname='sql')=1)::integer) AS patch15_two_functions FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM patch15_prior_definitions b WHERE b.oid=p.oid);
\copy (SELECT * FROM patch15_actual ORDER BY signed_step) TO '/evidence/patch15_actual.csv' CSV HEADER
CREATE TEMP TABLE patch15_gap_cases(signed_step numeric PRIMARY KEY,expected_gap numeric,expected_legacy_gap numeric);
INSERT INTO patch15_gap_cases VALUES (-922,125,669),(-45,827,766),(-2,441,818),(-1,503,345),(1,345,345),(2,818,818),(45,766,766),(922,669,669);
CREATE TEMP TABLE patch15_gap_actual AS
SELECT c.*,pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step) AS actual_day,
pastafari_sql_tamil.gate_gap_patch15(signed_step) AS actual_gap,
pastafari_sql_tamil.gate_gap_signed(signed_step) AS production_gap,
pastafari_sql_tamil.gate_gap_signed(abs(signed_step)) AS legacy_gap
FROM patch15_gap_cases c;
SELECT 1/((count(*)=8 AND count(*) FILTER(WHERE actual_gap=expected_gap AND production_gap=expected_gap AND legacy_gap=expected_legacy_gap AND actual_day=-15055671::numeric+signed_step)=8 AND count(*) FILTER(WHERE signed_step<0 AND actual_gap<>legacy_gap)=4 AND count(*) FILTER(WHERE signed_step>0 AND actual_gap=legacy_gap)=4)::integer) AS patch15_gap_green FROM patch15_gap_actual;
\copy (SELECT * FROM patch15_gap_actual ORDER BY signed_step) TO '/evidence/patch15_gap_actual.csv' CSV HEADER
