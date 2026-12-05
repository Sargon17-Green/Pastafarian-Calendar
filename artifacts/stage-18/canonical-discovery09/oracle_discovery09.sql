-- Oracle נפרד: משתמש רק ב־pastafari_sql_tamil_test ובנתוני Stage10 של אותו ענף.
-- אין קריאה לפונקציית Stage18 המועמדת או ל־namespace של production.

CREATE TEMP TABLE discovery09_synthetic_expected AS
WITH initial AS MATERIALIZED (
    SELECT pastafari_sql_tamil_test.initial_bowls(counts) AS old_bowls
    FROM discovery05_case_counts
    WHERE case_id='foundation_equal'
), ordered AS MATERIALIZED (
    SELECT
        r.rank1,
        r.raw_drop,
        1::integer AS stone_index,
        initial.old_bowls,
        pastafari_sql_tamil_test.bowl_order_from_drop(r.raw_drop) AS order_ids
    FROM discovery09_permutation_input r
    CROSS JOIN initial
), stones AS MATERIALIZED (
    SELECT
        o.*,
        pastafari_sql_tamil_test.stone_value(stone_index,1) AS stone_wheat,
        pastafari_sql_tamil_test.stone_value(stone_index,2) AS stone_barley,
        pastafari_sql_tamil_test.stone_value(stone_index,3) AS stone_salt
    FROM ordered o
)
SELECT
    rank1,
    raw_drop,
    stone_index,
    ARRAY[order_ids[1],order_ids[2],order_ids[3]]::integer[] AS position_ids,
    order_ids,
    old_bowls,
    stone_wheat,
    stone_barley,
    stone_salt,
    ARRAY[
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_wheat*old_bowls[order_ids[1]] + 3*stone_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_barley*old_bowls[order_ids[2]] + 5*stone_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_salt*old_bowls[order_ids[3]] + 7*stone_index
        ),
        0::numeric,0::numeric,0::numeric
    ]::numeric[] AS normative_pours,
    ARRAY[
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_wheat*old_bowls[1] + 3*stone_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_barley*old_bowls[2] + 5*stone_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_salt*old_bowls[3] + 7*stone_index
        ),
        0::numeric,0::numeric,0::numeric
    ]::numeric[] AS fixed_pours
FROM stones;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND count(DISTINCT order_ids)=720
    AND count(*) FILTER (WHERE position_ids=ARRAY[1,2,3]::integer[])=6
    AND min(rank1) FILTER (
        WHERE position_ids IS DISTINCT FROM ARRAY[1,2,3]::integer[]
    )=7
    AND bool_and(cardinality(old_bowls)=6))::integer)
    AS discovery09_oracle_permutations_720_of_720
FROM discovery09_synthetic_expected;

SELECT count(*) FILTER (
    WHERE fixed_pours IS DISTINCT FROM normative_pours
) AS discovery09_oracle_synthetic_numeric_red_rows
FROM discovery09_synthetic_expected;

SELECT 1/((count(*) FILTER (
    WHERE fixed_pours IS DISTINCT FROM normative_pours
)>0)::integer) AS discovery09_oracle_synthetic_red_observed
FROM discovery09_synthetic_expected;

-- שומרים את מצב הקערות הנורמטיבי לפני כל טיפה; אין cascade של באג המזיגה.
CREATE TEMP TABLE discovery09_real_expected AS
WITH RECURSIVE rounds(case_id,completed,bowls,counts,drops) AS (
    SELECT
        c.case_id,
        0::integer,
        pastafari_sql_tamil_test.initial_bowls(c.counts),
        c.counts,
        pastafari_sql_tamil_test.visible_drops(c.counts)
    FROM discovery05_case_counts c
    UNION ALL
    SELECT
        r.case_id,
        r.completed+1,
        pastafari_sql_tamil_test.bowl_round(
            r.bowls,r.drops[r.completed+1],r.completed+1
        ),
        r.counts,
        r.drops
    FROM rounds r
    WHERE r.completed<46
), context AS (
    SELECT
        r.case_id,
        r.completed+1 AS drop_index,
        e.normative_value AS raw_drop,
        r.drops[r.completed+1] AS generated_drop,
        r.bowls AS old_bowls
    FROM rounds r
    JOIN discovery05_expected e
      ON e.case_id=r.case_id AND e.drop_index=r.completed+1
    WHERE r.completed<46
), ordered AS MATERIALIZED (
    SELECT
        c.*,
        pastafari_sql_tamil_test.bowl_order_from_drop(c.raw_drop) AS order_ids
    FROM context c
), stones AS MATERIALIZED (
    SELECT
        o.*,
        pastafari_sql_tamil_test.stone_value(drop_index,1) AS stone_wheat,
        pastafari_sql_tamil_test.stone_value(drop_index,2) AS stone_barley,
        pastafari_sql_tamil_test.stone_value(drop_index,3) AS stone_salt
    FROM ordered o
)
SELECT
    case_id,
    drop_index,
    raw_drop,
    generated_drop,
    ARRAY[order_ids[1],order_ids[2],order_ids[3]]::integer[] AS position_ids,
    order_ids,
    old_bowls,
    stone_wheat,
    stone_barley,
    stone_salt,
    ARRAY[
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_wheat*old_bowls[order_ids[1]] + 3*drop_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_barley*old_bowls[order_ids[2]] + 5*drop_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_salt*old_bowls[order_ids[3]] + 7*drop_index
        ),
        0::numeric,0::numeric,0::numeric
    ]::numeric[] AS normative_pours,
    ARRAY[
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_wheat*old_bowls[1] + 3*drop_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_barley*old_bowls[2] + 5*drop_index
        ),
        pastafari_sql_tamil_test.save_value(
            raw_drop*raw_drop + stone_salt*old_bowls[3] + 7*drop_index
        ),
        0::numeric,0::numeric,0::numeric
    ]::numeric[] AS fixed_pours
FROM stones;

ALTER TABLE discovery09_real_expected
    ADD PRIMARY KEY(case_id,drop_index);

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(generated_drop IS NOT DISTINCT FROM raw_drop)
    AND bool_and(cardinality(order_ids)=6 AND cardinality(old_bowls)=6)
    AND count(*) FILTER (
        WHERE position_ids IS DISTINCT FROM ARRAY[1,2,3]::integer[]
    )=184)::integer)
    AS discovery09_oracle_real_184_of_184
FROM discovery09_real_expected;

SELECT count(*) FILTER (
    WHERE fixed_pours IS DISTINCT FROM normative_pours
) AS discovery09_oracle_real_numeric_red_rows
FROM discovery09_real_expected;

SELECT 1/((count(*) FILTER (
    WHERE fixed_pours IS DISTINCT FROM normative_pours
)>0)::integer) AS discovery09_oracle_real_red_observed
FROM discovery09_real_expected;

\copy (SELECT rank1,raw_drop,stone_index,position_ids,order_ids,old_bowls,stone_wheat,stone_barley,stone_salt,normative_pours,fixed_pours FROM discovery09_synthetic_expected ORDER BY rank1) TO '/evidence/discovery09_permutation_expected.csv' CSV HEADER
\copy (SELECT case_id,drop_index,raw_drop,generated_drop,position_ids,order_ids,old_bowls,stone_wheat,stone_barley,stone_salt,normative_pours,fixed_pours FROM discovery09_real_expected ORDER BY case_id,drop_index) TO '/evidence/discovery09_real_expected.csv' CSV HEADER
