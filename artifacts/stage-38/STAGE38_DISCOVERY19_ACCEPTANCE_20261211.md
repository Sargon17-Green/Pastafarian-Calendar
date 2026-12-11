# கட்டம் 38 — DISCOVERY19 ஏற்றுக்கொள்ளல் பதிவு

## தீர்ப்பு

நிலை: **ACCEPTED_EXPECTED_RED**.

இந்த முடிவு Stage38-இன் தனிமைப்படுத்தப்பட்ட கண்டறிதல் ஒப்பந்தத்திற்குரியது. ஒன்பது non-finite உள்ளீடுகளும் உண்மையான நேரக்கட்டுப்பாட்டுத் தோல்வியை வெளிப்படுத்தின. இது PATCH19-ஐத் தொடங்குவதற்கான ஆதாரம்; production திருத்தம் Stage38-இல் செய்யப்படவில்லை.

## கிளை, Native ஓட்டம் மற்றும் மறுதணிக்கை

- கிளை: SQL+தமிழ்.
- Native சோதிக்கப்பட்ட SHA: 8ec64a9e12f61c6c4508c036dd37d6c9f0110e4f.
- Native run: 48742507769; job: 149837940782; முடிவு failure — probes முடிந்தன, முதல் Python audit மட்டும் reference-cache oracle பிழையால் தோல்வியடைந்தது.
- Native artifact ID: 16500625021; அளவு: 24,979 bytes.
- Native artifact SHA-256: 71678d38175659266fc6c8528f5f73f351e769f644292fff540ddbb245b4ea5a.
- Native ZIP CRC: 23/23; உள் manifest: 22/22.
- இறுதி adjudication SHA: f1e2d39a75af79f14fb778094f43a78f7024ec9b.
- இறுதி adjudication run: 48750558284; job: 149864953403; முடிவு completed/success.
- இறுதி artifact ID: 16501799250; அளவு: 32,450 bytes.
- இறுதி artifact SHA-256: eb1ff6a13714f50964f61033e50275fe0ff9dda1bcbe7711d08340fd91fa4d04.
- இறுதி ZIP CRC: 33/33; உள் manifest: 32/32.

## உறையவைக்கப்பட்ட fixture மற்றும் source

- Stage36 மூல run: 48391446621; artifact: 16327653195.
- Stage36 ZIP SHA-256: 7498de78de3e4f9113ee6882c6a7909f0f1ee6f338093e9fd713df2c8236c378.
- மூன்று உண்மையான ஆண்டுகளின் fixture SHA-256: 0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba.
- உண்மைப் பாதை fixture SHA-256: c551ec62821b873de78530c1dab3a2a955f7eeb04c0d202e154b99e934eb0fc3.
- Production source Git locks: 21/21; தனி normative reference lock: 1/1.
- PostgreSQL: 17.12; Docker சூழல்: --network none, 2 CPU, 2 GiB RAM.
- Non-finite probes ஒவ்வொன்றும் statement_timeout=2000ms மற்றும் 5 வினாடி வெளிப்புற watchdog உடன் இயக்கப்பட்டன.

## அளவிடப்பட்ட முடிவுகள்

| சோதனை | முடிவு |
|---|---:|
| Finite boundary targets | 12/12 |
| Independent reference gate-day receipts | 12/12 |
| Finite mismatches | 0 |
| Shared year boundaries | 2/2 |
| Non-finite probes | 9/9 நேரக்கட்டுப்பாட்டுத் தோல்வி |
| NULL / fractional controls | 6/6 NULL |

ஒன்பது நேரக்கட்டுப்பாட்டுத் தோல்விகளும் STATEMENT_TIMEOUT; எந்த probe-உம் non-NULL மதிப்பைத் திருப்பவில்லை. அளவிடப்பட்ட நேரம் 2067.055–2069.953 ms. ஒவ்வொரு function-க்கும் NaN, Infinity, -Infinity தனித்தனியாகச் சோதிக்கப்பட்டன.

ஆறு controls அனைத்தும் NULL ஆகத் திரும்பின; அளவிடப்பட்ட நேரம் 66.819–68.959 ms.

## Reference oracle திருத்தம்

முதல் Native audit, gate_cache அட்டவணையை முழுமையான index-to-day அட்டவணையாகக் கருதியது. அது seed வரிசைகளை மட்டுமே கொண்டதால், இலக்குக்குப் பிந்தைய அடுத்த gate நாள் அங்கு இருக்க வேண்டிய அவசியமில்லை. இதனால் சில reference_next_gate_day மதிப்புகள் இல்லை. இது production finite முடிவின் mismatch அல்ல.

இறுதி adjudication, தனிமைப்படுத்தப்பட்ட reference schema-இல் gate_index_at_or_before(target) வழங்கிய index-க்கு gate_day(index) மற்றும் gate_day(index+1) ஆகியவற்றை நேரடியாகக் கணக்கிட்டது. முடிவு:

- Reference receipts: 12/12.
- Reference failures: 0.
- Production/reference index மற்றும் இரு gate-day மதிப்புகளின் mismatches: 0.
- இரண்டு shared boundaries-இன் தொடர்ச்சி: PASS.
- Reference schema தனிமைப்படுத்தல்: PASS.

மறுதணிக்கை workflow-இல் இடைநிலைத் திருத்தங்களும் செய்யப்பட்டன: தவறான audit blob pin, multiline CSV-ஐ physical line count மூலம் எண்ணியமை, மற்றும் gate_day-க்கு தவறான bigint signature. இவை workflow சோதனைப் பிழைகள்; production முடிவுகளாகக் கணக்கிடப்படவில்லை. இறுதி run-இல் அனைத்து adjudication படிகளும் வெற்றி பெற்றன.

## எல்லை, நேர்மை மற்றும் அடுத்த கட்டம்

sql/ production மூலங்களில் Stage38 காலத்தில் எந்த மாற்றமும் செய்யப்படவில்லை. Native probes அனைத்தும் SELECT அழைப்புகள். ஆரம்ப Native audit தோல்வியால் production-functions-after.sql snapshot உருவாகவில்லை; ஆகவே runtime before/after snapshot PASS எனக் கூறப்படவில்லை. இருப்பினும் Stage38 tested SHA முதல் adjudication SHA வரை production SQL source diff இல்லை; source locks அனைத்தும் பொருந்தின.

main, protected branch, merge, reset, release அல்லது tag எதுவும் மாற்றப்படவில்லை. ஒன்பது நேரக்கட்டுப்பாட்டுத் தோல்விகள் உறுதிப்படுத்தப்பட்டதால், அடுத்த கட்டம் Stage39 / PATCH19: gate_index_at_or_before recursive walk தொடங்குவதற்கு முன் NUMERIC special values-ஐ நிராகரித்தல்.