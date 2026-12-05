# Stage24 / DISCOVERY12 — קבלת EXPECTED-RED

**סטטוס:** ACCEPTED_EXPECTED_RED  
**תאריך:** 2026-12-05  
**ענף:** SQL+தமிழ்  
**SHA שנבדק:** 69d3cfc57f6fa98da63ba97404da1a011f248735  
**Stage23 prerequisite:** ACCEPTED_GREEN, tested SHA c4c477610bf46fdd464a3e23186e3f73aeff9205

## שערי הרצה
- CI: run 47568250460, job 145824875968, completed/success, checkout SHA זהה ל-SHA שנבדק.
- PostgreSQL/psql: 17.12; reference exit 0; candidate exit 0.
- Stage01–23 regression gates עברו, כולל Stage23 PATCH11 GREEN.
- Stage01 Native על אותו SHA: run 47568250300, job 145824875322, completed/success. Artifact 15952353651, 1,393 bytes, SHA-256 57d54b5df827e100cb81e1ac28fa27b717dfaeedde18fcfbf42ccfe3d5bb54c6, CRC 3/3. תוצאות: 52/52 רגילות, 7/7 saved-sum, 3/3 בדיקות כבדות, 4/4 בידוד.
- Canonical Names Lock על אותו SHA: run 47568250347, job 145824875489, completed/success.

## תוצאת DISCOVERY12
- ארבעה latches של Stage23, שישה queried IDs לכל latch: 24/24 זוגות ייחודיים.
- ה-oracle העצמאי איתר את queried_id בתוך ה-latch וחישב את היורש המעגלי.
- מודל ה-legacy fixed-name שנבדק: 1→2→3→4→5→6→1.
- תוצאה: 5/24 התאמות ו-19/24 אי-התאמות צפויות.
- לפי מקרה: foundation_equal ‏3/3; before_after ‏1/5; after_before ‏1/5; modulus_gap ‏0/6 (matches/mismatches).
- Candidate output תאם למודל ה-legacy והחזיר את ה-latch כהקשר בכל 24 השאילתות.
- פונקציות קודמות לא השתנו; נוספו שתי פונקציות SQL IMMUTABLE STRICT; בדיקות קצוות, חזרתיות והיעדר PATCH12 עברו.
- בדיקת Python עצמאית: PASS.

## הסתייגות לגבי ה-legacy
המסמך המקורי מציין את oldNextBowlFixedName(id), אך אינו כולל את גוף הפונקציה. לא נמצא מימוש כזה בקובצי ה-SQL production שנבדקו בענף. לכן מחזור 1→2→3→4→5→6→1 הוא הנחת חוזה מפורשת של ה-discovery overlay, לא שחזור מוכח של גוף היסטורי. קבלת Stage24 תקפה לתוצאה תחת הנחה זו בלבד; אם יימצא מימוש legacy מוסמך עם מיפוי אחר, יש לעדכן את ה-discovery.

## שלמות הארטיפקטים והמקורות
- Artifact 15952144451, גודל 2,753,423 bytes.
- SHA-256: 2e7d0162d4b26b00374c72beb5e558b87d5b5f3050284ae7340ac78dfcfacc47.
- ZIP CRC: 78/78; manifest פנימי: 77/77.
- Stage22 source locks: 6/6; Stage23: 7/7; Stage24: 7/7.
- source-sha256: 209 entries.
- changed-paths כלל רק DEVELOPMENT_STAGE, דוח Stage23, שבעת קובצי Stage24 וה-workflow; לא נגע ב-sql/ production.
- Acceptance summary אישר Stage18–23 regression gates ו-Stage24 expected-RED.

## הכרעה
Stage24 מתקבל כ-ACCEPTED_EXPECTED_RED תחת ההנחה המוצהרת. PATCH12 עדיין לא מומש במסגרת Stage24. השלב הבא הוא Stage25/PATCH12: בחירת היורש המעגלי מתוך latch ה-DROP46. לא בוצעו main/merge/release או פרסום.
