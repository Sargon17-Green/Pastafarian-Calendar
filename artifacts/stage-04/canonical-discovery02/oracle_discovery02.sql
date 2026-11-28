-- தனித்த நெறிமுறை ஒப்பீடு; முழு எண் எதிர்பார்ப்புகள்.
WITH cases(case_id,day,legacy_expected,expected) AS (VALUES
 ('d1',-1000000000000000000000015055671::numeric,2000000000000000000000000000000::numeric,2000000000000000000000000000000::numeric),
 ('d2',-15055674::numeric,6::numeric,6::numeric),
 ('d3',-15055673::numeric,4::numeric,4::numeric),
 ('d4',-15055672::numeric,2::numeric,2::numeric),
 ('d5',-15055671::numeric,0::numeric,1::numeric),
 ('d6',-15055670::numeric,2::numeric,3::numeric),
 ('d7',-15055669::numeric,4::numeric,5::numeric),
 ('d8',-15055668::numeric,6::numeric,7::numeric),
 ('d9',999999999999999999999984944329::numeric,2000000000000000000000000000000::numeric,2000000000000000000000000000001::numeric)
)
SELECT 1/((count(*)=9 AND pastafari_sql_tamil_test.foundation_day()=-15055671
 AND bool_and(pastafari_sql_tamil_test.day_count(day)=expected))::integer) AS independent_day_oracle_9_of_9 FROM cases;
