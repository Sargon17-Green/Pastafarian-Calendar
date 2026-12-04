-- PATCH06 snapshot: capture every pre-existing production-schema function definition.
CREATE TEMP TABLE patch06_before AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f';
