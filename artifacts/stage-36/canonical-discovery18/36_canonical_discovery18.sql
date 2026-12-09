-- பழைய 365 நாள் ஊகம்; உற்பத்தி வழி மாற்றப்படவில்லை.
CREATE FUNCTION pastafari_sql_tamil.old_jump_guess_discovery18(p_anchor pastafari_sql_tamil.year_rec,p_target numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 SELECT (p_anchor).year_number+floor((p_target-((p_anchor).open_gate_day+1))/365)
 WHERE p_target NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 AND p_target=trunc(p_target) AND (p_anchor).year_number=5000
 AND (p_anchor).open_gate_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 AND (p_anchor).close_gate_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 AND (p_anchor).open_gate_day=trunc((p_anchor).open_gate_day)
 AND (p_anchor).close_gate_day=trunc((p_anchor).close_gate_day)
 AND (p_anchor).close_gate_day-(p_anchor).open_gate_day BETWEEN 252 AND 5778
$sql$;
CREATE FUNCTION pastafari_sql_tamil.year5000_jump_discovery18(p_c numeric,p_t numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
 WITH seed AS MATERIALIZED (SELECT pastafari_sql_tamil.year5000(p_c) AS yr
 WHERE p_c NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 AND p_t NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 AND p_c=trunc(p_c) AND p_t=trunc(p_t) AND abs(p_t-p_c)<=60000)
 SELECT pastafari_sql_tamil.old_jump_guess_discovery18(yr,p_t) FROM seed
$sql$;
