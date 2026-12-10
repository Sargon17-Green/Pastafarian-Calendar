# கட்டம் 38 — DISCOVERY19 நியமன ஒப்பந்தம்

நிலை: **OPEN_NOT_ACCEPTED**. இது ஆதாரமுள்ள சோதனை நியமனம் மட்டுமே; runtime குறைபாடு இதுவரை நிரூபிக்கப்படவில்லை.

## நோக்கம் மற்றும் எல்லை

`pastafari_sql_tamil.gate_index_at_or_before(p_day)` ஒரு நாளுக்கு முந்தையோ அதே நாளிலோ உள்ள கடைசி வாயிலின் குறியீட்டைத் திருப்புகிறதா என்பதை, Stage36-இல் ஏற்றுக்கொள்ளப்பட்ட உண்மையான 4999–5001 ஆண்டு எல்லைகளில் சரிபார்க்க வேண்டும். அதே நேரத்தில் `NaN`, `Infinity`, `-Infinity` போன்ற PostgreSQL `numeric` special values காரணமாக recursive walk முடிவில்லாமல் தொடரும் அபாயத்தையும் பாதுகாப்பாகச் சோதிக்க வேண்டும்.

இது **DISCOVERY19 மட்டும்**. `sql/` production கோப்புகளை மாற்றவோ, புதிய production function சேர்க்கவோ, PATCH19-ஐ முன்கூட்டியே தொடங்கவோ கூடாது.

## ஆதாரமுள்ள கருதுகோள் — இன்னும் நிரூபிக்கப்படாதது

`sql/14_stage02_gate_day_selector.sql`-இல் `gate_index_at_or_before` உள்ளீட்டை `p_day=trunc(p_day)` என்ற நிபந்தனையால் மட்டும் வடிகட்டுகிறது; `NaN`, `Infinity`, `-Infinity`-ஐ வெளிப்படையாக நிராகரிப்பதில்லை. அதே repository-யின் `sql/16_stage02_year5000.sql` special values `trunc()`-க்கு சமமாக ஒப்பிடப்படலாம் என்று குறிப்பிட்டு, recursive walk-க்கு முன் அவற்றைத் தனியாக நிராகரிக்கிறது.

`gate_index_at_or_before`-இன் recursive walk-க்கு தனியான step budget இல்லை. PostgreSQL `numeric` ஒப்பீட்டில் `NaN` மற்றும் `Infinity` finite மதிப்புகளைவிட மேலாகவும், `-Infinity` கீழாகவும் வருவதால், special value-கள் integer guard-ஐத் தாண்டினால் forward அல்லது backward walk நிறுத்த நிபந்தனையை அடையாமல் போகலாம். `gate_index_at_or_after` மற்றும் `exact_gate_index` இரண்டும் `gate_index_at_or_before`-ஐ அழைக்கின்றன.

இது source-level அபாயக் கருதுகோள் மட்டுமே. CI இயக்கத்தில் timeout அல்லது தவறான முடிவு பதிவாகும்வரை இதை உண்மையான RED என்று அறிவிக்கக்கூடாது.

## கணித ஒப்பந்தம்

ஒவ்வொரு ஆதரிக்கப்படும் finite முழு நாள் `d`-க்கும்:

`i = max { k ∈ ℤ | gate_day(k) ≤ d }`.

அதனால் `gate_day(i) ≤ d < gate_day(i+1)` இருக்க வேண்டும். `d` துல்லிய வாயில் நாளாக இருந்தால் `exact_gate_index(d)=i`; இல்லையெனில் அது `NULL`. `gate_index_at_or_after(d)` துல்லிய வாயிலில் `i`, மற்ற நாட்களில் `i+1` ஆக இருக்க வேண்டும்.

NULL, fractional மற்றும் non-finite நாட்கள் ஆதரிக்கப்படாதவை; அவை குறுகிய, வரையறுக்கப்பட்ட நேரத்தில் SQL `NULL` ஆகத் திரும்ப வேண்டும். அவற்றுக்காக recursive walk தொடங்கக் கூடாது.

