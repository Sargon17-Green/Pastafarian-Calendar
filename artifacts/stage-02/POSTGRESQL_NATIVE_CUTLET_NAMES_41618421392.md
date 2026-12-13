# SQL+தமிழ் — கட்டம் 2, பகுதி 19 · PostgreSQL இயக்கத்தின் ஏற்பு

2026-11-03. பகுதி 19 மட்டும் ஏற்கப்பட்டது. முழுக் கட்டமோ முழுத் தேதியோ ஏற்கப்படவில்லை.

## சோதித்த மூலம்

- `Sargon17-Green/Pastafarian-Calendar` · `SQL+தமிழ்`
- அசல் அறிக்கைக்கு முந்தைய HEAD மற்றும் சோதித்த SHA `e216dde0b80c0a85607af97413039ccf2316d811`.
- [இயக்கம் 41618421392](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392) முதல் முயற்சி. உருவான நேரம் 2026-11-03T10:20:19Z. முடிந்த நேரம் 2026-11-03T10:28:26Z.
- 10/10 பணிகளும் வெற்றி. ஒவ்வொரு காப்பகத்திலும் `versions.txt` மூலம் அதே SHA மற்றும் PostgreSQL 17.11 (Debian 17.11-1.pgdg13+2) சரிபார்க்கப்பட்டன. கைமுறை மறுஇயக்கம் இல்லை.

## சோதனைகள்

- `sql/test/120_stage02_cutlet_names_native.sql` இல் 42/42 பெயரிட்ட வரிகளும் உண்மை. `native_42_of_42=1`. தனித்த Python சுயசோதனையில் 28 n/k இணைகள், 16064 வெளிப்படை வரிசைமாற்றங்கள், 122 உறைந்த வழக்குகள்.
- முதன்மைத் தனிமை 4/4. `isolation_4_of_4=1`.
- தனி நியமப் பெயர்வெளியுடன் முழு அணிகளின் ஒப்பீடு 8/8. `k6a,k6b,k7a,k7b,k12a,k12b,k17a,k17b` ஒவ்வொன்றிலும் அசல் `differential.txt` இலிருந்து `differential_1_of_1=1` மற்றும் `actual={...} expected={...}` வாசிக்கப்பட்டன. எட்டு அணிகளும் முழுமையாகப் பொருந்தின.
- மொத்தம் 42+4+8=54/54. சோதனை எல்லைக்கு வெளியே பொதுவான சரித்தன்மை நிரூபிக்கப்படவில்லை.

## அசல் காப்பகங்கள்

GitHub இலிருந்து பத்து ZIP கோப்புகளையும் பதிவிறக்கி அசல் பைட்டுகளில் கணக்கிட்ட SHA256 ஐ GitHub `digest` மற்றும் அந்தந்தப் பதிவேற்றப் பதிவுடன் ஒப்பிட்டனர். `ZipFile.testzip()` மூலம் CRC சரிபார்த்தனர். பிரித்தெடுத்த உரையிலிருந்து எண்ணிக்கைகளை உறுதிசெய்தனர்.

| பணி | காப்பகம் | ZIP பைட்டுகள் | SHA256 | சோதனைகள் | CRC |
| --- | --- | ---: | --- | --- | --- |
| native | [13223025695](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13223025695) | 2152 | `c8f441b35a5b5e0c001fb37d5c463af9d8c749ad7d3cddeffb82774f70d3d5b4` | 42/42 | PASS |
| isolation | [13222850627](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222850627) | 777 | `876a053064a8d1bc06951947d591e78c1517a36b9e644314f51ff0d2ed724606` | 4/4 | PASS |
| diff/k6a | [13222139146](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222139146) | 1835 | `64793ed5047cfe1a991bd54dbaa3ed2201a7b213aba41228337a05e26678fe8d` | 1/1 | PASS |
| diff/k6b | [13223076578](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13223076578) | 1840 | `c84b0edd139548ac092010df88db1ed45f52153722494919fb81ab689111968c` | 1/1 | PASS |
| diff/k7a | [13222277747](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222277747) | 1839 | `b3751a86147d99374e980a6aab74f75f2b2f5f6745a2f688b1df4a7a35590287` | 1/1 | PASS |
| diff/k7b | [13223081641](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13223081641) | 1847 | `cb6f2ba914fceeb9c02398812c62df7a34a749ef2426b11477e7c32a312bff1f` | 1/1 | PASS |
| diff/k12a | [13222128772](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222128772) | 1858 | `77d286bb1a17f75a4427ee3df77b0e211012b7cbe40883870e188f82414682e2` | 1/1 | PASS |
| diff/k12b | [13222592024](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222592024) | 1860 | `ba057b444efd69942aa03e8a39b943a576d43285259ba8ebe1c71a0ed375ae59` | 1/1 | PASS |
| diff/k17a | [13222552932](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222552932) | 1866 | `e54430453b486d60fb20706b399754263090d1c4c0c7ea77e859c99b2ad74591` | 1/1 | PASS |
| diff/k17b | [13222906447](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41618421392/artifacts/13222906447) | 1867 | `729f936a4a32924b96f866fbe1df543c00f3401c0cf46e440f2e9f0862605f74` | 1/1 | PASS |

## உருவாக்கிய SQL இன் SHA256

`goldens.sql` ஹாஷ் `79bba4de74a6388cfe99326fba3ab2a2f2c864694792a90da4685653a312aaec` என்பது `goldens-sha256.txt` உடன் பொருந்தியது. சுயசோதனையில் `pairs=28 permutations=16064 goldens=122` பதிவானது. கீழுள்ள ஒவ்வொரு `differential-case.sql` ஹாஷும் உரிய `differential-case-sha256.txt` உடன் பொருந்தியது.

- `k6a` `a47156e281a365848e2172cb95ccf514af6daf3ba6da4c610f4be48f46520e40`
- `k6b` `7726abfdae2018ac08dca5d1261ee69585a1d471046061c7300f1945bae61010`
- `k7a` `b5b24210c31ac1d0b6147a322fb6bb01811621e2676eb8e96029c4dd7acc6d13`
- `k7b` `3b688119ee3e6892b49b0904d063839af83300d66e9419182266d7f15dd3b0a5`
- `k12a` `1e88170cd550ff0722669fbfbcdf98c1b313aebc94f43e5f067c6160eac98da4`
- `k12b` `704c84c340eb295b57c2e18927121abd2c082baf68098a58062a26c4c7fb0f93`
- `k17a` `0dcbbe1596de3ac93cba3de75c70dec5016345e1f984b48f2aff67fce6c1f6be`
- `k17b` `55d2f6604186557740a31556381bd1498658fb92fbd72d63c9a1ea9991eda6f1`

## அப்போதைய முடிவு

`artifacts/stage-02/SLICE_19_CUTLET_NAMES_CONTRACT.md` படி 1..17 இல் மீளாத அடையாளங்களை அகரவரிசைத் தரத்தில் துல்லியமாகத் தேர்ந்தது. இயக்கம், தனிமை, வேறுபாடு, காப்பகங்கள், உருவாக்கிய SQL அனைத்தும் சரிபார்க்கப்பட்டதால் பகுதி 19 ஏற்கப்பட்டது. அடுத்த நியமச் செயற்கூறு `pastafari_sql_tamil_test.choose_month_count`. தனி பகுதி 20 ஒப்பந்தம் இதே அடைவில் உள்ளது. `main` மாற்றம், இணைப்பு, வெளியீடு, கைமுறை இரட்டை அனுப்பல் எதுவும் நடைபெறவில்லை.
