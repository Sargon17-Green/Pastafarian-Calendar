\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE patch09_permutation_actual AS
SELECT
    e.*,
    legacy.order_ids AS legacy_order_ids,
    legacy.read_ids AS legacy_read_ids,
    legacy.pours AS legacy_pours,
    patched.order_ids AS actual_order_ids,
    patched.alias_ids AS actual_alias_ids,
    patched.read_ids AS actual_read_ids,
    patched.pours AS actual_pours
FROM discovery09_permutation_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
    e.old_bowls,e.raw_drop,e.stone_index
) AS legacy
CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
    e.old_bowls,e.raw_drop,e.stone_index
) AS patched;

CREATE TEMP TABLE patch09_real_actual AS
SELECT
    e.*,
    legacy.order_ids AS legacy_order_ids,
    legacy.read_ids AS legacy_read_ids,
    legacy.pours AS legacy_pours,
    patched.order_ids AS actual_order_ids,
    patched.alias_ids AS actual_alias_ids,
    patched.read_ids AS actual_read_ids,
    patched.pours AS actual_pours
FROM discovery09_real_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
    e.old_bowls,e.raw_drop,e.drop_index
) AS legacy
CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
    e.old_bowls,e.raw_drop,e.drop_index
) AS patched;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids)
)::integer) AS patch09_synthetic_order_green_720_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*)=720
    AND bool_and(actual_alias_ids IS NOT DISTINCT FROM order_ids)
)::integer) AS patch09_synthetic_alias_green_720_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*)=720
    AND bool_and(actual_read_ids IS NOT DISTINCT FROM position_ids)
)::integer) AS patch09_synthetic_position_reads_green_720_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*)=720
    AND bool_and(actual_pours IS NOT DISTINCT FROM normative_pours)
)::integer) AS patch09_synthetic_pours_green_720_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*)=720
    AND bool_and(legacy_order_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(legacy_read_ids=ARRAY[1,2,3]::integer[])
    AND bool_and(legacy_pours IS NOT DISTINCT FROM fixed_pours)
)::integer) AS patch09_synthetic_legacy_scar_preserved_720_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*) FILTER (
        WHERE actual_pours IS DISTINCT FROM legacy_pours
    )=714
    AND count(*) FILTER (
        WHERE actual_pours IS NOT DISTINCT FROM legacy_pours
    )=6)::integer)
    AS patch09_synthetic_legacy_red_preserved_714_of_720
FROM patch09_permutation_actual;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids)
)::integer) AS patch09_real_order_green_184_of_184
FROM patch09_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(actual_alias_ids IS NOT DISTINCT FROM order_ids)
)::integer) AS patch09_real_alias_green_184_of_184
FROM patch09_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(actual_read_ids IS NOT DISTINCT FROM position_ids)
)::integer) AS patch09_real_position_reads_green_184_of_184
FROM patch09_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(actual_pours IS NOT DISTINCT FROM normative_pours)
)::integer) AS patch09_real_pours_green_184_of_184
FROM patch09_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(legacy_order_ids IS NOT DISTINCT FROM order_ids)
    AND bool_and(legacy_read_ids=ARRAY[1,2,3]::integer[])
    AND bool_and(legacy_pours IS NOT DISTINCT FROM fixed_pours)
)::integer) AS patch09_real_legacy_scar_preserved_184_of_184
FROM patch09_real_actual;

SELECT 1/((count(*) FILTER (
        WHERE actual_pours IS DISTINCT FROM legacy_pours
    )=184)::integer)
    AS patch09_real_legacy_red_preserved_184_of_184
FROM patch09_real_actual;

CREATE TEMP TABLE patch09_alias_reads AS
SELECT
    'synthetic'::text AS dataset,
    rank1::text AS row_key,
    g.position,
    pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        old_bowls,actual_alias_ids,g.position
    ) AS actual_bowl,
    old_bowls[order_ids[g.position]] AS expected_bowl
FROM patch09_permutation_actual
CROSS JOIN generate_series(1,6) AS g(position)
UNION ALL
SELECT
    'real'::text,
    case_id||':'||drop_index::text,
    g.position,
    pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        old_bowls,actual_alias_ids,g.position
    ),
    old_bowls[order_ids[g.position]]
