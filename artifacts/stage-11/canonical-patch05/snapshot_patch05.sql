-- Snapshot the complete Stage10 production namespace before adding PATCH05.
CREATE TEMP TABLE patch05_before AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS def
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
