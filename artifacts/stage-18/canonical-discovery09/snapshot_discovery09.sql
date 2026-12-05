-- Snapshot מלא של פונקציות production לפני הוספת DISCOVERY09.
CREATE TEMP TABLE discovery09_before_functions AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
