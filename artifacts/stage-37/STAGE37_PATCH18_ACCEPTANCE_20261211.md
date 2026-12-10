# கட்டம் 37 — PATCH18 ஏற்றுக்கொள்ளல் பதிவு

## தீர்ப்பு

நிலை: **ACCEPTED_GREEN**.

இந்த ஏற்றுக்கொள்ளல் Stage37-இன் சோதனை-மட்டும் எல்லைக்குரியது. இது Stage02 முழுமையாக முடிந்தது, production SQL திருத்தப்பட்டது, அல்லது வெளியீடு தயாராக உள்ளது என்று பொருளல்ல.

## GitHub மற்றும் CI அடையாளம்

- கிளை: `SQL+தமிழ்`.
- சோதிக்கப்பட்ட SHA: `da530ec18da63e8668dda7ceaa5915faf3c0aec3`.
- CI run: `48650817264` — `completed / success`.
- Job: `149525407229` — `completed / success`.
- PostgreSQL: `17.12`.
- Workflow நேரம்: 2026-12-10; சோதனைச் SHA மற்றும் கிளைத் தலைப்பு ஒன்றே.
- Stage37 Native தனி வாயில் தேவையில்லை: ஒப்பந்தம் இதை test-only என வரையறுக்கிறது.

## ஏற்றுக்கொள்ளல் சான்றுகள்

- Stage36 ஏற்றுக்கொள்ளப்பட்ட fixture மூலத்தைப் பயன்படுத்தியது; Stage36 run `48391446621`, artifact `16327653195`.
- Fixture archive SHA-256: `7498de78de3e4f9113ee6882c6a7909f0f1ee6f338093e9fd713df2c8236c378`.
- `discovery18_years.csv` SHA-256: `0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba`.
- Source Git locks: `21/21`.
- PostgreSQL SQL சோதனை வெளியேற்றக் குறியீடு: `0`.
- தொடர்ச்சியான ஆண்டு-நடை மற்றும் interval oracle ஒப்பீடு: `8/8`.
- பழைய 365 நாள் jump guess-இன் வேறுபாடு: `5/8`; இது பழைய வழியின் எதிர்பார்க்கப்பட்ட வேறுபாடு, production தோல்வி அல்ல.
- தவறான/ஆதரிக்கப்படாத உள்ளீடுகள்: `12/12` NULL ஆகத் திரும்பின.
- தனித்த Python interval audit: `PASS`, 8 வழக்குகள்; legacy வேறுபாடுகள் `5/8`.
- முந்தைய production function வரையறைகள் மாற்றமின்றி இருந்தன; புதிய production function எதுவும் சேர்க்கப்படவில்லை.
- `sql/` production கோப்புகள் மாற்றப்படவில்லை. Stage37 commit-இன் மாற்றங்கள் contract, test/audit fixtures, workflow மற்றும் stage பதிவு மட்டுமே.

## Artifact சரிபார்ப்பு

- Artifact ID: `16457533449`.
- ZIP அளவு: `7,318` bytes.
- ZIP SHA-256: `50daf291c5be009f65abf9fcee303f1298ccb168ea84d5bcf327e16b4e03677a`.
- ZIP CRC: `17/17`.
- உள் SHA-256 manifest: `16/16`; manifest-இல் உள்ள ஒவ்வொரு கோப்பின் hash-மும் மீண்டும் கணக்கிட்டு பொருந்தியது.
- ZIP-இல் மொத்தம் 17 entries; 16 manifest entries மற்றும் manifest கோப்பு.

## செயல்திறன் குறிப்பு

எட்டு finite boundary அழைப்புகளில் அதிகபட்சம் `119.178231` வினாடிகள் எடுத்தது; ஒவ்வொரு அழைப்பிற்குமான statement timeout `120` வினாடிகள். மீதமுள்ள headroom `0.821769` வினாடிகள் மட்டுமே. முடிவு PASS என்றாலும், இந்த நேர வரம்பு மிகவும் இறுக்கமானது; Stage37 முடிவை மாற்றாமல், அடுத்தடுத்த செயல்திறன் மதிப்பீட்டில் இதை அபாயமாகக் கணக்கிட வேண்டும்.

## அதே push-இல் தானாகத் தொடங்கிய துணை workflows

- Canonical Names Lock run `48650816989`: `completed / success`.
- Stage01 Native run `48650817053`: `completed / success`; இது Stage01 சான்று மட்டுமே, Stage37 Native என்று கணக்கிடப்படவில்லை.
- Stage19 PATCH09 run `48650817035`, Stage20 DISCOVERY10 run `48650817165`, Stage21 PATCH10 run `48650817098`: மூன்றும் தோல்வியடைந்தன. ஒவ்வொன்றின் log-லும் Docker container தொடக்கக் கட்டத்தில் exit `1`; candidate நிலை `SKIPPED_CONTAINER_NOT_CREATED`; SQL சோதனை வாயில்கள் இயங்கவில்லை. Docker stderr-இல் துல்லிய காரணம் பதிவு செய்யப்படாததால் அதற்கு மேல் காரணம் ஊகிக்கப்படவில்லை.
- இந்த மூன்று துணை workflow தோல்விகளும் Stage37 contract-இன் வாயில்கள் அல்ல; அவற்றை Stage37 SQL தோல்வியாகக் கணக்கிடவில்லை. அவை தனித்த CI சுற்றுச்சூழல் குறிப்பு.

## எல்லை மற்றும் அடுத்த கட்டம்

Stage37/PATCH18 ஏற்றுக்கொள்ளப்பட்டது. Production SQL, `main`, protected branch, merge, reset, release அல்லது tag எதுவும் மாற்றப்படவில்லை.

அடுத்த கட்டம் Stage38/DISCOVERY19: `gate_index_at_or_before`-இன் ஆண்டு எல்லைத் தொடர்ச்சி மற்றும் NUMERIC special-value பாதுகாப்பைச் சோதிக்கும் தனிமைப்படுத்தப்பட்ட நியமன ஒப்பந்தம். Stage38 இன்னும் இயக்கப்படவில்லை; அதன் முடிவு அல்லது expected-RED முன்கூட்டியே அறிவிக்கப்படவில்லை.