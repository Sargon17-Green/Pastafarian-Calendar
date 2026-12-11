# கட்டம் 39 — PATCH19 ஒப்பந்தம்

## நிலை மற்றும் நோக்கம்

நிலை: OPEN_NOT_ACCEPTED.

Stage38/DISCOVERY19-இல் gate_index_at_or_before, gate_index_at_or_after, exact_gate_index ஆகிய மூன்று production functions-லும் NaN, Infinity, -Infinity உள்ளீடுகள் ஒவ்வொன்றும் 2,000 ms statement timeout-ஐ எட்டின. Stage38 adjudication ACCEPTED_EXPECTED_RED; இந்த ஆதாரத்தின் அடிப்படையில் PATCH19 தொடங்கப்படுகிறது.

நோக்கம்: non-finite numeric உள்ளீடுகள் recursive gate walk-ஐத் தொடங்குவதற்கு முன்பே நிராகரிக்கப்பட வேண்டும். finite integral உள்ளீடுகளின் தற்போதைய நடத்தை மாறக்கூடாது.

## குறைபாட்டின் காரணம்

தற்போதைய gate_index_at_or_before(p_day numeric)-இன் base CTE-யில் p_day=trunc(p_day) மட்டும் உள்ளது. PostgreSQL NUMERIC-இல் NaN, Infinity, -Infinity ஆகியவை truncation-க்கு சமமாக இருக்கக்கூடும். எனவே special value-கள் finite integer guard-ஐத் தாண்டி recursive walk-ஐத் தொடங்குகின்றன; அது 2,000 ms-க்குள் முடிவதில்லை.

gate_index_at_or_after மற்றும் exact_gate_index இரண்டும் gate_index_at_or_before-ஐ அழைக்கின்றன. ஆகவே அடிப்படை selector-இல் ஆரம்ப guard சேர்ப்பது மூன்று functions-க்கும் ஒரே பாதுகாப்பை வழங்கும்.

## அனுமதிக்கப்பட்ட production மாற்றம்

மாற்ற வேண்டிய ஒரே production file:

sql/14_stage02_gate_day_selector.sql

gate_index_at_or_before-இன் base CTE-யில் foundation வாசிப்புக்கு முன் இந்த guard சேர்க்கப்பட வேண்டும்:

~~~sql
WHERE p_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
  AND p_day=trunc(p_day)
~~~

இது NULL-ஐ STRICT பண்பு வழியாகவும், fractional மதிப்புகளை trunc equality வழியாகவும் நிராகரிக்கும் தற்போதைய ஒப்பந்தத்தைப் பாதுகாக்க வேண்டும். gate_index_at_or_after, exact_gate_index, gate_day அல்லது வேறு production function-களின் உடலை மாற்ற வேண்டிய அவசியமில்லை; அவற்றின் தற்போதைய அழைப்பு வழி கீழ் selector-இன் NULL முடிவை மேலே பரப்ப வேண்டும்.

## உள்ளீடு, வெளியீடு மற்றும் சோதனைத் தொகுப்பு

### 1. Finite differential cases — 12

Stage36 உறையவைக்கப்பட்ட மூன்று உண்மையான ஆண்டுகளிலிருந்து நான்கு எல்லைகள் தேர்ந்தெடுக்கப்படும்: 4999 திறப்பு, 4999/5000 shared boundary, 5000/5001 shared boundary, 5001 மூடல். ஒவ்வொரு எல்லைக்கும் d-1, d, d+1 என மூன்று இலக்குகள்.

ஒவ்வொரு இலக்கிலும் production gate_index_at_or_before, gate_day(i), gate_day(i+1) ஆகியவை தனி reference schema-இன் அதே மூன்று மதிப்புகளுடன் பொருந்த வேண்டும். இரு gate-day மதிப்புகளும் previous <= target < next என்ற interval-ஐ நிரூபிக்க வேண்டும். நான்கு எல்லைகளிலும் தொடர்ச்சி சரிபார்க்கப்பட வேண்டும்.

### 2. Non-finite probes — 9

மூன்று functions × மூன்று inputs:

