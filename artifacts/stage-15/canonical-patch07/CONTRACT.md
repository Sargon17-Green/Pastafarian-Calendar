# Stage15 / PATCH07 — சோதனை ஒப்பந்தம்

## நோக்கம்

Stage14 DISCOVERY07-ல் கண்டறியப்பட்ட grind-table indexing பிழையைச் சரிசெய்ய வேண்டும். பழைய zero-based storage lookup மாற்றமின்றி இருக்க வேண்டும். அதற்குப் பதிலாக, index 0-இல் sentinel row சேர்த்து, உண்மையான 11 grind rows-ஐ index 1..11-இல் நிலைநிறுத்தும் புதிய adapter route சேர்க்கப்படுகிறது.

## உள்ளீடு மற்றும் வெளியீடு

1. grind_row_patch07(p_index):
   - storage bounds: [0:11][1:5].
   - index 0: sentinel [0,0,0,0,0]; ஐந்தாவது மதிப்பு NONE=0.
   - index 1..11: Appendix A-இன் 11 normative grind rows, அதே வரிசையில்.
   - index -1, 12 அல்லது NULL: NULL.
   - SQL IMMUTABLE STRICT.

2. grind_trace_patch07(seed,p1,p3,p7,stones):
   - stones என்பது lower bound 1 மற்றும் length 5 கொண்ட non-NULL numeric array.
   - சரியாக 11 படிகள்; படி g ஒவ்வொன்றும் grind_row_patch07(g)-ஐப் பயன்படுத்த வேண்டும்.
   - ஒவ்வொரு படியும் ஏற்கப்பட்ட save_value வழியாக மட்டுமே SAVE செய்யப்படும்.
   - sentinel row சேமிப்பில் இருக்க வேண்டும்; recurrence படிகள் 1..11-ஐ மட்டுமே பயன்படுத்த வேண்டும்.
   - தவறான stones domain அல்லது NULL argument: வரிசைகள் எதுவும் திரும்பக்கூடாது.
   - SQL IMMUTABLE STRICT.

3. one_visible_drop_patch07(i,counts,prefix,hidden_store):
   - Stage13-இன் prior_value_patch06 மூலம் p1/p3/p7 பெற வேண்டும்.
   - ஏற்கப்பட்ட stone_state மற்றும் save_value பயன்படுத்த வேண்டும்.
   - 11-step patched trace-இன் grind 11 மதிப்பைத் திருப்ப வேண்டும்.
   - i என்பது 1..46; prefix நீளம் i-1; hidden store lower bound 1, length 7.
   - தவறான domain: NULL.
   - SQL IMMUTABLE STRICT.

## சுயாதீன oracle

Stage14-இன் oracle_discovery07.sql தனி reference database-இல் normative table மற்றும் இரண்டு fixture traces-ஐ உருவாக்கும். Candidate route அந்த oracle-ஐ அழைக்காது. Candidate database-க்கு reference CSV-கள் மட்டும் மாற்றப்படும்.

## அளவிடக்கூடிய ஏற்றுக்கொள்ளல்

1. Sentinel உட்பட 12/12 row positions சரியாக இருக்க வேண்டும்.
2. உண்மையான normative rows 11/11 தனித்தனியாகப் பொருந்த வேண்டும்.
3. இரண்டு fixture-களில் 22/22 trace values மற்றும் row mappings normative oracle-உடன் பொருந்த வேண்டும்.
4. நான்கு frozen real cases-இல் patched first visible drop 4/4: non-NULL, production control-உடன் சமம், normative archived value-உடன் சமம்.
5. அதே real cases-இல் repeated invocation 4/4 byte/value exact.
6. Stage14 legacy route அதன் archived expected-RED நடத்தைத் தக்கவைத்திருக்க வேண்டும்; Stage14 functions அல்லது source மாற்றப்படக்கூடாது.
7. index boundaries, NULL strictness, stones bounds, invalid i/prefix/hidden-store domains சோதிக்கப்பட வேண்டும்.
8. முந்தைய function definitions அனைத்தும் மாறாமல் இருக்க வேண்டும்; இந்த patch துல்லியமாக மூன்று புதிய SQL functions மட்டுமே சேர்க்க வேண்டும்.
9. மூன்று functions-உம் SQL, IMMUTABLE, STRICT ஆக இருக்க வேண்டும். Patch route normative/test oracle-ஐ runtime-இல் அழைக்கக்கூடாது.
10. Stage01–14 regression மற்றும் isolation gates அனைத்தும் புதிய SHA-வில் மீண்டும் PASS ஆக வேண்டும்.

## வரம்பு

இந்த Stage15 PATCH07 மட்டும். Stage14 legacy artifact-கள், production source files, Stage01–14 history, main, protected branches, merge மற்றும் release மாற்றப்படக்கூடாது.
