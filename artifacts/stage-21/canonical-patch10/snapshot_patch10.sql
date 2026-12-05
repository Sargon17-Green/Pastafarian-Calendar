-- Snapshot all existing production-schema functions, including the accepted Stage20 legacy probe.
CREATE TEMP TABLE patch10_before_functions AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f';
