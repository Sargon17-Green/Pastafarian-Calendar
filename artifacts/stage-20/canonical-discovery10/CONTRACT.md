# Stage20 / DISCOVERY10 — חשיפת זיהום קערות in-place

## מעמד והיקף

Stage19 / PATCH09 התקבל GREEN: סדר הקערות ומפת alias של מיקום למזהה פיזי כבר תקינים. Stage20 אינו משנה אותם. הוא חושף את הבאג הבא: בחישת שש הקערות מעדכנת את אותו מערך B תוך כדי הלולאה, ולכן קריאות בעמדות מאוחרות רואות כתיבות מוקדמות.

זהו DISCOVERY בלבד. אין לבצע snapshot/pending ואין לתקן את הבאג. תיקון PATCH10 שמור ל־Stage21.

## חוזה הקלט

הפונקציה מקבלת:

- oldBowls: מערך numeric חד־ממדי, one-based, באורך 6 וללא NULL.
- drop: הטיפה הגלויה, מספר שלם בתחום 1 עד 2^127−1.
- i: אינדקס הבחישה, 1 עד 46.
- stones: וקטור בן חמש אבנים, one-based, בסדר WHEAT, BARLEY, SALT, BITTER, RED.
- order: תמורה תקינה בת שישה מזהי קערות, המתקבלת מ־PATCH08.
- pours: וקטור בן שש מזיגות מ־PATCH09; המקומות 4–6 הם אפס.

מיפוי האבנים לפי מקום הוא [WHEAT, BARLEY, SALT, BITTER, RED, WHEAT], כלומר אינדקסים [1,2,3,4,5,1].

## סמנטיקת ה־legacy שנחשפת

לכל position מ־1 עד 6:

- id = order[position]
- prev = order[wrap6(position−1)]
- next = order[wrap6(position+1)]
- s = B[id] + 2*B[prev] + 3*B[next] + pours[position] + drop + stones[i][stoneByPos[position]]
- מיד לאחר החישוב: B[id] = savePatch(s*s + 5*B[prev]*B[next] + i*position)

כל שלוש הקריאות B[id], B[prev], B[next] משתמשות במצב B הנוכחי. הכתיבה מתבצעת לפני מעבר ל־position הבא. לכן החל מ־position 2, קריאות שכנות עשויות לראות ערך שנכתב באותה בחישה.

אין ליצור עותק קריאה קפוא ואין לדחות כתיבות למערך pending. הפונקציה המועמדת מחזירה trace מלא של שש הקריאות, שש הכתיבות והמצב הסופי, כדי שניתן יהיה לאמת את הסדר ואת מצב הזיכרון בכל צעד.

## Oracle עצמאי

ה־oracle רץ רק ב־baseline_ref תחת pastafari_sql_tamil_test. הוא מממש בלולאת PL/pgSQL עצמאית שתי סימולציות:

1. legacy mutable: קריאה מהמערך המשתנה וכתיבה מיידית לאחר כל position.
2. frozen snapshot: כל הקריאות מהמערך ההתחלתי, כל הכתיבות ל־pending, והחזרת מצב לאחר שש הכתיבות.

ה־oracle אינו קורא לפונקציית Stage20 המועמדת. הוא משתמש ב־save_value הנורמטיבי שב־test schema. המועמד משתמש רק ב־production namespace.

## מערכי הבדיקה ושערי הקבלה

- כל 720 התמורות הסינתטיות של Stage18, עם אותו oldBowls, order ונתוני אבנים.
- 184 הטיפות האמיתיות הקפואות מארבעת מקרי Stage10 של אותו ענף.
- עבור כל 720 ו־184 הרשומות: order ו־pours של PATCH09 תואמים ל־oracle; ה־trace, שש הכתיבות והקערות הסופיות של Stage20 תואמים לסימולציית ה־legacy העצמאית.
- יש למדוד ולשמור את מספר הרשומות שבהן מצב ה־legacy הסופי שונה ממצב ה־frozen snapshot. אין לקבוע מראש מספר RED.
- יש למדוד את מספר ה־traces השונים ואת מיקום ההבדל הראשון.
- כל רגרסיות Stage01–19 נשארות פעילות ועוברות.
- בדיוק פונקציית SQL אחת נוספת ב־production namespace; היא IMMUTABLE ו־STRICT. כל ההגדרות הקודמות נשארות ללא שינוי.
- בדיקות קלט לא תקין, חזרתיות, גבולות מערכים, היעדר גישה מחוץ לתחום והיעדר אובייקטי PATCH10.
- אין שינוי בקובצי sql/production, אין main, merge, publication או release.

## גבול מפורש

ה־oracle רשאי להשתמש ב־snapshot/pending לצורך חישוב הייחוס בלבד. קוד המועמד של Stage20 חייב להישאר legacy in-place. אין להוסיף vaultOld, pending או commit deferred ל־production namespace; אלה שייכים ל־Stage21/PATCH10.
