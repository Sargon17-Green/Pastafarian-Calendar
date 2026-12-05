-- Stage18 owns the frozen inputs. Build the five-stone vector independently in baseline_ref.
CREATE TEMP TABLE discovery10_synthetic_input AS
SELECT
    e.rank1,
    e.raw_drop,
    e.stone_index,
    e.old_bowls,
    e.order_ids,
    ARRAY[
        pastafari_sql_tamil_test.stone_value(e.stone_index,1),
        pastafari_sql_tamil_test.stone_value(e.stone_index,2),
        pastafari_sql_tamil_test.stone_value(e.stone_index,3),
        pastafari_sql_tamil_test.stone_value(e.stone_index,4),
        pastafari_sql_tamil_test.stone_value(e.stone_index,5)
    ]::numeric[] AS stones,
    e.normative_pours AS pours
FROM discovery09_permutation_expected e;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(cardinality(old_bowls)=6)
    AND bool_and(cardinality(order_ids)=6)
    AND bool_and(cardinality(stones)=5)
    AND bool_and(cardinality(pours)=6)
)::integer) AS discovery10_fixture_synthetic_720_of_720
FROM discovery10_synthetic_input;

CREATE TEMP TABLE discovery10_real_input AS
SELECT
    e.case_id,
    e.drop_index,
    e.raw_drop,
    e.drop_index AS stone_index,
    e.old_bowls,
    e.order_ids,
    ARRAY[
        pastafari_sql_tamil_test.stone_value(e.drop_index,1),
        pastafari_sql_tamil_test.stone_value(e.drop_index,2),
        pastafari_sql_tamil_test.stone_value(e.drop_index,3),
        pastafari_sql_tamil_test.stone_value(e.drop_index,4),
        pastafari_sql_tamil_test.stone_value(e.drop_index,5)
    ]::numeric[] AS stones,
    e.normative_pours AS pours
FROM discovery09_real_expected e;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(cardinality(old_bowls)=6)
    AND bool_and(cardinality(order_ids)=6)
    AND bool_and(cardinality(stones)=5)
    AND bool_and(cardinality(pours)=6)
)::integer) AS discovery10_fixture_real_184_of_184
FROM discovery10_real_input;
