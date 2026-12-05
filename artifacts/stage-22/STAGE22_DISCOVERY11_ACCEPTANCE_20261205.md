# Stage22 / DISCOVERY11 — קבלת Expected RED

**סטטוס:** ACCEPTED_EXPECTED_RED  
**תאריך:** 2026-12-05  
**ענף:** `SQL+தமிழ்`  
**SHA שנבדק:** `6efa32a2ca2037e40f48da7310634c2acff1ef11`  
**הורה:** `fb7d61ee67eed83047d60c660ad56b1a7c675692`

## שערי CI ו־Native

- CI: run `47560530012`, job `145800501462`, completed/success, checkout SHA זהה ל־SHA שנבדק.
- PostgreSQL/psql: גרסה 17.12.
- Reference exit 0; candidate exit 0.
- Stage01–21 regression gates עברו, לרבות Stage18 expected-RED, Stage19 PATCH09 GREEN, Stage20 expected-RED ו־Stage21 PATCH10 GREEN.
- Stage01 Native: run `47560529851`, job `145800500801`, completed/success על אותו SHA. תוצאות: 52/52 רגילות, 7/7 saved-sum, 3/3 בדיקות כבדות, 4/4 בידוד.
- Canonical Names Lock: run `47560529866`, job `145800500736`, completed/success על אותו SHA.

## תוצאת DISCOVERY11

ארבעה מקרים קפואים, 46 סבבי DROP ו־12 post-stirs בכל מקרה: 58 כתיבות לזיכרון סדר כללי, 232 צעדים בסך הכול.

- SQL candidate מול ה־normative SQL oracle: ‏232/232 צעדים מדויקים בכל ארבעת המקרים.
- Python integer/permutation audit עצמאי: ‏232/232 ב־expected וב־actual; ‏`DISCOVERY11_INDEPENDENT_PYTHON_AUDIT=PASS`.
- ב־`foundation_equal`, הזיכרון לאחר DROP46 הוא `[4,5,2,3,6,1]`; לאחר STIR12 הוא `[1,6,5,2,4,3]`. בשלוש העמדות הקבועות 1, 2 ו־6 נמדדו אפס התאמות מתוך שלוש — ה־RED הצפוי לפי החוזה.
- המקרים `before_after`, `after_before`, `modulus_gap` נשארו אבחוניים בלבד; לא הוחל עליהם שער RED נוסף.
- נשמרו כל הגדרות הפונקציות הקודמות; נוספו בדיוק שתי פונקציות SQL IMMUTABLE STRICT; בדיקות קלט לא תקין וחזרתיות עברו.
- Stage22 לא הוסיף latch ולא מימש PATCH12.

## שלמות הארטיפקטים והמקורות

- Artifact `15948849338`, גודל 2,648,017 בתים.
- SHA-256: `bd1d68d047059152c6b1250fd48033753bb5d53b9da0211dfed0ef16254fa455`, תואם ללוג ההעלאה ולמטא־נתוני GitHub וגם לארטיפקט שהורד.
- ZIP CRC: ‏70/70; מניפסט פנימי: ‏69/69.
- ששת Stage22 Git source locks אומתו מול ה־blob SHA של ששת הקבצים ב־HEAD: ‏6/6. בקובץ source-sha256 נרשמו 195 ערכים.
- Stage01 Native artifact `15950042332`: ‏1,387 בתים, SHA-256 `fcf55dbeb43b9a7b57a6d558ec8dff9054d575aa7b239843fe16005e0ad8ca11`, CRC ‏3/3.

## הכרעה

כל שערי Stage22 הייעודיים עברו. ה־RED שנמדד הוא תוצאה צפויה ומאומתת של שלב גילוי, לא כשל בדיקה. Stage22 מתקבל כ־`ACCEPTED_EXPECTED_RED`.

ה־NEXT המאושר במסגרת הענף: **Stage23 / PATCH11** — לשמור latch נפרד של סדר DROP46 לפני post-stirs, ולוודא ש־12 ה־post-stirs אינם כותבים אותו מחדש. אין לממש PATCH12, אין לשנות קובצי production תחת `sql/`, ואין לבצע main/merge/release.
