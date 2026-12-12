DO $guard$
DECLARE x numeric;
BEGIN
 FOREACH x IN ARRAY ARRAY['NaN','-Infinity','Infinity',0.5]::numeric[] LOOP
   BEGIN
     PERFORM stage54.calendarDateSpaghetti(x,-15055671);
     RAISE EXCEPTION 'முறையற்ற நாள் ஏற்கப்பட்டது';
   EXCEPTION WHEN invalid_parameter_value THEN NULL;
   END;
 END LOOP;
 IF stage54.calendarDateSpaghetti(NULL,1) IS NOT NULL THEN RAISE EXCEPTION 'வெற்று நாள்'; END IF;
END
$guard$;
COPY (
 WITH data AS MATERIALIZED (
 SELECT id,stage54.sauceWithScars(calculation_day,target_day) AS s,pastafari_sql_tamil.save_modulus() AS m
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    f(id text,calculation_day numeric,target_day numeric)
 )
 SELECT id AS seed,array_to_string((s).bowls,':') AS bowls,array_to_string((s).order_at_drop_46,':') AS ord,
 trim_scale(stage54.pick(s,1,1,922)) AS small,trim_scale(stage54.pick(s,4,32,m*m+1)) AS wide
 FROM data ORDER BY id
) TO STDOUT WITH (FORMAT CSV,HEADER true);
