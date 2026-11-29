-- கூடுதல் எல்லைகளின் சுயாதீன நெறிமுறை மதிப்புகள்.
WITH cases(case_id,day,legacy_expected,expected) AS (VALUES ('b1',-15055675::numeric,8::numeric,8::numeric),
 ('b2',-15055667::numeric,8::numeric,9::numeric),
 ('b3',-1::numeric,30111340::numeric,30111341::numeric),
 ('b4',0::numeric,30111342::numeric,30111343::numeric))
SELECT 1/((count(*)=4 AND pastafari_sql_tamil_test.foundation_day()=-15055671
 AND bool_and(pastafari_sql_tamil_test.day_count(day)=expected))::integer) AS independent_patch02_boundary_4_of_4 FROM cases;
