# Stage19 / PATCH09 — alias של מיקום לקערה פיזית

## מעמד והיקף

Stage18 / DISCOVERY09 התקבל כ־EXPECTED_RED. הוא הוכיח שה־order שמספק PATCH08 תקין, אך נתיב ה־legacy קורא פיזית את הקערות 1, 2 ו־3 במקום את הקערות שבמקומות 1, 2 ו־3 בתמורה.

PATCH09 מוסיף מפת alias מפורשת, בלי לשנות את פונקציית Stage18 ובלי לשנות קובצי production תחת \`sql/\`. אין כאן PATCH10, snapshot/pending, שינוי route ראשי, main, merge או release.

## חוזה קלט ופלט

הפונקציה הראשית מקבלת:
- \`oldBowls\`: מערך \`numeric[]\` חד־ממדי, one-based, באורך 6, ללא NULL.
- \`drop\`: מספר שלם בתחום 0 עד \(2^{127}-1\). אפס נשמר כגבול תאימות של PATCH08.
- \`i\`: מספר שלם 1 עד 46.

הסדר מתקבל רק מ־\`order_patch_from_value_patch08(drop)\`. מפת alias מלאה נוצרת כך:

\`alias[position] = order[position]\`, לכל position מ־1 עד 6.

קריאת קערה לפי מיקום legacy חייבת להיות:
\`oldBowls[alias[position]]\`.

שלוש המזיגות:
- \`SAVE(drop² + stone(i,WHEAT) × oldBowls[alias[1]] + 3i)\`
- \`SAVE(drop² + stone(i,BARLEY) × oldBowls[alias[2]] + 5i)\`
- \`SAVE(drop² + stone(i,SALT) × oldBowls[alias[3]] + 7i)\`

מקומות 4–6 מקבלים אפס. הפלט חושף בנפרד את \`order_ids\`, את מפת \`alias_ids\`, את שלושת מזהי הקריאה \`read_ids\` ואת וקטור שש המזיגות.

קלט לא תקין מחזיר NULL מפונקציות העזר או אפס שורות מהפונקציה הראשית; אין לבצע גישה מחוץ לתחום.

## Oracle עצמאי ושערי קבלה

ה־oracle רץ ב־\`baseline_ref\` תחת \`pastafari_sql_tamil_test\`, בנפרד מ־\`candidate_prod\`. נתוני 720 התמורות ו־184 הטיפות האמיתיות מגיעים מטבלאות Stage18 שכבר נבנו ב־reference. המועמד אינו קורא ל־test schema.

שערי GREEN:
1. 720/720 סדרים תואמים ל־oracle.
2. 720/720 מפות alias מלאות תואמות ל־order.
3. 720/720 שלושת מזהי הקריאה תואמים ל־\`position_ids\`.
4. 720/720 וקטורי המזיגה תואמים ל־\`normative_pours\`.
5. 184/184 אותם שערים על ארבעת מקרי Stage10 הקפואים.
6. כל שש עמדות alias נקראות נכון בכל 904 הרשומות: 5,424/5,424.
7. ה־Stage18 scar נשאר ללא שינוי: fixed reads ו־fixed pours נשמרים; ה־legacy נשאר שונה מהנורמטיבי ב־714/720 סינתטיות וב־184/184 אמיתיות.
8. תשע בדיקות גבול עצמאיות (0, 1, 720, 721, 1440, 1441, \(10^{30}\), \(M-1\), \(M\)) תואמות לסדר הנורמטיבי.
9. בדיקות קלט לא תקין, חזרתיות, הגדרת SQL IMMUTABLE STRICT, אי־שינוי כל ההגדרות הקודמות והיעדר PATCH10 עוברות.
10. כל רגרסיות Stage01–18 נשארות פעילות ועוברות.

## גבולות

נוספות בדיוק שלוש פונקציות SQL overlay: מתקין alias, קורא קערה לפי מיקום legacy, ומחשב pours מתוקנים. Stage18 נשמר. אין שינוי ב־\`sql/\`, אין אינטגרציה ל־production route, ואין מימוש של snapshot/pending של PATCH10.