- gate_index_at_or_before
- gate_index_at_or_after
- exact_gate_index

ஒவ்வொன்றுக்கும் NaN, Infinity, -Infinity.

ஒவ்வொரு probe-க்கும் statement_timeout=2000ms, வெளிப்புற watchdog 5s. ஒவ்வொன்றும் exit code 0, output NULL, status NULL, elapsed <2000ms ஆக இருக்க வேண்டும். Timeout, watchdog timeout, SQL error, empty output அல்லது non-NULL முடிவு ஏற்றுக்கொள்ளப்படாது.

### 3. Controls — 6

மூன்று functions × NULL::numeric மற்றும் 0.5::numeric. ஆறிலும் exit code 0, output NULL, elapsed <2000ms இருக்க வேண்டும்.

## சுயாதீன oracle மற்றும் audit

- Stage38 ஏற்றுக்கொள்ளப்பட்ட adjudication artifact-இலிருந்து Stage36 fixture மீண்டும் பெறப்படும்; அதன் SHA-256 உறுதிப்படுத்தப்படும்.
- Production மற்றும் reference databases தனித்தனியாக உருவாக்கப்படும்.
- Reference database மட்டும் pastafari_sql_tamil_test functions-ஐக் கொண்டிருக்கும்.
- Reference oracle: gate_index_at_or_before(target), பின்னர் gate_day(index) மற்றும் gate_day(index+1). Production functions reference oracle-இல் பயன்படுத்தப்படக்கூடாது.
- Python audit fixture provenance, 12 finite rows, interval/continuity, 9 non-finite receipts, 6 controls, static SQL guard மற்றும் production function before/after equality ஆகியவற்றைச் சரிபார்க்கும்.
- test_patch19.sql மூன்று functions-இன் STABLE STRICT பண்புகளையும், அடிப்படை selector-இல் special-value guard இருப்பதையும் உறுதிப்படுத்தும்.

## சூழல் மற்றும் வரம்புகள்

- PostgreSQL 17.12.
- Docker: --network none, 2 CPU, 2 GiB RAM.
- Finite query statement timeout: 120000ms; ஒவ்வொரு query-க்கும் வெளிப்புற watchdog 125s.
- Non-finite மற்றும் control query statement timeout: 2000ms; வெளிப்புற watchdog 5s.
- மொத்த workflow timeout: 60 நிமிடங்கள்.
- 21 production source Git locks மற்றும் ஒரு normative reference lock; sql/14_stage02_gate_day_selector.sql மட்டுமே production source மாற்றமாக இருக்க வேண்டும்.
- Production function definitions சோதனைக்கு முன்பும் பின்பும் byte-for-byte ஒன்றாக இருக்க வேண்டும்.
- main, merge, protected branch, release, tag, reset அல்லது வேறு கிளை மாற்றம் இந்தக் கட்டத்தில் இல்லை.

## ஏற்றுக்கொள்ளும் நிபந்தனைகள்

1. சரியான SQL+தமிழ் branch மற்றும் tested checkout SHA.
2. Stage38 ACCEPTED_EXPECTED_RED report மற்றும் artifact provenance சரிபார்க்கப்பட வேண்டும்.
3. 21/21 production source locks மற்றும் 1/1 reference lock பொருந்த வேண்டும்.
4. 12/12 finite targets production/reference-இல் முழுமையாகப் பொருந்த வேண்டும்; mismatch 0.
5. 9/9 non-finite probes NULL, exit 0, ஒவ்வொன்றும் <2000ms.
6. 6/6 controls NULL, exit 0, ஒவ்வொன்றும் <2000ms.
7. Static guard, STABLE STRICT, production schema/reference schema isolation PASS.
8. Production function before/after snapshots byte-for-byte ஒரே மாதிரி.
9. Python audit PATCH19_CLASSIFICATION=ACCEPTED_GREEN எனத் தர வேண்டும்.
10. CI run completed/success; artifact SHA-256, CRC மற்றும் உள்ளக manifest சரிபார்க்கப்பட வேண்டும்.

எல்லா நிபந்தனைகளும் நிறைவேறினால் மட்டுமே Stage39 ACCEPTED_GREEN.