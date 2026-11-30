-- Reference database only. This independently models reversed legacy storage
-- from the separate normative namespace; it never calls candidate functions.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.hidden_storage_legacy05_oracle(
    p_counts pastafari_sql_tamil_test.work_counts
)
RETURNS numeric[] LANGUAGE SQL STABLE STRICT AS $$
    SELECT ARRAY[
        pastafari_sql_tamil_test.hidden_drop(7,p_counts),
        pastafari_sql_tamil_test.hidden_drop(6,p_counts),
        pastafari_sql_tamil_test.hidden_drop(5,p_counts),
        pastafari_sql_tamil_test.hidden_drop(4,p_counts),
        pastafari_sql_tamil_test.hidden_drop(3,p_counts),
        pastafari_sql_tamil_test.hidden_drop(2,p_counts),
        pastafari_sql_tamil_test.hidden_drop(1,p_counts)
    ]::numeric[]
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.hidden_storage_handler05_oracle(
    p_counts pastafari_sql_tamil_test.work_counts
)
RETURNS numeric[] LANGUAGE SQL STABLE STRICT AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil_test.hidden_storage_legacy05_oracle(p_counts) AS stored
    )
    SELECT stored FROM legacy WHERE cardinality(stored)=7
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.hidden_value_legacy05_oracle(
    p_store numeric[],p_k integer
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT p_store[p_k]
    WHERE cardinality(p_store)=7 AND p_k BETWEEN 1 AND 7
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.prior_value_legacy05_oracle(
    p_visible numeric[],p_hidden_store numeric[],p_slot integer
)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $$
    SELECT CASE
        WHEN p_slot>=1 THEN p_visible[p_slot]
        WHEN p_slot BETWEEN -6 AND 0
            THEN pastafari_sql_tamil_test.hidden_value_legacy05_oracle(
                p_hidden_store,1-p_slot
            )
        ELSE NULL::numeric
    END
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.one_visible_drop_legacy05_oracle(
    p_i integer,
    p_counts pastafari_sql_tamil_test.work_counts,
    p_prefix numeric[],
    p_hidden_store numeric[]
)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $$
    WITH RECURSIVE previous AS (
        SELECT
            pastafari_sql_tamil_test.prior_value_legacy05_oracle(
                p_prefix,p_hidden_store,p_i-1
            ) AS p1,
            pastafari_sql_tamil_test.prior_value_legacy05_oracle(
                p_prefix,p_hidden_store,p_i-3
            ) AS p3,
            pastafari_sql_tamil_test.prior_value_legacy05_oracle(
                p_prefix,p_hidden_store,p_i-7
            ) AS p7
        WHERE p_i BETWEEN 1 AND 46
          AND coalesce(array_length(p_prefix,1),0)=p_i-1
          AND cardinality(p_hidden_store)=7
    ), stone AS MATERIALIZED (
        SELECT pastafari_sql_tamil_test.stone_row(p_i) AS stone_data
        FROM previous
    ), seed AS (
        SELECT pastafari_sql_tamil_test.save_value(
            (stone_data).wheat*(p_counts).action
            + (stone_data).barley*(p_counts).target
            + (stone_data).salt*(p_counts).distance
            + (stone_data).bitter*(p_counts).connection
            + (stone_data).red*(p_counts).direction
            + p1+3*p3+5*p7+p_i
        ) AS x,p1,p3,p7,
          (stone_data).wheat AS wheat,
          (stone_data).barley AS barley,
          (stone_data).salt AS salt,
          (stone_data).bitter AS bitter,
          (stone_data).red AS red
        FROM previous CROSS JOIN stone
    ), chain(step,x,p1,p3,p7,wheat,barley,salt,bitter,red) AS (
        SELECT 0,x,p1,p3,p7,wheat,barley,salt,bitter,red FROM seed
        UNION ALL
        SELECT step+1,pastafari_sql_tamil_test.save_value(
            x*x
            + pastafari_sql_tamil_test.visible_grind_coeff(step+1,1)*x
            + pastafari_sql_tamil_test.visible_grind_coeff(step+1,2)*p1
            + pastafari_sql_tamil_test.visible_grind_coeff(step+1,3)*p3
            + pastafari_sql_tamil_test.visible_grind_coeff(step+1,4)*p7
            + CASE pastafari_sql_tamil_test.visible_grind_kind(step+1)
                WHEN 1 THEN wheat
                WHEN 2 THEN barley
                WHEN 3 THEN salt
                WHEN 4 THEN bitter
                WHEN 5 THEN red
                ELSE NULL::numeric
              END
        ),p1,p3,p7,wheat,barley,salt,bitter,red
        FROM chain WHERE step<11
    )
    SELECT x FROM chain WHERE step=11
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.visible_drops_legacy05_oracle(
    p_counts pastafari_sql_tamil_test.work_counts
)
RETURNS numeric[] LANGUAGE SQL STABLE STRICT AS $$
    WITH RECURSIVE hidden AS MATERIALIZED (
        SELECT pastafari_sql_tamil_test.hidden_storage_handler05_oracle(p_counts) AS stored
    ), drops(i,vals,stored) AS (
        SELECT 0,ARRAY[]::numeric[],stored FROM hidden
        UNION ALL
        SELECT i+1,
               array_append(vals,pastafari_sql_tamil_test.one_visible_drop_legacy05_oracle(
                   i+1,p_counts,vals,stored
               )),
               stored
        FROM drops
        WHERE i<46
    )
    SELECT vals FROM drops WHERE i=46
$$;

CREATE TEMP TABLE discovery05_case_counts AS
SELECT c.case_id,
       pastafari_sql_tamil_test.work_counts(
           pastafari_sql_tamil_test.foundation_day()+c.calc_offset,
           pastafari_sql_tamil_test.foundation_day()+c.target_offset
       ) AS counts
FROM discovery05_case_offsets c;

CREATE TEMP TABLE discovery05_expected AS
WITH outputs AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil_test.visible_drops_legacy05_oracle(counts) AS legacy,
           pastafari_sql_tamil_test.visible_drops(counts) AS normative
    FROM discovery05_case_counts
)
SELECT case_id,g.i AS drop_index,legacy[g.i] AS legacy_value,
       normative[g.i] AS normative_value
