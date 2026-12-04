# கட்டம் 16 / DISCOVERY08 — சோதனை ஒப்பந்தம்

## நோக்கம்

Stage15/PATCH07-இல் ஏற்றுக்கொள்ளப்பட்ட visible-drop மதிப்பை ஆறு கிண்ணங்களின் வரிசையாக மாற்றும் அடுத்த legacy பிழையைத் தனிமைப்படுத்த வேண்டும். இந்தக் கட்டம் பிழையை வெளிப்படுத்துகிறது; திருத்தாது. திருத்தம் Stage17/PATCH08-க்கு மட்டுமே உரியது.

## உள்ளீடு மற்றும் வெளியீடு

- உள்ளீடு: p_drop numeric — ஏற்றுக்கொள்ளப்பட்ட நெறிமுறை visible-drop மதிப்பு; அதன் செல்லுபடியான வரம்பு 1..(2^127-1).
- வெளியீடு: ஆறு தனித்த கிண்ண அடையாளங்களைக் கொண்ட integer[]; domain-க்கு வெளியே legacy unrank வழி NULL.
- Candidate வழி: legacy_bowl_order_from_drop_discovery08 → legacy_permutation_unrank0_discovery08.
- Legacy தவறு: SAVE மதிப்பை நேரடியாக zero-based rank ஆகக் கருதுகிறது; modulo 720 அல்லது one-based/zero-based மாற்றம் எதுவும் செய்யாது.

## சுயாதீன Oracle

Reference database-இல் உள்ள pastafari_sql_tamil_test.bowl_order_from_drop தான் நெறிமுறை oracle. அது regular_mod(p_drop-1,720)+1 மூலம் 1..720 rank-ஐத் தேர்ந்தெடுத்து, factoradic unranking செய்கிறது. Candidate database-க்கு oracle-இன் வெளியீட்டு CSV மட்டுமே செல்கிறது; candidate function oracle-ஐ அழைக்காது.

## அளவிடக்கூடிய שערים

1. செயற்கை rank corpus 1..720: 720/720 candidate முடிவுகள் legacy lane-ஐத் துல்லியமாகப் பொருந்த வேண்டும்; normative முடிவிலிருந்து 720/720 வேறுபட வேண்டும். 1..719 ஒரு இடம் முன்னேறிய permutation; 720 domain-க்கு வெளியே NULL.
2. நான்கு உறையவைக்கப்பட்ட Stage10 வழக்குகளின் 46 visible drops: 184/184 candidate முடிவுகள் legacy lane-ஐப் பொருந்தி, normative order-இலிருந்து வேறுபட வேண்டும். உள்ளீட்டு drop மதிப்புகள் முந்தைய oracle-இன் normative values-உடன் 184/184 பொருந்த வேண்டும்.
3. கூடுதல் எல்லை மதிப்புகள் 721, 1440, 1441, 10^30, M-1, M: 6/6 normative வரிசைகள் இருக்க வேண்டும்; legacy வரிசை 6/6 NULL ஆக இருக்க வேண்டும்.
4. Rank எல்லைகள் 0, 719, 720, 721, எதிர்மறை, fractional மற்றும் NULL உள்ளீடுகள் சரிபார்க்கப்பட வேண்டும்.
5. முந்தைய function definitions அனைத்தும் byte-for-byte மாறாமல் இருக்க வேண்டும்.
6. துல்லியமாக இரண்டு புதிய function-கள் மட்டுமே: இரண்டும் SQL, IMMUTABLE, STRICT.
7. Candidate route-இல் test schema, normative oracle, modulo normalizer அல்லது PATCH08 adapter இருக்கக்கூடாது.
8. Stage01–15 regression, Stage14 expected-RED preservation, Stage15 GREEN மற்றும் production isolation அனைத்தும் PASS ஆக வேண்டும்.

## வரம்பு

sql/00–sql/27, முந்தைய Stage01–15 artifacts, source history, main, protected branches அல்லது production route மாற்றப்படக்கூடாது. Stage16 expected-RED க்கு CI/Native evidence கிடைக்கும் வரை ஏற்றுக்கொள்ளப்பட்டதாகக் கருதக்கூடாது. Stage17/PATCH08 தொடங்கக்கூடாது.
