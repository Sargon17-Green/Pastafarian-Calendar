# கட்டம் 16 — DISCOVERY08

## என்ன நினைத்தார்கள்

visible-drop மதிப்பு ஏற்கெனவே 0..719 வரம்பிலான permutation rank என்று legacy handler கருதியது.

## என்ன கண்டறியப்பட்டது

visible-drop என்பது SAVE மூலம் உருவான நேர்ம முழு எண். அது 1..719-இல் இருந்தாலும் legacy unrank ஒரு இடம் முன்னேறிய permutation-ஐத் தருகிறது; 720 அல்லது அதற்கு மேல் இருந்தால் rank வரம்புக்கு வெளியே சென்று NULL தருகிறது. நெறிமுறை வழி முதலில் 1..720 rank-ஐ modulo மூலம் உருவாக்கி, பின்னர் அதை zero-based rank ஆக மாற்ற வேண்டும்.

## இந்தக் கட்டத்தில் என்ன செய்யப்பட்டது

இரண்டு SQL IMMUTABLE STRICT function-கள் கொண்ட தனிமைப்படுத்தப்பட்ட legacy route சேர்க்கப்பட்டது. அது 720 செயற்கை rank-களிலும், நான்கு உறையவைக்கப்பட்ட வழக்குகளின் 184 visible-drop மதிப்புகளிலும் சுயாதீன oracle-க்கு எதிராகச் சோதிக்கப்படுகிறது.

## என்ன செய்யப்படவில்லை

Legacy பிழை திருத்தப்படவில்லை. PATCH08, production source, main, merge, reset அல்லது release எதுவும் செய்யப்படவில்லை. CI மற்றும் artifact ஆய்வு முடிந்தது; Stage16 expected-RED ஆக ஏற்றுக்கொள்ளப்பட்டது. Legacy பிழை அப்படியே வைக்கப்பட்டுள்ளது; அதன் திருத்தம் Stage17/PATCH08-இல் தனி adapter ஆகச் செய்யப்படும்.


## מקור מקרי הקלט האמיתיים

184 ערכי ה־visible-drop אינם נוצרים על ידי פונקציית DISCOVERY08. הם נקראים מטבלת discovery05_expected שנבנתה קודם לכן במסד הייחוס הנפרד, מתוך ארבעת זוגות הימים הקפואים ו־46 הטיפות לכל זוג. בדיקת Stage15 הקודמת מאמתת את מסלול ה־visible-drop מול הערכים הנורמטיביים ואת בקרת הייצור. כך oracle של Stage16 בודק רק את המרת ערך הטיפה לסדר הקערות, בלי מעגליות של candidate מול עצמו.


## Acceptance evidence

- Run 47435644947 / job 145401142119: completed/success on exact HEAD e0d03988af0378c83c044e302efbf34e18459cf4
- Artifact 15895319799, 73,102 bytes, SHA256 f59e1c1df04ac00cd0d21c6c8c0e474f0bbd748ad37f31ece3035ff229ce18a8
- ZIP CRC 37/37; artifact manifest 36/36; source inventory 133 entries; Stage16 Git blob locks 6/6
- Independent CSV audit: 720/720 synthetic, 184/184 frozen real, 6/6 edges
- Stage16 accepted as EXPECTED_RED; the legacy unrank primitive remains unchanged