FROM outputs CROSS JOIN generate_series(1,46) AS g(i);

CREATE TEMP TABLE discovery05_hidden_expected AS
WITH stores AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil_test.hidden_storage_handler05_oracle(counts) AS stored
    FROM discovery05_case_counts
)
SELECT case_id,g.k,
       stored[g.k] AS legacy_store_value,
       pastafari_sql_tamil_test.hidden_drop(g.k,counts) AS normative_value,
       pastafari_sql_tamil_test.hidden_drop(8-g.k,counts) AS expected_reversed_value
FROM stores CROSS JOIN generate_series(1,7) AS g(k);

SELECT 1/((count(*)=184 AND count(DISTINCT case_id)=4
 AND count(DISTINCT drop_index)=46
 AND bool_and(legacy_value BETWEEN 1 AND pastafari_sql_tamil_test.m()
              AND normative_value BETWEEN 1 AND pastafari_sql_tamil_test.m()))::integer)
 AS discovery05_oracle_184_of_184
FROM discovery05_expected;

SELECT 1/((count(*)=28 AND bool_and(legacy_store_value=expected_reversed_value)
 AND bool_and(normative_value BETWEEN 1 AND pastafari_sql_tamil_test.m()))::integer)
 AS discovery05_hidden_oracle_28_of_28
FROM discovery05_hidden_expected;

SELECT 1/((count(*)=28 AND count(*) FILTER (
 WHERE legacy_store_value<>normative_value)>0)::integer)
 AS discovery05_hidden_reverse_red_observed
FROM discovery05_hidden_expected;

SELECT 1/((count(*)=184 AND count(*) FILTER (
 WHERE legacy_value<>normative_value)>0)::integer)
 AS discovery05_visible_red_observed
FROM discovery05_expected;

\copy (SELECT case_id,drop_index,legacy_value,normative_value FROM discovery05_expected ORDER BY case_id,drop_index) TO '/evidence/discovery05_expected.csv' CSV HEADER
\copy (SELECT case_id,k,legacy_store_value,normative_value,expected_reversed_value FROM discovery05_hidden_expected ORDER BY case_id,k) TO '/evidence/discovery05_hidden_expected.csv' CSV HEADER
