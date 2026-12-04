-- Stage13 PATCH06: canonical prior-value adapter.
-- Positive slots retain the raw Stage12 visible-only resolver.
-- Nonpositive slots use the Stage11 corrected reversed-store translator.
CREATE FUNCTION pastafari_sql_tamil.prior_value_patch06(
    p_visible numeric[],
    p_hidden_store numeric[],
    p_i integer,
    p_back integer
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CASE
        WHEN p_i-p_back >= 1 THEN
            pastafari_sql_tamil.legacy_prior_discovery06(
                p_visible,p_i,p_back
            )
        WHEN p_i-p_back BETWEEN -6 AND 0 THEN
            pastafari_sql_tamil.hidden_value_patch05(
                p_hidden_store,1-(p_i-p_back)
            )
        ELSE NULL::numeric
    END
$$;
