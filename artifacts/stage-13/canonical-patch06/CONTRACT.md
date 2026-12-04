# Stage13 / PATCH06 — சோதனை ஒப்பந்தம்

## நோக்கம்

Stage12 DISCOVERY06 இல் நிரூபிக்கப்பட்ட visible-only வரலாற்று குறைபாட்டைச் சரிசெய்யும் ஒரே canonical prior-value adapter-ஐச் சேர்த்தல். Stage12 இன் raw resolver மாற்றமின்றி இருக்க வேண்டும்.

## செயல்பாட்டு ஒப்பந்தம்

உள்ளீடுகள்: `p_visible numeric[]`, தலைகீழாகச் சேமிக்கப்பட்ட `p_hidden_store numeric[]`, `p_i integer`, `p_back integer`.

`slot = p_i - p_back`.

- `slot >= 1`: Stage12 இன் `legacy_prior_discovery06(p_visible,p_i,p_back)` வழியாக visible prefix-ஐ வாசிக்க வேண்டும்.
- `-6 <= slot <= 0`: `k = 1 - slot`; Stage11 இன் `hidden_value_patch05(p_hidden_store,k)` வழியாக மறைந்த மதிப்பை வாசிக்க வேண்டும்.
- இதர slot-கள்: `NULL`.
- Function: `IMMUTABLE STRICT`.
- சேமிப்பு வரிசையை மாற்றக்கூடாது; Stage11 hidden translator-ஐ மீண்டும் செயல்படுத்தக்கூடாது.
- Stage01–12 functions, Stage12 expected-RED route, Stage11 control, production `visible_drops` ஆகியவற்றை மாற்றக்கூடாது.

## அளவிடக்கூடிய ஏற்றுக்கொள்ளல்

1. Stage12 independent index oracle-இன் 138 வரிசைகளும் PATCH06 adapter-இல் 138/138 பொருந்த வேண்டும்.
2. நேர்மறை slot-கள் 127/127: raw legacy visible lookup-உடன் சமமாக இருக்க வேண்டும்.
3. nonpositive slot-கள் 11/11: corrected hidden oracle-உடன் பொருந்த வேண்டும்; ஏழு தனித்த hidden மதிப்புகளும் இருக்க வேண்டும்.
4. உண்மையான production output-இல் `i=2, back=1, slot=1` positive probe நான்கு frozen cases-இலும் பொருந்த வேண்டும்.
5. உண்மையான reversed hidden store-இல் `slot=0,-2,-6` probe-கள் முறையே hidden 1, 3, 7-ஐ நான்கு cases-இலும் திருப்ப வேண்டும்.
6. invalid domains, NULL strictness, immutability, ஒரே புதிய function, முந்தைய function definitions மாற்றமின்மை ஆகியவை PASS ஆக வேண்டும்.
7. Stage12 expected-RED மற்றும் Stage01–11 regression gates புதிய SHA-வில் மீண்டும் PASS ஆக வேண்டும்.

## வரம்பு

இந்த PATCH06 adapter மட்டுமே. Stage14 grind-table/sentinel அல்லது புதிய visible-drop builder இதில் சேராது. main, merge, release, publication இல்லை.
