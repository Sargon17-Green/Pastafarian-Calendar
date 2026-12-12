COPY (
 SELECT seed,yr,t,pastafari_sql_tamil.choose_month_count(legacy,y) AS legacy,
 pastafari_sql_tamil.choose_month_count(correct,y) AS correct,
 pastafari_sql_tamil.choose_month_count(patched,y) AS patched,reused
 FROM stage40_legacy.observed ORDER BY seed,yr,t
) TO STDOUT WITH (FORMAT CSV,HEADER true);
