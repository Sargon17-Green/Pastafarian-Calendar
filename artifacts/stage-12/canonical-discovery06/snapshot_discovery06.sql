-- Snapshot every existing production-namespace function before DISCOVERY06.
-- The acceptance test requires exact definition preservation.
CREATE TEMP TABLE discovery06_before AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS def
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
