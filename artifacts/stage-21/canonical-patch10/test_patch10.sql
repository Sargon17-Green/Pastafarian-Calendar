\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE patch10_synthetic_expected(
    rank1 integer PRIMARY KEY,
    raw_drop numeric NOT NULL,
    stone_index integer NOT NULL,
    old_bowls numeric[] NOT NULL,
    order_ids integer[] NOT NULL,
    stones numeric[] NOT NULL,
    pours numeric[] NOT NULL,
    expected_trace jsonb NOT NULL,
    expected_writes numeric[] NOT NULL,
    expected_final_bowls numeric[] NOT NULL,
    legacy_trace jsonb NOT NULL,
    legacy_writes numeric[] NOT NULL,
    legacy_final_bowls numeric[] NOT NULL
);
\copy patch10_synthetic_expected FROM '/evidence/patch10_synthetic_expected.csv' CSV HEADER

CREATE TEMP TABLE patch10_real_expected(
    case_id text NOT NULL,
    drop_index integer NOT NULL,
    raw_drop numeric NOT NULL,
    stone_index integer NOT NULL,
    old_bowls numeric[] NOT NULL,
    order_ids integer[] NOT NULL,
    stones numeric[] NOT NULL,
    pours numeric[] NOT NULL,
    expected_trace jsonb NOT NULL,
    expected_writes numeric[] NOT NULL,
    expected_final_bowls numeric[] NOT NULL,
    legacy_trace jsonb NOT NULL,
    legacy_writes numeric[] NOT NULL,
    legacy_final_bowls numeric[] NOT NULL,
    PRIMARY KEY(case_id,drop_index)
);
\copy patch10_real_expected FROM '/evidence/patch10_real_expected.csv' CSV HEADER

CREATE TEMP TABLE patch10_synthetic_actual AS
SELECT
    e.*,
    p9.order_ids AS actual_order_ids,
    p9.pours AS actual_pours,
    p10.read_ids AS actual_read_ids,
    p10.trace AS actual_trace,
    p10.write_values AS actual_writes,
    p10.final_bowls AS actual_final_bowls,
    p20.trace AS legacy_actual_trace,
    p20.write_values AS legacy_actual_writes,
    p20.final_bowls AS legacy_actual_final_bowls
FROM patch10_synthetic_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
    e.old_bowls,e.raw_drop,e.stone_index
) AS p9
CROSS JOIN LATERAL pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
    e.old_bowls,e.raw_drop,e.stone_index,e.stones,p9.order_ids,p9.pours
) AS p10
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_in_place_bowl_stir_probe_discovery10(
    e.old_bowls,e.raw_drop,e.stone_index,e.stones,p9.order_ids,p9.pours
) AS p20;

CREATE TEMP TABLE patch10_real_actual AS
SELECT
    e.*,
    p9.order_ids AS actual_order_ids,
    p9.pours AS actual_pours,
    p10.read_ids AS actual_read_ids,
    p10.trace AS actual_trace,
    p10.write_values AS actual_writes,
    p10.final_bowls AS actual_final_bowls,
    p20.trace AS legacy_actual_trace,
    p20.write_values AS legacy_actual_writes,
    p20.final_bowls AS legacy_actual_final_bowls
FROM patch10_real_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
    e.old_bowls,e.raw_drop,e.stone_index
) AS p9
CROSS JOIN LATERAL pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
    e.old_bowls,e.raw_drop,e.stone_index,e.stones,p9.order_ids,p9.pours
) AS p10
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_in_place_bowl_stir_probe_discovery10(
    e.old_bowls,e.raw_drop,e.stone_index,e.stones,p9.order_ids,p9.pours
) AS p20;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(actual_pours IS NOT DISTINCT FROM pours)
)::integer) AS patch10_synthetic_order_and_pours_green_720_of_720
FROM patch10_synthetic_actual;

