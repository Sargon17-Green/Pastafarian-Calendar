-- הטלאי שומר את ה־legacy השגוי; הקריאה אליו נשארת אמיתית על clone נפרד.
-- כל חמש התוצאות נדרסות מחדש מתוך snapshot יחיד של המצב הישן.
CREATE FUNCTION pastafari_sql_tamil.stone_patch(p_i integer,p_s numeric[])
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH old AS MATERIALIZED (
      SELECT ARRAY(
        SELECT u.x
        FROM unnest(p_s) WITH ORDINALITY AS u(x,n)
        ORDER BY u.n
      ) AS v
    ),
    legacy AS MATERIALIZED (
      SELECT pastafari_sql_tamil.stone_legacy_handler(
        p_i,
        ARRAY(
          SELECT u.x
          FROM unnest(old.v) WITH ORDINALITY AS u(x,n)
          ORDER BY u.n
        )
      ) AS garbage
      FROM old
    ),
    overwritten AS MATERIALIZED (
      SELECT ARRAY[
        pastafari_sql_tamil.save_value(old.v[1]*old.v[1]+3*old.v[2]+p_i),
        pastafari_sql_tamil.save_value(old.v[2]*old.v[2]+5*old.v[3]+old.v[1]),
        pastafari_sql_tamil.save_value(old.v[3]*old.v[3]+7*old.v[4]+old.v[2]),
        pastafari_sql_tamil.save_value(old.v[4]*old.v[4]+11*old.v[5]+old.v[3]),
        pastafari_sql_tamil.save_value(old.v[5]*old.v[5]+13*old.v[1]+old.v[4])
      ]::numeric[] AS corrected
      FROM old
    )
    SELECT overwritten.corrected
    FROM legacy CROSS JOIN overwritten
    WHERE cardinality(legacy.garbage)=5
$$;

-- בונה הטבלה נשאר במסלול הקנוני, אך כל מעבר עובר דרך PATCH04.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.stone_table_through_legacy_builder()
RETURNS TABLE(stone_index integer,stone_values numeric[]) LANGUAGE SQL IMMUTABLE AS $$
    WITH RECURSIVE t(i,v) AS (
      SELECT 1,ARRAY[17,29,43,71,101]::numeric[]
      UNION ALL
      SELECT i+1,pastafari_sql_tamil.stone_patch(i+1,v) FROM t WHERE i<46
    ) SELECT i,v FROM t ORDER BY i
$$;
