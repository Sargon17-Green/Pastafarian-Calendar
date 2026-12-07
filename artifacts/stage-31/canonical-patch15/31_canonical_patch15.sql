-- Isolated canonical PATCH15; production and historical definitions remain unchanged.
CREATE FUNCTION pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 SELECT CASE
 WHEN signed_step IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric) THEN NULL
 WHEN signed_step=0 OR trunc(signed_step)<>signed_step THEN NULL
 WHEN signed_step<0 THEN -15055671::numeric-abs(signed_step)
 ELSE pastafari_sql_tamil.old_gate_question_day_discovery15(signed_step)
 END
$sql$;

CREATE FUNCTION pastafari_sql_tamil.gate_gap_patch15(signed_step numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
 SELECT 41::numeric+pastafari_sql_tamil.choose_rank(
   pastafari_sql_tamil.ask_bowl(
     pastafari_sql_tamil.sauce(pastafari_sql_tamil.foundation_day(),
       pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step)),1,1),922::numeric)
 WHERE pastafari_sql_tamil.signed_gate_question_day_patch15(signed_step) IS NOT NULL
$sql$;
