# מגילת העיתים — Dart + עברית

זהו קו־מימוש חדש ועצמאי שנבנה מאפס עבור Dart, כאשר עברית היא שפת המקור האנושית היחידה שלו.

הקו התחיל בשלד האתחול של שלב 1. מאז נוספו מסלול production להמרה קדימה והפוכה, מתאם לתאריכים גרגוריאניים, ממשק Dart ציבורי ו־CLI שמפיק JSON. המימוש אינו משתמש ב־DateTime, באזורי זמן, בחבילות חיצוניות או ברשת בזמן ההמרה. קוד מנוע ההמרה וה־CLI כתוב ב־Dart.

ה־API הציבורי הנוכחי הוא PastafariGregorianConverter. הוא מקבל תאריך חישוב קבוע c ותאריך מבוקש t, ומחזיר את חמשת הרכיבים המספריים של התאריך הפסטפארי יחד עם שמות המקור בעברית. ההמרה ההפוכה חייבת להשתמש באותו c.

## קטלוג השמות

הסדר הנורמטיבי נקבע אך ורק לפי `canonicalIndex`. מאחר ששפת המקור האנושית היא עברית, שמות בעלי משמעות נשמרים בעברית כמשמעותם במקור. שמות מקומות נשמרים בכתיב העברי של המקור. צירופי הקולות חסרי המשמעות "פַּלְגּוּרַשׁ" ו"כַּרְשׁוּמַב" נשמרים כצירופי קולות ואינם מקבלים משמעות מומצאת.

אין מיון לפי אלפבית, Unicode או locale. מחרוזת השם אינה משתתפת ב־rank, unrank, בחירה, cache או כל החלטה סמנטית אחרת.

## ממשק Dart הציבורי

~~~dart
import 'package:pastafari_calendar_dart_hebrew/pastafari_calendar.dart';

void main() {
  final calculationDate =
      GregorianCivilDate(BigInt.from(2026), 11, 28);
  final requestedDate =
      GregorianCivilDate(BigInt.from(2026), 11, 28);

  final converter = PastafariGregorianConverter();
  final pastafarianDate =
      converter.calculate(calculationDate, requestedDate);
  final restored =
      converter.toGregorian(calculationDate, pastafarianDate);

  if (restored.toSerialDay() != requestedDate.toSerialDay()) {
    throw StateError('Round-trip verification failed.');
  }

  print(pastafarianDate.yearNumber);
  print(pastafarianDate.cutletName);
  print(pastafarianDate.dayInCutlet);
  print(pastafarianDate.monthName);
  print(pastafarianDate.dayInMonth);
}
~~~

GregorianCivilDate משתמש במספור שנים אסטרונומי: שנה 0 היא 1 לפנה״ס. אין נרמול של שעות או תאריכים דרך DateTime.

## CLI והפצה

ה־CLI הציבורי נמצא ב־bin/pastafari_calendar_cli.dart ומחזיר אובייקט JSON אחד לכל פעולה.

עזרה:

~~~text
dart run bin/pastafari_calendar_cli.dart --help
~~~

המרה קדימה:

~~~text
dart run bin/pastafari_calendar_cli.dart forward --calculation-date=2026-11-28 --requested-date=2026-11-28
~~~

המרה הפוכה לדוגמת העוגן של 2026-11-28:

~~~text
dart run bin/pastafari_calendar_cli.dart inverse --calculation-date=2026-11-28 --year-number=5000 --cutlet-index=10 --day-in-cutlet=503 --month-index=20 --day-in-month=56
~~~

בפעולה הפוכה יש להעביר את חמשת הרכיבים המספריים שהוחזרו בפעולה קדימה, ולא לנחש או לשחזר אותם מתוך השמות. יש להשתמש באותו תאריך חישוב c בשתי הפעולות. האפשרות max-transitions מקבלת 0 עד 64; ברירת המחדל היא 64. חריגה מתקציב המעברים נדחית במפורש.

חבילת Windows x64 כוללת EXE עצמאי, שאינו דורש Dart SDK או חיבור לרשת בזמן ההמרה. חבילת המקור כוללת גם את קובצי בדיקות ה־Dart ואת oracle וה־fixtures הדרושים לבדיקות הכלולות; פרטים ב־docs/TESTING.md.

## בדיקות

בדיקות המקור מופעלות כקובצי Dart עצמאיים, ללא חבילת test חיצונית. יש להשתמש ב־Dart SDK 3.13.2 ולפעול לפי docs/TESTING.md. חלק מבדיקות ה־differential המשתמשות ב־oracle חיצוני נשארות ב־CI ואינן חלק מחבילת המקור הניידת, כדי שלא להוסיף לה תלות בשפה או runtime אחרים.

## מצב פרסום

pubspec.yaml מגדיר במכוון publish_to: none. החבילה נמסרת כרגע כ־CI artifact בענף העבודה; לא בוצעו פרסום ל־pub.dev, יצירת tag או GitHub Release. שינוי מדיניות הפרסום הוא החלטה נפרדת.

