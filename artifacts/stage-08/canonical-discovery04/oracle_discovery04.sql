-- Reference database only: compare independently derived constants with locked normative SQL.
SELECT 1/((count(*)=230 AND bool_and(pastafari_sql_tamil_test.stone_value(i,k) IS NOT NULL AND pastafari_sql_tamil_test.stone_value(i,k)=normative[k]))::integer) AS discovery04_normative_230_of_230
FROM discovery04_expected CROSS JOIN generate_series(1,5) g(k);
