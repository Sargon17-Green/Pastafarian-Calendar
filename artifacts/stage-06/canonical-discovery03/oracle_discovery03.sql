-- Oracle עצמאי ונפרד: day_count נבנה מתוך הנוסח הנורמטיבי, ללא קריאה למועמד.
WITH cases(case_id,c_day,t_day,tag_c_expected,tag_t_expected,legacy_expected,chronological_expected) AS (VALUES
    ('pre_same_3_1',-15055674::numeric,-15055672::numeric,6::numeric,2::numeric,4::numeric,2::numeric),
    ('post_same_1_3',-15055670::numeric,-15055668::numeric,3::numeric,7::numeric,4::numeric,2::numeric),
    ('cross_near',-15055672::numeric,-15055670::numeric,2::numeric,3::numeric,1::numeric,2::numeric),
    ('from_foundation',-15055671::numeric,-15055670::numeric,1::numeric,3::numeric,2::numeric,1::numeric),
    ('to_foundation',-15055672::numeric,-15055671::numeric,2::numeric,1::numeric,1::numeric,1::numeric),
    ('cross_equal_3',-15055672::numeric,-15055669::numeric,2::numeric,5::numeric,3::numeric,3::numeric),
    ('same_day',-15055671::numeric,-15055671::numeric,1::numeric,1::numeric,0::numeric,0::numeric),
    ('post_2_5',-15055669::numeric,-15055666::numeric,5::numeric,11::numeric,6::numeric,3::numeric),
    ('pre_5_2',-15055676::numeric,-15055673::numeric,10::numeric,4::numeric,6::numeric,3::numeric),
    ('reverse_cross',-15055670::numeric,-15055672::numeric,3::numeric,2::numeric,1::numeric,2::numeric),
    ('far_cross',-1000000000000000000000015055671::numeric,999999999999999999999984944329::numeric,
        2000000000000000000000000000000::numeric,2000000000000000000000000000001::numeric,
        1::numeric,2000000000000000000000000000000::numeric),
    ('far_after',999999999999999999999984944329::numeric,999999999999999999999984944330::numeric,
        2000000000000000000000000000001::numeric,2000000000000000000000000000003::numeric,
        2::numeric,1::numeric)
)
SELECT 1/((count(*)=12
 AND count(DISTINCT case_id)=12
 AND pastafari_sql_tamil_test.foundation_day()=-15055671::numeric
 AND bool_and(pastafari_sql_tamil_test.day_count(c_day)=tag_c_expected
              AND pastafari_sql_tamil_test.day_count(t_day)=tag_t_expected
              AND abs(pastafari_sql_tamil_test.day_count(c_day)
                      -pastafari_sql_tamil_test.day_count(t_day))=legacy_expected
              AND abs(t_day-c_day)=chronological_expected)
 AND count(*) FILTER (WHERE legacy_expected<>chronological_expected)=9
 AND count(*) FILTER (WHERE legacy_expected=chronological_expected)=3)::integer)
 AS independent_distance_oracle_12_of_12
FROM cases;
