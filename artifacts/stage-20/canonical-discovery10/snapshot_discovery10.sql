-- Snapshot every production-schema function before adding the Stage20 discovery probe.
CREATE TEMP TABLE discovery10_before_functions AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f';
