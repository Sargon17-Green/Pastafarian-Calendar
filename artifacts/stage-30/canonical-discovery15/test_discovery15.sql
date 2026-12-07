\set ON_ERROR_STOP on
CREATE TEMP TABLE discovery15_cases(signed_step numeric PRIMARY KEY, legacy_expected numeric, normative_expected numeric);
INSERT INTO discovery15_cases VALUES
(-1,-15055670,-15055672),
(1,-15055670,-15055670),
(-2,-15055669,-15055673),
(2,-15055669,-15055669),
(-3,-15055668,-15055674),
(3,-15055668,-15055668),
(-45,-15055626,-15055716),
(45,-15055626,-15055626),
(-922,-15054749,-15056593),
(922,-15054749,-15054749),
(-5778,-15049893,-15061449),
(5778,-15049893,-15049893),
(-15055671,0,-30111342),
(15055671,0,0),
(-15055672,1,-30111343),
(15055672,1,1),
(-170141183460469231731687303715884105727,170141183460469231731687303715869050056,-170141183460469231731687303715899161398),
(170141183460469231731687303715884105727,170141183460469231731687303715869050056,170141183460469231731687303715869050056),
(-10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329,-10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000015055671),
(10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329,9999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999984944329);
CREATE TEMP TABLE discovery15_actual AS
SELECT c.*, pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(signed_step) AS legacy_actual FROM discovery15_cases c;
SELECT 1/((count(*)=20 AND count(*) FILTER(WHERE legacy_actual=legacy_expected)=20 AND count(*) FILTER(WHERE signed_step>0 AND legacy_actual=normative_expected)=10 AND count(*) FILTER(WHERE signed_step<0 AND legacy_actual-normative_expected=2*abs(signed_step))=10)::integer) AS discovery15_coordinate_red_20_of_20 FROM discovery15_actual;
SELECT 1/((NOT EXISTS (SELECT 1 FROM discovery15_actual WHERE legacy_actual IS DISTINCT FROM pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(signed_step)))::integer) AS discovery15_repeat_exact;
SELECT 1/((NOT EXISTS (SELECT 1 FROM (VALUES (NULL::numeric),(0),(1.5),(-1.5),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) i(s) WHERE pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(s) IS NOT NULL))::integer) AS discovery15_invalid_inputs;
SELECT 1/((NOT EXISTS(SELECT 1 FROM discovery15_prior_definitions b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS discovery15_previous_definitions_unchanged;
SELECT 1/((count(*)=2 AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql' AND p.proname IN ('old_gate_question_day_discovery15','legacy_signed_gate_question_day_discovery15')))::integer) AS discovery15_two_immutable_strict_functions FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM discovery15_prior_definitions b WHERE b.oid=p.oid);
\copy (SELECT * FROM discovery15_actual ORDER BY signed_step) TO '/evidence/discovery15_actual.csv' CSV HEADER

-- Probe the real production oneGateGap path. No negative-side gap divergence is assumed.
CREATE TEMP TABLE discovery15_gap_probes(signed_step numeric PRIMARY KEY);
INSERT INTO discovery15_gap_probes VALUES
(-922),(-45),(-2),(-1),(1),(2),(45),(922);
CREATE TEMP TABLE discovery15_gap_values AS
SELECT signed_step,
       pastafari_sql_tamil.gate_gap_signed(signed_step) AS canonical_gap
FROM discovery15_gap_probes;
CREATE TEMP TABLE discovery15_gap_actual AS
SELECT g.signed_step,
       pastafari_sql_tamil.foundation_day()+g.signed_step AS normative_day,
       pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(g.signed_step) AS legacy_day,
       g.canonical_gap,
       p.canonical_gap AS legacy_gap
FROM discovery15_gap_values g
JOIN discovery15_gap_values p ON p.signed_step=abs(g.signed_step);
SELECT 1/((count(*)=8
          AND bool_and(normative_day=pastafari_sql_tamil.foundation_day()+signed_step)
          AND bool_and(legacy_day=pastafari_sql_tamil.foundation_day()+abs(signed_step))
          AND bool_and(canonical_gap IS NOT NULL)
          AND bool_and(legacy_gap IS NOT NULL))::integer)
       AS discovery15_one_gate_gap_probes_8_of_8
FROM discovery15_gap_actual;
SELECT 1/((count(*) FILTER(WHERE signed_step>0 AND canonical_gap=legacy_gap)=4)::integer)
       AS discovery15_one_gate_gap_positive_controls_4_of_4
FROM discovery15_gap_actual;
\copy (SELECT * FROM discovery15_gap_actual ORDER BY signed_step) TO '/evidence/discovery15_gap_actual.csv' CSV HEADER
