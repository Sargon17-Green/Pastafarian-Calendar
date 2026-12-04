-- புதிய legacy function-களைச் சேர்ப்பதற்கு முன் முந்தைய வரையறைகளைப் பதிவு செய்.
CREATE TEMP TABLE discovery08_before AS
SELECT p.oid,p.proname,pg_get_functiondef(p.oid) AS definition
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f';
