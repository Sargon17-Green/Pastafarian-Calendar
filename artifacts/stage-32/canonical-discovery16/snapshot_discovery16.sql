\set ON_ERROR_STOP on
CREATE TEMP TABLE discovery16_prior_definitions AS
SELECT p.oid,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
