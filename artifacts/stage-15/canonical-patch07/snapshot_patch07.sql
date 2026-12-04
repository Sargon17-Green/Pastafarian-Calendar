-- PATCH07 snapshot: Stage14-க்கு முன்பே இருந்த அனைத்து functions-இன் definitions.
CREATE TEMP TABLE patch07_before AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f';
