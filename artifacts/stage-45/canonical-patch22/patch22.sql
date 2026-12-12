-- கட்டம் 45. திருத்தம் 22. தனிமைப்படுத்தப்பட்ட பெயர்த் தேர்வு.
-- மறு பெயர்கள் இல்லாதது மட்டும் போதாது. அதே தரவரிசைக்குரிய
-- சரியான வரிசையுடன் ஒவ்வொரு இடமும் பொருந்தினால் மட்டுமே மீள்பயன்பாடு.
CREATE SCHEMA stage45_patch;

CREATE FUNCTION stage45_patch.names_at(n integer,k integer,q numeric)
RETURNS TABLE(legacy integer[],corrected integer[],patched integer[],reused boolean)
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
BEGIN
 legacy := stage44_legacy.names_at(n,k,q);
 IF legacy IS NULL THEN RETURN; END IF;
 corrected := pastafari_sql_tamil.cutlet_names_unrank(n,k,q);
 IF corrected IS NULL THEN RETURN; END IF;

 reused := legacy = corrected;
 patched := CASE WHEN reused THEN legacy ELSE corrected END;
 RETURN NEXT;
END;
$fn$;

CREATE FUNCTION stage45_patch.select_names(s pastafari_sql_tamil.sauce_result,k integer)
RETURNS TABLE(total_count numeric,chosen_rank numeric,legacy integer[],
              corrected integer[],patched integer[],reused boolean)
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
BEGIN
 -- பழைய வழியிலிருந்து அளவு, தரவரிசை, பெயர் வரிசை மூன்றையும் ஒரே
 -- அழைப்பில் பெறுகிறோம். புதிய தரவரிசையைத் தேர்ந்தெடுப்பதில்லை.
 SELECT src.total_count,src.chosen_rank,src.parts
 INTO total_count,chosen_rank,legacy
 FROM stage44_legacy.select_names(s,k) AS src;
 IF NOT FOUND OR legacy IS NULL THEN RETURN; END IF;
 corrected := pastafari_sql_tamil.cutlet_names_unrank(17,k,chosen_rank);
 IF corrected IS NULL THEN RETURN; END IF;

 reused := legacy = corrected;
 patched := CASE WHEN reused THEN legacy ELSE corrected END;
 RETURN NEXT;
END;
$fn$;
