# Stage 28 — DISCOVERY14: מסלול הבחירה הרחבה הישן

## סמכות וחוזה

החוזה נשען על הפרומפט המקורי:
- שורות 770–786: טלאי 14 והמעבר בין בחירה קצרה לבחירה רחבה.
- שורה 983: מיפוי שלב 28 ל־DISCOVERY14 ושלב 29 ל־PATCH14.
- שורות 1015–1032: כללי DISCOVERY — הוספת legacy שגוי, חיבור למסלול בפועל, regression חדש והפרדה מהתיקון.
- שורות 2230–2250: oracle נורמטיבי לבחירה רחבה.

השלב הזה מוסיף מסלול היסטורי מבודד מעל `Patch12LatchedSuccessor` ו־`Discovery13BiasedSelector`. הוא אינו משנה את `Patch13UnbiasedSelector` ואינו מוסיף עדיין את `wideDetour` של PATCH14.

## התנהגות DISCOVERY14

ה־dispatcher:
- כאשר (1 \le N \le M), מעביר ל־`patch13Pick` ללא שינוי.
- כאשר (N>M), מעביר למסלול ה־legacy הרחב.
- הפגם ההיסטורי במסלול הרחב: הוא עדיין מעביר את (N) אל `patch13Pick`, שהחוזה שלו מוגבל ל־(N\le M). לכן הוא נעצר ב־`Invalid small selector input`.

ה־guard נשאר במקומו בכוונה. אין לתקן אותו בשלב DISCOVERY.

## חוזה ה־oracle הרחב

(M=2^{127}-1), (N=M+1). לכן מספר הספרות המינימלי הוא (k=2), המרחב הוא (S=M^2), וסף הקבלה:

[
L=\left\lfloor\frac{M^2}{M+1}\right\rfloor(M+1)=M^2-1.
]

לזרם עם `first=x` ו־`step=d`:

[
answerAt(j)=1+((x-1+d j)\bmod M)
]

[
wide_0=1+(answerAt(0)-1)+(answerAt(1)-1)M.
]

אם (wide_0>L), מזיזים את המספר הרחב עצמו ב־(\pm1) במחזור (1..M^2); אין מייצרים ספרות חדשות אחרי rejection. ה־oracle ממומש בנפרד ב־Python ואינו מיובא לקוד Chapel.

## Corpus ושערי בדיקה

- 36 זרמים טבעיים אמיתיים: שש קבוצות תאריכים × שש קערות, דרך `makePatch12Context` ו־`discovery13Ask`.
- עבור (N=M+1), oracle עצמאי מנבא 15 תוצאות (M+1) בכיוון החיובי ו־21 תוצאות 2 בכיוון השלילי. בכל 36 הזרמים `wide0` בתוך תחום הקבלה; אין rejection טבעי.
- מסלול DISCOVERY14 חייב להיכשל בכל 36 ניסיונות wide, עם exit 1 והסיבה היחידה `Invalid small selector input`.
- 36 בקרות short על אותם זרמים עם (N=10), כולל accepted/rejected/selected מדויקים.
- מקרי גבול מכוונים ב־Python סביב (M^2): (1,2,L-1,L,M^2), בשני הכיוונים. אלה בדיקות oracle חשבוניות בלבד; אין לטעון שה־Native מימש wide selection.
- Regression מלא של Stage1–27, Chapel 2.10.0, source locks, compile עד 240 שניות, Native aggregate עד 120 שניות, VM עד 4 GiB ושני threads.
- Artifact עם source receipt, compiler, compile/native/differential logs, runner exit, SHA-256 manifest ו־ZIP CRC.

## גבולות

Stage28 הוא `CLOSED_EXPECTED_RED` רק לאחר שה־CI המדויק הושלם וכל השערים עברו. אין PATCH14 לפני הקבלה. אין Stage6 claim, שינוי production, main, merge או release.
