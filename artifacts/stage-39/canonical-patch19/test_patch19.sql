DO $patch19$
DECLARE
  function_count integer;
  definition text;
  guard_position integer;
  trunc_position integer;
BEGIN
  SELECT count(*) INTO function_count
  FROM pg_proc
  WHERE oid IN (
    'pastafari_sql_tamil.gate_index_at_or_before(numeric)'::regprocedure,
    'pastafari_sql_tamil.gate_index_at_or_after(numeric)'::regprocedure,
    'pastafari_sql_tamil.exact_gate_index(numeric)'::regprocedure
  )
    AND provolatile = 's'
    AND proisstrict;

  IF function_count <> 3 THEN
    RAISE EXCEPTION 'PATCH19-க்கு மூன்று STABLE STRICT gate-index functions துல்லியமாகத் தேவை; கிடைத்தவை %', function_count;
  END IF;

  SELECT pg_get_functiondef(
    'pastafari_sql_tamil.gate_index_at_or_before(numeric)'::regprocedure
  ) INTO definition;

  guard_position := position('p_day NOT IN' IN definition);
  trunc_position := position('p_day=trunc(p_day)' IN definition);

  IF guard_position = 0
     OR trunc_position = 0
     OR guard_position > trunc_position
     OR position('NaN' IN definition) = 0
     OR position('Infinity' IN definition) = 0
     OR position('-Infinity' IN definition) = 0 THEN
    RAISE EXCEPTION 'PATCH19-இன் NUMERIC special-value ஆரம்பத் தடுப்பு இல்லை அல்லது truncation-க்கு பின்னால் உள்ளது';
  END IF;

  IF to_regnamespace('pastafari_sql_tamil_test') IS NOT NULL THEN
    RAISE EXCEPTION 'candidate_prod தரவுத்தளத்தில் reference schema ஏற்றப்பட்டிருக்கக்கூடாது';
  END IF;
END;
$patch19$;

SELECT 'PATCH19_STATIC_GUARD=PASS' AS result;