## Witness A — உண்மையான ஆண்டு எல்லைகளில் finite index continuity

Fixture: Stage36 ஏற்றுக்கொள்ளப்பட்ட artifact `16327653195`, archive SHA-256 `7498de78de3e4f9113ee6882c6a7909f0f1ee6f338093e9fd713df2c8236c378`; `discovery18_years.csv` SHA-256 `0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba`.

உண்மையான fixture வரிசைகள் மட்டும் பயன்படுத்தப்பட வேண்டும்:

| ஆண்டு | திறப்பு வாயில் நாள் | முடிவு வாயில் நாள் |
|---:|---:|---:|
| 4999 | -15061829 | -15057703 |
| 5000 | -15057703 | -15053459 |
| 5001 | -15053459 | -15047892 |

நான்கு தனித்த எல்லை நாட்கள் `-15061829`, `-15057703`, `-15053459`, `-15047892`. ஒவ்வொன்றுக்கும் `d-1`, `d`, `d+1` சோதிக்கப்பட வேண்டும்; மொத்தம் 12 finite targets.

ஒவ்வொரு target-க்கும் production `gate_index_at_or_before(d)` முடிவு சுயாதீன reference cache-இன் முடிவுடன் ஒப்பிடப்பட வேண்டும். மேலும் `gate_day(i) ≤ d < gate_day(i+1)` உறுதிப்படுத்தப்பட வேண்டும். பகிரப்பட்ட ஆண்டு எல்லைகளில் 4999 முடிவு index = 5000 திறப்பு index; 5000 முடிவு index = 5001 திறப்பு index என்பதை உறுதிப்படுத்த வேண்டும்.

## Witness B — non-finite முடிவுறுதல் மற்றும் fail-closed நடத்தை

தனி PostgreSQL அழைப்புகளில் பின்வரும் 9 probes இயக்கப்பட வேண்டும்:

- Functions: `gate_index_at_or_before`, `gate_index_at_or_after`, `exact_gate_index`.
- ஒவ்வொரு function-க்கும் உள்ளீடுகள்: `NaN`, `Infinity`, `-Infinity`.
- ஒவ்வொரு probe-க்கும் தனித்த `statement_timeout=2000ms`; ஒரு probe timeout ஆனாலும் மற்ற probes தொடர வேண்டும்.
- ஒவ்வொரு probe-க்கும் exit code, SQL output, timeout/error உரை, elapsed milliseconds ஆகிய receipt-கள் சேமிக்கப்பட வேண்டும்.

ஒவ்வொரு special value-க்கும் எதிர்பார்க்கப்படும் ஒப்பந்தம்: இரண்டு வினாடிகளுக்குள் SQL `NULL`; timeout அல்லது non-NULL முடிவு குறைபாட்டு சான்றாகும். Timeout-ஐ மறைக்கவோ, எல்லா probes-ஐயும் ஒரே transaction-இல் இயக்கி முதல் தோல்வியால் மீதியை இழக்கவோ கூடாது.

கட்டுப்பாட்டு probes: மூன்று functions-க்கும் `NULL` மற்றும் fractional நாள் — மொத்தம் 6; அனைத்தும் விரைவாக SQL `NULL` திருப்ப வேண்டும்.

## சுயாதீன oracle மற்றும் தனிமைப்படுத்தல்

