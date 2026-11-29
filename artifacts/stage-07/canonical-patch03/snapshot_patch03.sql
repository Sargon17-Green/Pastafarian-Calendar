-- Preserve all prior accepted definitions except the distance route being patched.
CREATE TEMP TABLE patch03_before AS
SELECT name, pg_get_functiondef(name::regprocedure) AS def
FROM (VALUES
    ('pastafari_sql_tamil.old_remainder(numeric)'),
    ('pastafari_sql_tamil.save_patch(numeric)'),
    ('pastafari_sql_tamil.save_value(numeric)'),
    ('pastafari_sql_tamil.old_day_tag(numeric)'),
    ('pastafari_sql_tamil.day_tag_patch(numeric)'),
    ('pastafari_sql_tamil.day_tag(numeric)'),
    ('pastafari_sql_tamil.old_distance(numeric,numeric)'),
    ('pastafari_sql_tamil.distance_legacy_handler(numeric,numeric)')
) v(name);