FROM patch09_real_actual
CROSS JOIN generate_series(1,6) AS g(position);

SELECT 1/((count(*)=5424
    AND bool_and(actual_bowl IS NOT DISTINCT FROM expected_bowl)
)::integer) AS patch09_alias_reads_all_positions_5424_of_5424
FROM patch09_alias_reads;

CREATE TEMP TABLE patch09_edge_expected(
    raw_drop numeric PRIMARY KEY,
    normative_order integer[] NOT NULL
);
\copy patch09_edge_expected FROM '/evidence/patch09_edge_expected.csv' CSV HEADER

CREATE TEMP TABLE patch09_edge_actual AS
SELECT
    e.raw_drop,
    e.normative_order,
    p.order_ids AS actual_order_ids,
    p.alias_ids AS actual_alias_ids,
    p.read_ids AS actual_read_ids,
    p.pours AS actual_pours
FROM patch09_edge_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
    ARRAY[11,22,33,44,55,66]::numeric[],e.raw_drop,46
) AS p;

SELECT 1/((count(*)=9
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM normative_order)
    AND bool_and(actual_alias_ids IS NOT DISTINCT FROM normative_order)
    AND bool_and(actual_read_ids IS NOT DISTINCT FROM
        ARRAY[normative_order[1],normative_order[2],normative_order[3]]::integer[])
    AND bool_and(cardinality(actual_pours)=6)
    AND bool_and(array_position(actual_pours,NULL::numeric) IS NULL)
    AND bool_and(actual_pours[4]=0 AND actual_pours[5]=0 AND actual_pours[6]=0)
)::integer) AS patch09_edges_9_of_9
FROM patch09_edge_actual;

SELECT 1/(( 
    pastafari_sql_tamil.install_order_aliases_patch09(
        ARRAY[2,4,3,5,6,1]::integer[]
    )=ARRAY[2,4,3,5,6,1]::integer[]
    AND pastafari_sql_tamil.install_order_aliases_patch09(
        ARRAY[1,1,2,3,4,5]::integer[]
    ) IS NULL
    AND pastafari_sql_tamil.install_order_aliases_patch09(
        ARRAY[1,2,3,4,5]::integer[]
    ) IS NULL
    AND pastafari_sql_tamil.install_order_aliases_patch09(
        '[0:5]={1,2,3,4,5,6}'::integer[]
    ) IS NULL
    AND pastafari_sql_tamil.install_order_aliases_patch09(
        ARRAY[[1,2,3],[4,5,6]]::integer[]
    ) IS NULL
    AND pastafari_sql_tamil.install_order_aliases_patch09(NULL::integer[]) IS NULL
    AND pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        ARRAY[11,22,33,44,55,66]::numeric[],
        ARRAY[2,4,3,5,6,1]::integer[],1
    )=22
    AND pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        ARRAY[11,22,33,44,55,66]::numeric[],
        ARRAY[2,4,3,5,6,1]::integer[],0
    ) IS NULL
    AND pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        ARRAY[11,22,33,44,55,66]::numeric[],
        ARRAY[2,4,3,5,6,1]::integer[],7
    ) IS NULL
    AND pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        ARRAY[11,22,33,44,55,66]::numeric[],
        ARRAY[1,1,2,3,4,5]::integer[],1
    ) IS NULL
    AND pastafari_sql_tamil.bowl_by_legacy_position_patch09(
        ARRAY[[11,22,33],[44,55,66]]::numeric[],
        ARRAY[2,4,3,5,6,1]::integer[],1
    ) IS NULL
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55,66]::numeric[],1.5,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55,66]::numeric[],'NaN'::numeric,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55,66]::numeric[],0,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55,66]::numeric[],-1,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55,66]::numeric[],1,0
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,22,33,44,55]::numeric[],1,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[11,NULL,33,44,55,66]::numeric[],1,1
        )
    )
    AND NOT EXISTS (
        SELECT 1 FROM pastafari_sql_tamil.patched_position_pours_patch09(
            ARRAY[[11,22,33],[44,55,66]]::numeric[],1,1
        )
    )
)::integer) AS patch09_invalid_inputs;

