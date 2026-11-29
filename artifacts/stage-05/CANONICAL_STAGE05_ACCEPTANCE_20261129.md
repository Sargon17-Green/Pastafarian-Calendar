# Stage05 — קבלה קנונית של PATCH02

PROJECT_ID=PC-BRANCH-SQL-TAMIL
STAGE=5
KIND=PATCH
PATCH=02
STATUS=ACCEPTED
TESTED_HEAD=f84964271709920faec61dc93cd05d9b4577c08b
BRANCH=SQL+தமிழ்
PARENT=ed40290e8d058c62beee0a0bb9487f63d12109c6

## זהות הרצת Native

- GitHub Actions run: 46300813882
- Job: 141465039706 — `isolated-patch`
- תוצאה: `completed / success`, attempt 1
- checkout מדויק: `f84964271709920faec61dc93cd05d9b4577c08b`, branch `SQL+தமிழ்`
- PostgreSQL ו-psql: 17.12
- `REFERENCE_EXIT=0`, `CANDIDATE_EXIT=0`
- משאבים: 2 CPU, זיכרון 2 GiB, ללא רשת; reference timeout 900s ו-statement timeout 600s; candidate timeout 90s ו-statement timeout 5s.

## התאמה לחוזה PATCH02

- `old_day_tag` נשאר ללא שינוי; `day_tag` מנתב אל `day_tag_patch`.
- `MATERIALIZED` CTE קורא ל-legacy פעם אחת ושומר את תוצאתו.
- עבור `day >= FOUNDATION (-15055671)` מתווסף 1.
- נשמר במפורש גם ה-guard ההיסטורי השני: כאשר `day = FOUNDATION` ו-`n <> 1`, מציבים `n = 1`.
- נוספה בדיקת מבנה סטטית `patch02_required_foundation_guard`; תוצאתה 1.
- NULL, ערכים לא תקינים וגבולות שבריים נשארו מכוסים.

## תוצאות Native ו-oracle

Reference DB נפרד:
- Stage01 ordinary: 52/52.
- saved-sum discriminator: 7/7.
- שלוש בדיקות heavy: PASS.
- independent oracle: 4/4, 12/12, 9/9.
- ארבעת גבולות PATCH02 ב-oracle הנורמטיבי העצמאי: 4/4.

Candidate DB:
- Stage03 PATCH01 GREEN: 12/12.
- DISCOVERY01 GREEN: 4/4.
- Stage04 DISCOVERY02 נשאר RED צפוי לפני טעינת PATCH02: חמש divergence וארבעה controls תקינים; שער `discovery02_expected_red_5_control_4` עבר.
- PATCH02: תשע בדיקות קיימות ועוד ארבע גבולות — 13/13 GREEN.
- invalid: 5/5; fractional foundation boundaries: 2/2.
- post-patch SAVE: 12/12.
- הגדרות legacy ו-SAVE שלא אמורות להשתנות: 4/4.
- route/scope, bootstrap, guard structure ו-production isolation: PASS; isolation 4/4.

## נעילות וארטיפקט

- 21 Git blob locks נבדקו בהצלחה: baseline 8, DISCOVERY01 3, PATCH01 3, DISCOVERY02 3, PATCH02 4.
- `source-sha256.txt` מכיל 21 רשומות. קובצי המקור עצמם אינם ארוזים ב-ZIP; בדיקת Git blob locks רצה בתוך ה-workflow.
- Stage05 artifact: ID 15325488279, 6,179 bytes.
- digest שהעלה GitHub וה-SHA-256 של ה-ZIP שהורד: `e8c2a8db1b0d5c74791de020b5856bea92df7e08be0acff98f116d7695ade732`.
- ZIP: 12/12 רשומות CRC תקינות; manifest פנימי: 11/11 התאמות.
- Stage01 Native נפרד: run 46300813894, job 141465039702, `completed / success`, checkout זהה; 52/52, saved-sum 7/7, heavy 3/3, isolation 4/4. Artifact 15325153855; ZIP SHA-256 `2366989720ebb6ec15fb6f96d43678d96a24a1e0c976b54f78494b54453dbbe5`, שלוש רשומות CRC תקינות.
- Names Lock: run 46300813865, job 141465039375, `completed / success`, checkout זהה.

## היסטוריה והיקף

הראיה החלופית של Stage02 נשארת מסומנת כשחזור מבודד מכוח הכרעות 2 ו-7; אין טענה שהיא ראיה היסטורית. ה-RED שנבדק כאן הוא שער Stage04 הצפוי, והוא נשמר לפני טעינת PATCH02.

לא שונו `sql/00–27`, ה-oracle הנורמטיבי או שלבים קודמים. לא בוצעו reset, main, merge או פרסום.

## הכרעה והמשך

Stage05 PATCH02 מתקבל. השלב הבא לפי המפרט הקנוני הוא Stage06 — DISCOVERY03 בלבד: לחשוף ולבדוק את legacy `oldDistance(c,t)=abs(dayTag(c)-dayTag(t))` מול המרחק הכרונולוגי `abs(t-c)`, להשאיר את התיקון לשלב PATCH03 הבא, ולשמר את כל הבדיקות הקודמות. Stage06 לא מומש במסגרת קבלת Stage05 זו.
