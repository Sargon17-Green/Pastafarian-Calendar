# கட்டம் 39 — PATCH19 ஏற்றுக்கொள்ளல் பதிவு

## தீர்ப்பு

நிலை: **ACCEPTED_GREEN**.

PATCH19, NUMERIC-இன் NaN, Infinity, -Infinity உள்ளீடுகளை recursive gate walk தொடங்குவதற்கு முன்பே நிராகரிக்கிறது. finite integer உள்ளீடுகளின் நடத்தை மாறவில்லை.

## மாற்றம் மற்றும் எல்லை

மாற்றப்பட்ட ஒரே production கோப்பு: sql/14_stage02_gate_day_selector.sql.

gate_index_at_or_before-இன் base CTE-யில் foundation வாசிப்புக்கு முன் கீழ்கண்ட guard சேர்க்கப்பட்டது:

~~~sql
WHERE p_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
  AND p_day=trunc(p_day)
~~~

gate_index_at_or_after மற்றும் exact_gate_index ஆகியவை கீழ் selector-இன் NULL முடிவை மேலே பரப்புகின்றன. வேறு production SQL கோப்புகள் மாற்றப்படவில்லை.

## சோதிக்கப்பட்ட revision மற்றும் CI

- Tested commit: c979b50f3b903dad5ef00a2c05035f5cedc17adf.
- PATCH19 workflow run: 48754294654; job: 149877646327; முடிவு: completed/success.
- அதே commit-இல் Canonical Names Lock மற்றும் Stage1 Native workflow-களும் completed/success.
- Stage38 accepted artifact: ID 16501799250; SHA-256 eb1ff6a13714f50964f61033e50275fe0ff9dda1bcbe7711d08340fd91fa4d04.
- PostgreSQL 17.12; Docker network none; 2 CPU; 2 GiB RAM.

## அளவிடப்பட்ட முடிவுகள்

| சோதனை | முடிவு |
|---|---:|
| Finite boundary targets | 12/12 |
| Production/reference mismatches | 0 |
| Independent reference interval oracle | PASS |
| Shared boundaries | 2/2 |
| NaN / Infinity / -Infinity probes | 9/9 NULL |
| Non-finite timeouts | 0 |
| NULL / fractional controls | 6/6 NULL |
| Static special-value guard | PASS |
| Production function snapshots | byte-for-byte ஒரே மாதிரி |
| Production/reference schema isolation | PASS |
| Production source Git locks | 21/21 |
| Normative reference lock | 1/1 |

Finite production query-களின் அதிகபட்ச நேரம் 77,172.393 ms; reference அதிகபட்சம் 12,622.724 ms. Non-finite probes அதிகபட்சம் 88.096 ms; controls அதிகபட்சம் 88.639 ms. எல்லா finite query-களும் 120,000 ms வரம்பிற்குள் முடிந்தன; எல்லா non-finite மற்றும் control query-களும் 2,000 ms வரம்பிற்குள் முடிந்தன.

## Artifact மற்றும் சான்றுகள்

- Artifact ID: 16507445478.
- அளவு: 17,751 bytes.
- ZIP SHA-256: 9c59c17e520dba0688113deff100f6f73bb6b713ab35442a4d068922ce57cb02.
- ZIP CRC: 24/24; உள்ளக SHA-256 manifest: 23/23.
- Download செய்யப்பட்ட ZIP-இன் SHA-256 API digest-உடன் பொருந்தியது; unzip integrity மற்றும் manifest சரிபார்ப்புகள் அனைத்தும் PASS.
- Audit: PATCH19_CLASSIFICATION=ACCEPTED_GREEN.

## இடைநிலை workflow திருத்தங்கள்

இரண்டு ஆரம்ப workflow ஓட்டங்கள் சோதனை முடிவுகளை உருவாக்குவதற்கு முன் harness பிழைகளால் தோல்வியடைந்தன. Run 48753755213-இல் source-git-locks கோப்பை அதே கோப்பகத்திற்கே நகலெடுக்கும் தவறான கட்டளை நீக்கப்பட்டது. Run 48753919735-இல் Stage38 adjudication SHA தவறான artifact கோப்பில் தேடப்பட்டதால், சரிபார்ப்பு acceptance-summary.txt-க்கு மாற்றப்பட்டது. இவை production SQL அல்லது சோதனை முடிவுகளின் தோல்விகள் அல்ல. திருத்தங்களுக்குப் பின் Run 48754294654 முழுமையாக வெற்றி பெற்றது.

## எல்லை மற்றும் அடுத்த கட்டம்

main, protected branch, merge, reset, release அல்லது tag எதுவும் மாற்றப்படவில்லை. PATCH19 ஏற்றுக்கொள்ளப்பட்டதால் அடுத்த கட்டம் Stage40 / DISCOVERY20: gate_index_at_or_after மற்றும் exact_gate_index ஆகியவற்றின் finite boundary semantics-ஐ சுயாதீன reference oracle-உடன் சோதித்தல்.
