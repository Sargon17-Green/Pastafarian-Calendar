# Stage06 — DISCOVERY03-இன் canonical ஏற்றுக்கொள்ளல்

PROJECT_ID=PC-BRANCH-SQL-TAMIL
STAGE=6
KIND=DISCOVERY
PATCH=03
STATUS=ACCEPTED
EXPECTED_REPOSITORY_STATE=EXPECTED_RED
BRANCH=SQL+தமிழ்
BASE_ACCEPTED_HEAD=325b26b968ced4075ab50657ef78ff7c409c9031
INITIAL_COMMIT=4423a7fb8c887904dbf5774a33c8ff0210c72f5a
TESTED_HEAD=f9de331c1478e7cb4ada071a24623e6a728034dc
TESTED_PARENT=4423a7fb8c887904dbf5774a33c8ff0210c72f5a

## அடையாளமும் இறுதி Native இயக்கமும்

- Stage06 workflow run: 46309439140
- Job: 141492254863 — `isolated-discovery`
- நிலை: `completed / success`, attempt 1; எல்லா steps-மும் success.
- checkout: `f9de331c1478e7cb4ada071a24623e6a728034dc`; branch `SQL+தமிழ்`.
- PostgreSQL மற்றும் psql: 17.12.
- `REFERENCE_EXIT=0`, `CANDIDATE_EXIT=0`.
- வள வரம்புகள்: 2 CPU, 2 GiB, network disabled; reference timeout 900s / statement timeout 600s; candidate timeout 90s / statement timeout 5s.
- workflow ancestry, exact source locks, changed-path scope ஆகியவை வெற்றியடைந்தன; `SCOPE_CHECK=PASS`.

## ஒப்பந்தம் மற்றும் முடிவு

Legacy விதி:
`old_distance(c,t)=abs(day_tag(c)-day_tag(t))`

உண்மையான route:
`distance -> distance_legacy_handler -> old_distance -> day_tag`

- 12 தனித்த ஜோடிகள்: 9/12 chronological `abs(t-c)`-இலிருந்து வேறுபட்டன; 3/12 controls சமமாக இருந்தன.
- `discovery03_expected_red_9_of_12_control_3=1`.
- NULL, fractional, NaN, +Infinity, -Infinity உள்ளடக்கிய invalid சோதனை: 7/7.
- முந்தைய ஆறு function definitions மாற்றமின்றி: 6/6.
- route/scope சோதனை வெற்றி; மூன்று புதிய functions-மும் SQL மொழியில் உள்ளன.
- handler SQL `MATERIALIZED CTE` மூலம் legacy மதிப்பை ஒருமுறை கணக்கிடுகிறது; PATCH03 chronological fallback அல்லது `+1` இங்கு இல்லை.

## முந்தைய regression-கள் மற்றும் தனி oracle

Reference DB:
- Stage01 ordinary: 52/52.
- saved-sum discriminator: 7/7.
- heavy normative checks: 3/3.
- independent oracle checks: 4/4, 12/12, 9/9, PATCH02 boundaries 4/4, DISCOVERY03 distance oracle 12/12.

Candidate DB:
- Stage03 PATCH01 GREEN: 12/12.
- DISCOVERY01 GREEN: 4/4.
- Stage04 DISCOVERY02 expected RED: 5 divergence, 4 controls.
- Stage05 PATCH02 GREEN: 9 existing + 4 boundary checks.
- DISCOVERY03 expected RED: 9 divergence, 3 controls.
- invalid 7/7; unchanged prior functions 6/6; route/scope PASS; production isolation 4/4.

## முதல் முயற்சியின் வெளிப்படையான பதிவு

- ஆரம்ப SHA: `4423a7fb8c887904dbf5774a33c8ff0210c72f5a`.
- Run 46308920078, Job 141490589576: `completed / failure`.
- `REFERENCE_EXIT=0`; candidate-இல் DISCOVERY03 expected-RED மற்றும் முந்தைய regression-கள் வெற்றி பெற்றன; production isolation மட்டும் தோல்வியடைந்தது.
- காரணம்: handler PL/pgSQL-ஆக இருந்தது; isolation contract அனைத்து production functions-க்கும் SQL மொழியை கட்டாயப்படுத்துகிறது.
- திருத்தம்: அடுத்த fast-forward commit-இல் handler SQL `MATERIALIZED CTE` ஆனது; isolation contract-ஐத் தெளிவாகச் சரிபார்க்கும் assertion சேர்க்கப்பட்டது. reset அல்லது force update இல்லை.
- ஆரம்ப artifact: ID 15327949793, 7,677 bytes; SHA-256 `1284a37c3e01825845cf166c6f0df0504aa2127a19f8ca439c9237345570c266`; ZIP CRC 15/15; internal manifest 14/14. தோல்வி artifact பாதுகாக்கப்பட்டது.

## இறுதி artifacts மற்றும் SHA சரிபார்ப்பு

- Stage06 artifact: ID 15329386689, 7,364 bytes.
- GitHub upload digest மற்றும் பதிவிறக்கிய ZIP SHA-256: `787de0b032f7c4759d2d202986b634ac991b096ca23e0cda596202dd9f1cab6c`.
- ZIP CRC 14/14; internal manifest 13/13; `source-sha256.txt` 25 பதிவுகள்; source Git blob locks 25/25.
- Stage01 Native தனி run: 46309439113, Job 141492255011, `completed / success`, அதே tested SHA; ordinary 52/52, saved-sum 7/7, heavy 3/3, isolation 4/4.
- Stage01 Native artifact: ID 15329635393, 1,393 bytes; ZIP SHA-256 `0a72337b08a2c40e9f2b1a7ba47f7d052b480c2d8f061fb460fdeac1ca8ede53`; CRC 3/3.
- Canonical Names Lock: run 46309439127, Job 141492254776, `completed / success`, அதே tested SHA.

## வரம்பும் அடுத்த கட்டமும்

`sql/00–27` மற்றும் normative oracle மாற்றப்படவில்லை. Stage07 PATCH03 இங்கு செயல்படுத்தப்படவில்லை. main, protected branch, merge, reset, release அல்லது tag எதுவும் செய்யப்படவில்லை.

Stage06 DISCOVERY03 ஏற்கப்படுகிறது. அடுத்தது Stage07 PATCH03: legacy தூரம் `abs(t-c)`-இலிருந்து வேறுபட்டால் chronological தூரத்தைப் பயன்படுத்தி, பின்னர் `distance=legacy+1`. இது NEXT மட்டுமே.
