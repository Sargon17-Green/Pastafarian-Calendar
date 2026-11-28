-- தனித்த ஒப்புநிலை செயற்கூறு: எதிர்பார்க்கப்படும் பன்னிரண்டு மதிப்புகள்.
WITH c AS (SELECT 170141183460469231731687303715884105727::numeric AS m),
cases AS (
 SELECT v.* FROM c CROSS JOIN LATERAL (VALUES
 ('M',m,m),('2M',2*m,m),('3M',3*m,m),('M+1',m+1,1::numeric),
 ('zero',0::numeric,m),('negative_M',-m,m),('negative_2M',-2*m,m),
 ('negative_one',-1::numeric,m-1),('one',1::numeric,1::numeric),
 ('M-1',m-1,m-1),('negative_M_minus_one',-m-1,m-1),('large_multiple',m*m,m)
 ) v(case_id,x,expected)
)
SELECT 1/((count(*)=12 AND bool_and(pastafari_sql_tamil_test.save_value(x)=expected))::integer)
 AS independent_oracle_12_of_12 FROM cases;
