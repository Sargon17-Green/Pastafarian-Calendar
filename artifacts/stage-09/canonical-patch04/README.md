# நிலை 9 — PATCH04: sequential கற்கள்

முந்தைய நிலை 8 DISCOVERY04-இல் உள்ள `mutate_stones_wrong` மற்றும் `stone_legacy_handler` மாற்றப்படக்கூடாது.

இந்தத் துல்லியமான PATCH04 நடைமுறை:
1. உள்ளீட்டு ஐந்து கற்களையும் `old` snapshot-ஆக நகலெடு.
2. `stone_legacy_handler`-ஐ தனி clone மீது உண்மையாக அழை; கிடைக்கும் `garbage`-ஐப் பெறு.
3. அந்த legacy அழைப்பை நீக்காதே; அதன் ஐந்து முடிவுகளையும் `old` snapshot-ஐ மட்டுமே வாசிக்கும் சூத்திரங்களால் முழுவதும் மீளெழுது.
4. 46 நிலை builder-ஐ `stone_patch` வழியாகச் செலுத்து.

எதிர்பார்க்கப்படும் சரிபார்ப்பு:
- 46 நிலைகள்; 230 துல்லிய முழு எண் புலங்கள்.
- PATCH04 வெளியீடு independent normative fixture-உடன் 230/230 பொருந்த வேண்டும்.
- பழைய legacy handler தனியாக 230/230 பழைய fixture-உடன் பொருந்தி, 45/46 வரிசை மற்றும் 224/230 புல வேறுபாட்டைத் தொடர்ந்து காட்ட வேண்டும்.
- பழைய function definitions மாற்றப்படக்கூடாது; builder மாற்றம் மட்டும் அனுமதிக்கப்பட்டது; `stone_patch` ஒன்றே புதிய production function.
- clone மீது legacy அழைப்பு, snapshot-இல் இருந்து ஐந்து overwrite-கள், repeatability, production isolation அனைத்தும் சோதிக்கப்பட வேண்டும்.

PostgreSQL 17.12; network-isolated container; 2 CPU / 2 GiB; bounded statement, process மற்றும் job timeouts. Stage10/DISCOVERY05 இங்கு சேர்க்கப்படவில்லை. முடிவுகள் ஏற்கப்படுவதற்கு completed logs மற்றும் அசல் ZIP hash/CRC/manifest சரிபார்ப்பு அவசியம்.
