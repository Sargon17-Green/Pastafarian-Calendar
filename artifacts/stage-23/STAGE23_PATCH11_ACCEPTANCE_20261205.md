# Stage23 / PATCH11 — קבלת GREEN

**סטטוס:** ACCEPTED_GREEN  
**תאריך:** 2026-12-05  
**ענף:** SQL+தமிழ்  
**SHA שנבדק:** c4c477610bf46fdd464a3e23186e3f73aeff9205  
**הורה פונקציונלי:** 6efa32a2ca2037e40f48da7310634c2acff1ef11

## שערי הרצה
- CI: run 47566628315, job 145819747684, completed/success, checkout SHA זהה ל-SHA שנבדק.
- PostgreSQL/psql: גרסה 17.12.
- Reference exit 0; candidate exit 0.
- Stage01–22 regression gates עברו, לרבות Stage22 DISCOVERY11 accepted expected-RED.
- Stage01 Native על אותו SHA: run 47566628334, job 145819747394, completed/success. Artifact 15952002806, 1,389 bytes, SHA-256 21fd91bf858e8c499311034e6a6dc1255bf8a7fd8cae0dd9505f118733cd3eb3, CRC 3/3. תוצאות: 52/52 רגילות, 7/7 saved-sum, 3/3 בדיקות כבדות, 4/4 בידוד.
- Canonical Names Lock על אותו SHA: run 47566628372, job 145819747042, completed/success.

## תוצאת PATCH11
ארבעה מקרי קלט, 46 DROP ו-12 post-stirs בכל מקרה, 232 צעדים בסך הכול.
- Candidate מול oracle נורמטיבי עצמאי: 232/232 התאמות.
- ה-latch נלכד בסוף DROP46 בכל ארבעת המקרים.
- לפני הלכידה: 180/180 צעדים עם latch ריק.
- אחרי הלכידה: 52/52 צעדים עם latch קבוע.
- זיכרון הסדר הכללי המשיך להתעדכן והסתיים ב-STIR12 בכל ארבעת המקרים.
- במקרה foundation_equal: latch של DROP46 הוא [4,5,2,3,6,1]; הזיכרון הכללי לאחר STIR12 הוא [1,6,5,2,4,3].
- בדיקת Python עצמאית: PASS.
- פונקציות קודמות לא השתנו; נוספה פונקציית SQL אחת IMMUTABLE STRICT; קלטים לא תקינים וחזרתיות עברו; PATCH12 נשאר absent.

## שלמות הארטיפקטים והמקורות
- Artifact 15952436600, גודל 2,751,363 bytes.
- SHA-256: 386238b4520543b08e63abf37218cc52968c08e1ffa828e37ae8fc3407a3023b.
- ZIP CRC: 74/74; manifest פנימי: 73/73.
- Stage22 source locks: 6/6; Stage23 source locks: 7/7.
- source-sha256: 202 entries.
- כל 13 קובצי המקור של Stage22/23 אומתו מול Git blob SHA ב-HEAD.
- changed-paths של Stage23 כלל DEVELOPMENT_STAGE, דוח Stage22, שבעת קובצי Stage23 וה-workflow; לא נגע ב-sql/ production.

## הערת לוג לא מהותית
PostgreSQL פלט NOTICE על קיצור שם עמודת assertion ארוך למגבלת 63 תווים. שאילתת ה-assertion עצמה החזירה 1, תהליך candidate הסתיים ב-exit 0, וכל שערי Stage23 עברו. מדובר בתווית פלט בלבד, לא בשינוי predicate או בתוצאת בדיקה.

## הכרעה
Stage23 מתקבל כ-ACCEPTED_GREEN. לא בוצעו main/merge/release או פרסום. השלב הבא במסגרת התוכנית הוא Stage24 / DISCOVERY12. PATCH12 אינו ממומש בשלב הגילוי.