WITH probes AS (
    SELECT old_bowls,raw_drop,stone_index AS p_i
    FROM discovery09_permutation_expected
    WHERE rank1 IN (1,7,720)
    UNION ALL
    SELECT old_bowls,raw_drop,drop_index
    FROM discovery09_real_expected
    WHERE case_id='foundation_equal' AND drop_index IN (1,46)
), repeated AS (
    SELECT
        a.order_ids AS order_a,
        a.alias_ids AS alias_a,
        a.read_ids AS reads_a,
        a.pours AS pours_a,
        b.order_ids AS order_b,
        b.alias_ids AS alias_b,
        b.read_ids AS reads_b,
        b.pours AS pours_b
    FROM probes p
    CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
        p.old_bowls,p.raw_drop,p.p_i
    ) AS a
    CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(
        p.old_bowls,p.raw_drop,p.p_i
    ) AS b
)
SELECT 1/((count(*)=5 AND bool_and(
    order_a IS NOT DISTINCT FROM order_b
    AND alias_a IS NOT DISTINCT FROM alias_b
    AND reads_a IS NOT DISTINCT FROM reads_b
    AND pours_a IS NOT DISTINCT FROM pours_b
))::integer) AS patch09_repeated_invocation_exact
FROM repeated;

SELECT 1/((count(*)=(SELECT count(*) FROM patch09_before_functions)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS patch09_previous_definitions_unchanged
FROM patch09_before_functions;

SELECT 1/((count(*)=3
    AND array_agg(p.proname::text ORDER BY p.proname::text)=ARRAY[
        'bowl_by_legacy_position_patch09',
        'install_order_aliases_patch09',
        'patched_position_pours_patch09'
    ]::text[]
)::integer) AS patch09_new_functions_3
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (
      SELECT 1 FROM patch09_before_functions b WHERE b.oid=p.oid
  );

SELECT 1/((count(*)=3
    AND bool_and(l.lanname='sql' AND p.provolatile='i' AND p.proisstrict)
)::integer) AS patch09_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
      'install_order_aliases_patch09',
      'bowl_by_legacy_position_patch09',
      'patched_position_pours_patch09'
  );

SELECT 1/((position('order_patch_from_value_patch08' IN pg_get_functiondef(
        'pastafari_sql_tamil.patched_position_pours_patch09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('install_order_aliases_patch09' IN pg_get_functiondef(
        'pastafari_sql_tamil.patched_position_pours_patch09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('bowl_by_legacy_position_patch09' IN pg_get_functiondef(
        'pastafari_sql_tamil.patched_position_pours_patch09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('p_bowls[p_alias[p_position]]' IN pg_get_functiondef(
        'pastafari_sql_tamil.bowl_by_legacy_position_patch09(numeric[],integer[],integer)'::regprocedure
    ))>0
    AND position('pastafari_sql_tamil_test' IN
        pg_get_functiondef('pastafari_sql_tamil.patched_position_pours_patch09(numeric[],numeric,integer)'::regprocedure)
    )=0
    AND position('bowl_order_from_drop(' IN
        pg_get_functiondef('pastafari_sql_tamil.patched_position_pours_patch09(numeric[],numeric,integer)'::regprocedure)
    )=0
    AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
)::integer) AS patch09_alias_route_scope;

SELECT 1/((NOT EXISTS (
    SELECT 1 FROM pg_proc p
    JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='pastafari_sql_tamil'
      AND p.proname IN (
          'vault_old',
          'pending_bowl_updates',
          'in_place_bowl_update_patch',
          'legacy_in_place_bowl_update'
      )
))::integer) AS patch09_patch10_absent;

\copy (SELECT rank1,raw_drop,actual_order_ids,actual_alias_ids,actual_read_ids,actual_pours,order_ids,normative_pours,legacy_read_ids,legacy_pours FROM patch09_permutation_actual ORDER BY rank1) TO '/evidence/patch09_permutation_actual.csv' CSV HEADER
\copy (SELECT case_id,drop_index,raw_drop,actual_order_ids,actual_alias_ids,actual_read_ids,actual_pours,order_ids,normative_pours,legacy_read_ids,legacy_pours FROM patch09_real_actual ORDER BY case_id,drop_index) TO '/evidence/patch09_real_actual.csv' CSV HEADER
\copy (SELECT * FROM patch09_edge_actual ORDER BY raw_drop) TO '/evidence/patch09_edge_actual.csv' CSV HEADER

COMMIT;
