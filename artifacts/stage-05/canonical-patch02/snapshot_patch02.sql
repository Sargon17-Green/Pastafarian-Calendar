CREATE TEMP TABLE patch02_before AS
SELECT name,pg_get_functiondef(name::regprocedure) AS def FROM (VALUES
 ('pastafari_sql_tamil.old_day_tag(numeric)'),('pastafari_sql_tamil.old_remainder(numeric)'),
 ('pastafari_sql_tamil.save_patch(numeric)'),('pastafari_sql_tamil.save_value(numeric)')) v(name);
