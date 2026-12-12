-- கட்டம் 41. ஆண்டிற்கான கலவையை அதன் முதல் நாளிலிருந்து கணக்கிடுகிறோம்.
CREATE SCHEMA stage41_patch;

CREATE FUNCTION stage41_patch.structuresaucepatch(
 c numeric,t numeric,y pastafari_sql_tamil.year_rec
) RETURNS TABLE(ghost pastafari_sql_tamil.sauce_result,
                selected pastafari_sql_tamil.sauce_result,reused boolean)
LANGUAGE plpgsql STABLE STRICT AS $fn$
DECLARE
 v numeric;
 first_day numeric;
BEGIN
 FOREACH v IN ARRAY ARRAY[c,t,(y).year_number,(y).open_gate_index,
                           (y).close_gate_index,(y).open_gate_day,
                           (y).close_gate_day] LOOP
   IF v IS NULL OR v IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
      OR v<>trunc(v) THEN RETURN; END IF;
 END LOOP;
 -- தொலைவு வரம்பு கேட்ட இலக்கு நாளுக்கு உரியது. திறப்பு வாயில் நாள்
 -- முந்தைய ஆண்டைச் சேர்ந்தது. முடிவு வாயில் நாள் இந்த ஆண்டைச் சேர்ந்தது.
 IF abs(t-c)>60000 OR (y).close_gate_index-(y).open_gate_index<6
    OR (y).close_gate_day-(y).open_gate_day NOT BETWEEN 252 AND 5778
    OR t<=(y).open_gate_day OR t>(y).close_gate_day THEN RETURN; END IF;

 ghost := stage40_legacy.oldstructuresauce(c,t);
 IF ghost IS NULL THEN RETURN; END IF;
 first_day := (y).open_gate_day+1;
 reused := t=first_day;
 IF reused THEN
   selected := ghost;
 ELSE
   selected := pastafari_sql_tamil.sauce(c,first_day);
 END IF;
 IF selected IS NULL THEN RETURN; END IF;
 RETURN NEXT;
END;
$fn$;
