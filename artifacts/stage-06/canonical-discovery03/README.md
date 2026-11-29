# கண்டறிதல் 03 — tags இடையிலான legacy distance

PROJECT_ID=PC-BRANCH-SQL-TAMIL
Parent=325b26b968ced4075ab50657ef78ff7c409c9031
STAGE=6
KIND=DISCOVERY
PATCH=03
EXPECTED_REPOSITORY_STATE=EXPECTED_RED

## ஒப்பந்தம்

Legacy விதி:
`old_distance(c,t)=abs(day_tag(c)-day_tag(t))`

உண்மையான route:
`distance -> distance_legacy_handler -> old_distance -> day_tag`

`day_tag` என்பது Stage05-இல் ஏற்கப்பட்ட PATCH02 வழி. DISCOVERY03 அந்த வெளியீடுகளை மாற்றாது; tag-களின் இடைவெளியை நேரத்தின் உண்மையான இடைவெளி எனத் தவறாகக் கருதும் legacy விதியை மட்டுமே சேர்க்கிறது. SQL handler ஒரு MATERIALIZED CTE மூலம் legacy மதிப்பை ஒருமுறை கணக்கிட்டு NULL-ஐப் பாதுகாக்கிறது. PATCH03 இன் chronological fallback அல்லது `+1` இங்கு இல்லை.

## அளவிடத்தக்க சோதனை

- 12 தனித்த integer ஜோடிகள்: foundation-க்கு முன், பின், foundation-ஐக் கடக்கும் ஜோடிகள், சமநாள், எதிர்திசை, மேலும் (10^{30}) அளவிலான துல்லியமான numeric எல்லைகள்.
- candidate output: `abs(day_tag(c)-day_tag(t))`.
- தனி `baseline_ref` தரவுத்தளத்தில் உள்ள normative `pastafari_sql_tamil_test.day_count` oracle மூலம் tag மதிப்புகள் சுயாதீனமாகச் சரிபார்க்கப்படுகின்றன.
- chronological ஒப்பீடு: `abs(t-c)`; எதிர்பார்ப்பு 9/12 divergence மற்றும் 3/12 controls.
- NULL, fractional, NaN, +Infinity, -Infinity ஆகியவற்றை உள்ளடக்கிய 7 invalid உள்ளீடுகள் NULL ஆகவே இருக்க வேண்டும்.
- Stage01, DISCOVERY01, PATCH01, DISCOVERY02, PATCH02 regressions அனைத்தும் GREEN; புதிய divergence மட்டும் EXPECTED_RED.
- முந்தைய ஆறு function definitions மாற்றமின்றி இருக்க வேண்டும்; மூன்று புதிய production functions SQL மொழியில் மட்டுமே இருக்க வேண்டும்; production isolation தொடர வேண்டும்.

PostgreSQL 17.12; 2 CPU / 2 GiB; network disabled; reference 900s / 600s statement timeout; candidate 90s / 5s statement timeout. Original `sql/00–27` மற்றும் normative oracle மாற்றப்படவில்லை. Stage07 PATCH03 தனி கட்டமாகவே இருக்கும்.
