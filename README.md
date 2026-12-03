# מגילת העיתים — Dart + עברית

A dependency-free Dart library and command-line tool for bidirectional
proleptic Gregorian and Pastafarian date conversion, with Hebrew canonical
names. It uses integer arithmetic, has no runtime package dependencies, and
does not use `DateTime`, time zones, or network access in the conversion path.

> **Publication status:** this branch contains a pub.dev publication candidate.
> CI runs `dart pub publish --dry-run`; it never uploads the package. Actual
> publication, tagging, GitHub Release, and merging to `main` are separate
> actions and are not performed by this project workflow.

## התקנה

לאחר פרסום החבילה, הוסיפו ל־`pubspec.yaml`:

```yaml
dependencies:
  pastafari_calendar_dart_hebrew: ^0.1.0
```

## שימוש בספרייה

```dart
import 'package:pastafari_calendar_dart_hebrew/pastafari_calendar_dart_hebrew.dart';

void main() {
  final calculationDate = GregorianCivilDate(BigInt.from(2026), 11, 28);
  final requestedDate = GregorianCivilDate(BigInt.from(2026), 11, 28);
  final converter = PastafariGregorianConverter();

  final pastafarianDate = converter.calculate(
    calculationDate,
    requestedDate,
  );
  final restored = converter.toGregorian(
    calculationDate,
    pastafarianDate,
  );

  if (restored.toSerialDay() != requestedDate.toSerialDay()) {
    throw StateError('Round-trip verification failed.');
  }

  print(pastafarianDate.canonicalComponents);
  print(pastafarianDate.cutletName);
  print(pastafarianDate.monthName);
}
```

דוגמה מלאה הניתנת להרצה נמצאת ב־
`example/pastafari_calendar_example.dart`.

## חוזה ההמרה

- `GregorianCivilDate` מייצג תאריך גרגוריאני פרולפטי במספור שנים
  אסטרונומי: שנה 0 היא 1 לפנה״ס.
- תאריך החישוב `c` ותאריך היעד `t` הם שני קלטים נפרדים להמרה קדימה.
- בהמרה הפוכה יש להשתמש באותו תאריך חישוב `c` ששימש בהמרה קדימה.
- חמשת הרכיבים המספריים הם המקור הקנוני; שמות התצוגה בעברית נגזרים
  מהאינדקסים הקנוניים ואינם משמשים לחישוב או למיון.
- תקציב המעברים הוא מספר שלם בתחום 0–64, וברירת המחדל היא 64.
  חריגה מהתקציב נדחית במפורש; אין תוצאה חלקית או best-effort.
- אין שימוש ב־`DateTime`, באזורי זמן, בחבילות חיצוניות או ברשת במסלול
  ההמרה.

## ממשק שורת הפקודה

ה־CLI מחזיר אובייקט JSON אחד לכל פעולה. אפשר להריץ אותו מתוך המאגר:

```text
dart run bin/pastafari_calendar_cli.dart --help
dart run bin/pastafari_calendar_cli.dart forward --calculation-date=2026-11-28 --requested-date=2026-11-28
```

לאחר פרסום והתקנה גלובלית:

```text
dart pub global activate pastafari_calendar_dart_hebrew
pastafari-calendar --help
```

להמרה הפוכה מעבירים את חמשת הרכיבים המספריים שהוחזרו בהמרה קדימה,
ואת אותו תאריך חישוב. אין לשחזר רכיבים מתוך שמות התצוגה.

## בדיקות וקבלה

קובצי ה־QA, ה־fixtures, ה־oracles וכלי הפיתוח הפנימיים נשארים במאגר
ואינם נכללים בחבילת pub.dev. ה־CI של הענף מריץ את שערי הייצור, בונה
את ה־CLI, מריץ את הדוגמה הציבורית, מפיק תיעוד API ומבצע
`dart pub publish --dry-run`. תוצאת dry-run אינה פרסום.

## מצב הפרסום

הגרסה המוגדרת כרגע היא `0.1.0`, כמועמדת ראשונית שטרם פורסמה.
פרסום בפועל ל־pub.dev, יצירת tag או GitHub Release, ומיזוג ל־`main`
דורשים פעולות ואישור נפרדים.