SELECT 1/((count(*)=720
    AND bool_and(actual_read_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(actual_trace IS NOT DISTINCT FROM expected_trace)
    AND bool_and(actual_writes IS NOT DISTINCT FROM expected_writes)
    AND bool_and(actual_final_bowls IS NOT DISTINCT FROM expected_final_bowls)
)::integer) AS patch10_synthetic_snapshot_green_720_of_720
FROM patch10_synthetic_actual;

SELECT 1/((count(*)=720
    AND bool_and(legacy_actual_trace IS NOT DISTINCT FROM legacy_trace)
    AND bool_and(legacy_actual_writes IS NOT DISTINCT FROM legacy_writes)
    AND bool_and(legacy_actual_final_bowls IS NOT DISTINCT FROM legacy_final_bowls)
)::integer) AS patch10_synthetic_stage20_legacy_preserved_720_of_720
FROM patch10_synthetic_actual;

SELECT count(*) FILTER (
    WHERE actual_final_bowls IS DISTINCT FROM legacy_actual_final_bowls
) AS patch10_synthetic_legacy_final_red_rows
FROM patch10_synthetic_actual;

SELECT count(*) FILTER (
    WHERE actual_trace IS DISTINCT FROM legacy_actual_trace
) AS patch10_synthetic_legacy_trace_red_rows
FROM patch10_synthetic_actual;

SELECT min(g.position) AS patch10_synthetic_first_legacy_divergence_position
FROM patch10_synthetic_actual e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.actual_trace->(g.position-1) IS DISTINCT FROM e.legacy_actual_trace->(g.position-1);

WITH first_diff AS (
    SELECT rank1,min(g.position) AS first_position
    FROM patch10_synthetic_actual e
    CROSS JOIN generate_series(1,6) AS g(position)
    WHERE e.actual_trace->(g.position-1) IS DISTINCT FROM e.legacy_actual_trace->(g.position-1)
    GROUP BY rank1
)
SELECT 1/((count(*)=720 AND bool_and(first_position=2))::integer) AS patch10_synthetic_first_legacy_divergence_position_2
FROM first_diff;

SELECT 1/((count(*) FILTER (
    WHERE actual_final_bowls IS DISTINCT FROM legacy_actual_final_bowls
)=720
    AND count(*) FILTER (
        WHERE actual_trace IS DISTINCT FROM legacy_actual_trace
    )=720
)::integer) AS patch10_synthetic_legacy_red_preserved_720_of_720
FROM patch10_synthetic_actual;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(actual_pours IS NOT DISTINCT FROM pours)
)::integer) AS patch10_real_order_and_pours_green_184_of_184
FROM patch10_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(actual_read_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(actual_trace IS NOT DISTINCT FROM expected_trace)
    AND bool_and(actual_writes IS NOT DISTINCT FROM expected_writes)
    AND bool_and(actual_final_bowls IS NOT DISTINCT FROM expected_final_bowls)
)::integer) AS patch10_real_snapshot_green_184_of_184
FROM patch10_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(legacy_actual_trace IS NOT DISTINCT FROM legacy_trace)
    AND bool_and(legacy_actual_writes IS NOT DISTINCT FROM legacy_writes)
    AND bool_and(legacy_actual_final_bowls IS NOT DISTINCT FROM legacy_final_bowls)
)::integer) AS patch10_real_stage20_legacy_preserved_184_of_184
FROM patch10_real_actual;

SELECT count(*) FILTER (
    WHERE actual_final_bowls IS DISTINCT FROM legacy_actual_final_bowls
) AS patch10_real_legacy_final_red_rows
FROM patch10_real_actual;

SELECT count(*) FILTER (
    WHERE actual_trace IS DISTINCT FROM legacy_actual_trace
) AS patch10_real_legacy_trace_red_rows
FROM patch10_real_actual;

SELECT min(g.position) AS patch10_real_first_legacy_divergence_position
FROM patch10_real_actual e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.actual_trace->(g.position-1) IS DISTINCT FROM e.legacy_actual_trace->(g.position-1);

WITH first_diff AS (
    SELECT case_id,drop_index,min(g.position) AS first_position
    FROM patch10_real_actual e
    CROSS JOIN generate_series(1,6) AS g(position)
    WHERE e.actual_trace->(g.position-1) IS DISTINCT FROM e.legacy_actual_trace->(g.position-1)
    GROUP BY case_id,drop_index
)
SELECT 1/((count(*)=184 AND bool_and(first_position=2))::integer) AS patch10_real_first_legacy_divergence_position_2
FROM first_diff;

SELECT 1/((count(*) FILTER (
    WHERE actual_final_bowls IS DISTINCT FROM legacy_actual_final_bowls
)=184
    AND count(*) FILTER (
        WHERE actual_trace IS DISTINCT FROM legacy_actual_trace
    )=184
)::integer) AS patch10_real_legacy_red_preserved_184_of_184
FROM patch10_real_actual;

