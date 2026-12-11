# கட்டம் 40 — DISCOVERY20 ஒப்பந்தம்

## நிலை மற்றும் நோக்கம்

நிலை: OPEN_NOT_ACCEPTED.

Stage39/PATCH19 ஏற்றுக்கொள்ளப்பட்டது. Stage39 சோதனைகள் gate_index_at_or_before-இன் finite boundary நடத்தை 12 இலக்குகளில் சோதித்தன; gate_index_at_or_after மற்றும் exact_gate_index ஆகியவற்றுக்கு non-finite மற்றும் control probes மட்டும் இருந்தன. அவற்றின் finite boundary semantics இன்னும் நேரடியாகச் சரிபார்க்கப்படவில்லை.

இந்தக் கட்டம் production SQL-ஐ மாற்றாது. இரண்டு selector functions-இன் finite முடிவுகளை Stage39 ஏற்றுக்கொள்ளப்பட்ட artifact-இல் உறையவைக்கப்பட்ட independent reference receipts-இன் அடிப்படையில் சோதிக்கும்.

## சுயாதீன oracle

- Stage39 artifact ID: 16507445478.
- Stage39 artifact SHA-256: 9c59c17e520dba0688113deff100f6f73bb6b713ab35442a4d068922ce57cb02.
- Stage39 artifact-இன் artifact-sha256.txt manifest மற்றும் ZIP digest இரண்டும் சரிபார்க்கப்பட வேண்டும்.
- Oracle input: Stage39 finite_results.csv-இன் reference_index, reference_previous_gate_day, reference_next_gate_day மற்றும் target புலங்கள்.
- ஒவ்வொரு இலக்குக்கும் reference interval: previous_gate_day <= target < next_gate_day.
- i = reference_index எனில்:
  - expected gate_index_at_or_after = i, target == previous_gate_day என்றால்; இல்லையெனில் i+1.
  - expected exact_gate_index = i, target == previous_gate_day என்றால்; இல்லையெனில் NULL.
- Oracle மதிப்புகள் Stage39-இல் தனிமைப்படுத்தப்பட்ட reference schema-இல் கணக்கிடப்பட்டவை. இந்தக் கட்டத்தில் expected முடிவுகளை production functions-இலிருந்து கணக்கிடக்கூடாது.

## இலக்குகள் மற்றும் சோதனைகள்

Stage36 உறையவைக்கப்பட்ட மூன்று உண்மையான ஆண்டுகளின் நான்கு எல்லைகள் பயன்படுத்தப்படும்: 4999 திறப்பு, 4999/5000 shared boundary, 5000/5001 shared boundary, 5001 மூடல். ஒவ்வொரு எல்லைக்கும் d-1, d, d+1 என மூன்று இலக்குகள்; மொத்தம் 12 இலக்குகள்.

### 1. Finite selector probes — 24

- gate_index_at_or_after: 12 இலக்குகள்.
- exact_gate_index: அதே 12 இலக்குகள்.
- ஒவ்வொரு probe-க்கும் exit code 0, SQL status OK, வெளிப்புற watchdog 125s, statement_timeout=120000ms.
- Production முடிவு oracle-இன் expected value-உடன் துல்லியமாகப் பொருந்த வேண்டும்.
- gate_index_at_or_after mismatch: 0.
- exact_gate_index mismatch: 0.
- நான்கு boundary-at இலக்குகளில் exact_gate_index index-ஐத் திருப்ப வேண்டும்; மீதமுள்ள எட்டு இலக்குகளில் NULL திரும்ப வேண்டும்.
- அனைத்து 12 இலக்குகளிலும் gate_index_at_or_after non-NULL index-ஐத் திருப்ப வேண்டும்.

### 2. Controls — 4

இரண்டு functions × NULL::numeric மற்றும் 0.5::numeric. நான்கிலும் exit code 0, output NULL, statement_timeout=2000ms, வெளிப்புற watchdog 5s; elapsed <2000ms.

## Static மற்றும் integrity சோதனைகள்

- gate_index_at_or_after(numeric), exact_gate_index(numeric) இரண்டும் STABLE STRICT ஆக இருக்க வேண்டும்.
- Production database-இல் reference schema இருக்கக்கூடாது.
- Production schema-இல் இரண்டு selector functions இருக்க வேண்டும்.
- gate_day, gate_index_at_or_before, gate_index_at_or_after, exact_gate_index ஆகிய நான்கு production function definitions சோதனைக்கு முன்பும் பின்பும் byte-for-byte ஒரே மாதிரி இருக்க வேண்டும்.
- Stage39 artifact digest, manifest, acceptance-summary மற்றும் 12 reference rows சரிபார்க்கப்பட வேண்டும்.
- 21/21 production source Git locks மற்றும் 1/1 normative reference lock பொருந்த வேண்டும்.
- Production SQL source மாற்றம் எதுவும் இருக்கக்கூடாது.

## சூழல் மற்றும் வரம்புகள்

- PostgreSQL 17.12.
- Docker --network none, 2 CPU, 2 GiB RAM.
- Finite query statement_timeout=120000ms; வெளிப்புற watchdog 125s.
- Control query statement_timeout=2000ms; வெளிப்புற watchdog 5s.
- மொத்த workflow timeout 60 நிமிடங்கள்.
- Stage39 accepted artifact-இல் உள்ள reference receipts மட்டுமே oracle; production functions-ஐ oracle ஆகப் பயன்படுத்தக்கூடாது.
- main, merge, protected branch, release, tag, reset அல்லது வேறு branch மாற்றம் இந்தக் கட்டத்தில் இல்லை.

## ஏற்றுக்கொள்ளும் நிபந்தனைகள்

1. சரியான SQL+தமிழ் branch மற்றும் Stage39-க்கு பிந்தைய tested checkout SHA.
2. Stage39 artifact SHA-256, ZIP CRC, 23/23 manifest மற்றும் ACCEPTED_GREEN status சரிபார்க்கப்பட வேண்டும்.
3. 12/12 reference rows முழுமையாகப் பயன்படுத்தப்பட வேண்டும்; interval validation 12/12.
4. gate_index_at_or_after முடிவுகள் 12/12 oracle-உடன் பொருந்த வேண்டும்.
5. exact_gate_index முடிவுகள் 12/12 oracle-உடன் பொருந்த வேண்டும்; exact hits 4/4, non-exact NULL 8/8.
6. Controls 4/4 NULL, exit 0, elapsed <2000ms.
7. STABLE STRICT properties மற்றும் schema isolation PASS.
8. Production function before/after snapshots byte-for-byte ஒரே மாதிரி.
9. 21/21 production source locks மற்றும் 1/1 reference lock PASS.
10. Python audit DISCOVERY20_CLASSIFICATION=ACCEPTED_GREEN எனத் தர வேண்டும்; CI run completed/success மற்றும் artifact SHA/CRC/manifest சரிபார்க்கப்பட வேண்டும்.

அனைத்து நிபந்தனைகளும் பூர்த்தியானால் மட்டுமே Stage40 ACCEPTED_GREEN.