- Production-only database-இல் production SQL மற்றும் Native probes மட்டும் ஏற்றப்பட வேண்டும்; `pastafari_sql_tamil_test` schema இருக்கக்கூடாது.
- Differential database தனியாக உருவாக்கப்பட்டு, அதில் மட்டும் `sql/test/10_normative_reference.sql` ஏற்றப்பட வேண்டும்.
- Reference `pastafari_sql_tamil_test.gate_index_at_or_before(d)` மூலம் cache-ஐ target வரை விரிவாக்கிய பின், `pastafari_sql_tamil_test.gate_cache`-இல் `gate_day ≤ d` கொண்ட அதிகபட்ச `gate_index`-ஐ நேரடியாகத் தேர்ந்தெடுப்பதே எதிர்பார்க்கப்படும் index. அடுத்த cached/reference gate `d`-ஐ விடப் பெரியது என்பதை உறுதிப்படுத்த வேண்டும்.
- Production முடிவை reference schema-இல் இருந்து பெறக்கூடாது; reference functions production database-இல் ஏற்றப்படவோ production function body-இல் அழைக்கப்படவோ கூடாது.
- தனித்த Python audit, வெளியேற்றப்பட்ட CSV-இல் உள்ள 12 target, production index, reference index, முந்தைய gate நாள், அடுத்த gate நாள் ஆகியவற்றை மீண்டும் கணக்கிட்டு interval மற்றும் continuity நிபந்தனைகளைச் சரிபார்க்க வேண்டும்.

## வள வரம்புகள் மற்றும் சான்றுத் தொகுப்பு

- PostgreSQL `17.12`; ஒரு தனி runner; அதிகபட்சம் 2 CPU மற்றும் 2 GiB memory; network access இல்லை.
- ஒவ்வொரு finite target query-க்கும் அதிகபட்சம் 120 வினாடி; ஒவ்வொரு non-finite probe-க்கும் 2 வினாடி; முழு workflow-க்கும் அதிகபட்சம் 60 நிமிடம்.
- 21 production source Git locks மீண்டும் சரிபார்க்கப்பட வேண்டும்; Stage36 fixture SHA-வும் ஒப்பிடப்பட வேண்டும்.
- Artifact-இல் PostgreSQL பதிப்பு, commit SHA, source locks, 12 finite result rows, reference-cache evidence, 9 non-finite receipts, 6 control receipts, Python audit, exit codes, SHA-256 manifest மற்றும் ZIP CRC ஆகியவை இருக்க வேண்டும்.

## ஏற்றுக்கொள்ளல் மற்றும் அடுத்த கட்டத் தீர்மானம்

1. CI run `completed/success` ஆகவும், சோதிக்கப்பட்ட SHA தற்போதைய `SQL+தமிழ்` HEAD-உடன் ஒன்றாகவும் இருக்க வேண்டும்.
2. 12 finite targets அனைத்திற்கும் production/reference index ஒப்பீடும் interval bracket-உம் பதிவாக வேண்டும்.
3. 9 non-finite probes மற்றும் 6 controls அனைத்திற்கும் தனித்த receipts இருக்க வேண்டும்; எந்த probe-யும் watchdog இல்லாமல் முடிவில்லாமல் இயங்கக்கூடாது.
4. Python audit PASS; 21/21 source locks; production SQL மாற்றமின்மை; artifact SHA/CRC/manifest சரிபார்ப்பு அவசியம்.
5. குறைந்தது ஒரு finite mismatch அல்லது non-finite timeout/non-NULL முடிவு மீண்டும் உருவாக்கப்பட்டால் மட்டுமே `ACCEPTED_EXPECTED_RED` என வகைப்படுத்தலாம். எல்லா சோதனைகளும் சரியாக இருந்தால் `ACCEPTED_GREEN_NO_DEFECT` எனப் பதிவு செய்து PATCH19 தொடங்கக்கூடாது; வேறு ஆதாரமுள்ள குறைபாட்டை நியமிக்க வேண்டும்.
6. முழுமையான log அல்லது artifact இல்லாத run ஏற்றுக்கொள்ளப்படாது. Queued/in-progress என்பது PASS அல்ல.

இந்த ஒப்பந்தம் உருவாக்கப்பட்ட நேரத்தில் Stage38 Native, Differential அல்லது CI run எதுவும் தொடங்கப்படவில்லை. Stage38 முடிவு, RED எண்ணிக்கை அல்லது PATCH19 அனுமதி எதுவும் முன்கூட்டியே அறிவிக்கப்படவில்லை.