WITH probes AS (
    SELECT old_bowls,raw_drop,stone_index,stones,order_ids,pours
    FROM patch10_synthetic_expected
    WHERE rank1 IN (1,7,720)
    UNION ALL
    SELECT old_bowls,raw_drop,stone_index,stones,order_ids,pours
    FROM patch10_real_expected
    WHERE case_id='foundation_equal' AND drop_index IN (1,46)
),
repeated AS (
    SELECT
        a.trace AS trace_a,a.write_values AS writes_a,a.final_bowls AS final_a,
        b.trace AS trace_b,b.write_values AS writes_b,b.final_bowls AS final_b
    FROM probes p
    CROSS JOIN LATERAL pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
        p.old_bowls,p.raw_drop,p.stone_index,p.stones,p.order_ids,p.pours
    ) AS a
    CROSS JOIN LATERAL pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
        p.old_bowls,p.raw_drop,p.stone_index,p.stones,p.order_ids,p.pours
    ) AS b
)
SELECT 1/((count(*)=5 AND bool_and(
    trace_a IS NOT DISTINCT FROM trace_b
    AND writes_a IS NOT DISTINCT FROM writes_b
    AND final_a IS NOT DISTINCT FROM final_b
))::integer) AS patch10_repeated_invocation_exact
FROM repeated;

SELECT 1/(( 
    NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[[11,22,33],[44,55,66]]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,NULL,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1.5,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],'NaN'::numeric,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],0,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],170141183460469231731687303715884105728::numeric,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,0,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,47,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,1,2,3,4,5]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],'[0:5]={1,2,3,4,5,6}'::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[2,1,3,4,5,6]::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],ARRAY[1,2,3,4,5,6]::integer[],
            ARRAY[0,0,0,9,0,0]::numeric[]
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(
            ARRAY[11,22,33,44,55,66]::numeric[],1,1,
            ARRAY[1,2,3,4,5]::numeric[],NULL::integer[],
            ARRAY[0,0,0,0,0,0]::numeric[]
        )
    )
)::integer) AS patch10_invalid_inputs;

SELECT 1/((count(*)=(SELECT count(*) FROM patch10_before_functions)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS patch10_previous_definitions_unchanged
FROM patch10_before_functions;

SELECT 1/((count(*)=1
    AND bool_and(p.proname='snapshot_pending_bowl_stir_patch10')
)::integer) AS patch10_new_function_1
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (
      SELECT 1 FROM patch10_before_functions b WHERE b.oid=p.oid
  );

SELECT 1/((count(*)=1
    AND bool_and(l.lanname='sql' AND p.provolatile='i' AND p.proisstrict)
)::integer) AS patch10_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname='snapshot_pending_bowl_stir_patch10';

SELECT 1/((position('p_bowls[ix.id]' IN pg_get_functiondef(
        'pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])'::regprocedure
    ))>0
    AND position('p_bowls[ix.prev_id]' IN pg_get_functiondef(
        'pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])'::regprocedure
    ))>0
    AND position('p_bowls[ix.next_id]' IN pg_get_functiondef(
        'pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])'::regprocedure
    ))>0
    AND position('w.pending[g.bowl_id]' IN pg_get_functiondef(
        'pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])'::regprocedure
    ))>0
    AND position('w.pending[ix.id]' IN pg_get_functiondef(
        'pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])'::regprocedure
    ))=0
)::integer) AS patch10_snapshot_read_scope;

SELECT 1/((count(*)=1 AND bool_and(
    definition=pg_get_functiondef(oid)
))::integer) AS patch10_stage20_legacy_unchanged
FROM patch10_before_functions
WHERE proname='legacy_in_place_bowl_stir_probe_discovery10';

SELECT 1/((NOT EXISTS (
    SELECT 1 FROM pg_proc p
    JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='pastafari_sql_tamil'
      AND p.proname IN ('snapshot_pending_bowl_stir_patch11','patched_bowl_stir_patch11')
))::integer) AS patch10_patch11_absent;

\copy (SELECT rank1,actual_order_ids,actual_pours,actual_read_ids,actual_trace,actual_writes,actual_final_bowls,expected_trace,expected_writes,expected_final_bowls,legacy_actual_trace,legacy_actual_writes,legacy_actual_final_bowls FROM patch10_synthetic_actual ORDER BY rank1) TO '/evidence/patch10_synthetic_actual.csv' CSV HEADER
\copy (SELECT case_id,drop_index,actual_order_ids,actual_pours,actual_read_ids,actual_trace,actual_writes,actual_final_bowls,expected_trace,expected_writes,expected_final_bowls,legacy_actual_trace,legacy_actual_writes,legacy_actual_final_bowls FROM patch10_real_actual ORDER BY case_id,drop_index) TO '/evidence/patch10_real_actual.csv' CSV HEADER

COMMIT;
