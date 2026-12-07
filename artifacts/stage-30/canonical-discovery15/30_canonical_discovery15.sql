-- Isolated historical discovery; never called by production.
CREATE FUNCTION pastafari_sql_tamil.old_gate_question_day_discovery15(magnitude numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT CASE WHEN magnitude IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric) THEN NULL
 WHEN magnitude <= 0 OR trunc(magnitude) <> magnitude THEN NULL
 ELSE -15055671::numeric + magnitude END
$$;
CREATE FUNCTION pastafari_sql_tamil.legacy_signed_gate_question_day_discovery15(signed_step numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT pastafari_sql_tamil.old_gate_question_day_discovery15(abs(signed_step))
$$;
