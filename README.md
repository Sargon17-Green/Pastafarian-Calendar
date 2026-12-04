# מגילת העיתים — Dart + עברית

A dependency-free Dart library and command-line tool for bidirectional
proleptic Gregorian and Pastafarian date conversion, with Hebrew canonical
names. It uses integer arithmetic, has no runtime package dependencies, and
does not use `DateTime`, time zones, or network access in the conversion path.

> **Publication status:** version [0.1.0](https://pub.dev/packages/pastafari_calendar_dart_hebrew/versions/0.1.0) was published to pub.dev on 2026-12-04.
> CI runs `dart pub publish --dry-run`; it does not upload packages. The published
> source commit and registry archive digest are recorded below.

## התקנה

הוסיפו ל־`pubspec.yaml`:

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

להתקנה גלובלית ולהרצה:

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

גרסה `0.1.0` פורסמה בפועל ב־4 בדצמבר 2026:

- [החבילה ב־pub.dev](https://pub.dev/packages/pastafari_calendar_dart_hebrew/versions/0.1.0).
- [commit המקור שפורסם](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/110d2ad4dccd5b4925314f2c99091d74ba398db1): `110d2ad4dccd5b4925314f2c99091d74ba398db1`.
- SHA256 של ארכיון המאגר: `89f02269a1c41fbe558ffa73485710a1d0867b8a08353f445fd24304b1f859a8`.
- ראיות קבלה: [CI 47046803108](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47046803108); הרצת הפרסום V004 הסתיימה ב־exit 0 ובאימות גיבוב הארכיון מול המאגר בסביבת Windows. בדיקת צרכן נקייה לאחר הפרסום (CONSUMER_V001, 4 בדצמבר 2026) התקבלה: גרסה `0.1.0` הותקנה ישירות מ־pub.dev בסביבת Windows מבודדת; התאמת התלות וגיבוב הארכיון, Dart Analyzer ושתי המרות הלוך ושוב עברו בהצלחה (`EXIT=0`). SHA256 של לוג הבדיקה: `bf2d5d0729813f9c7f44b9d3ecc70b7f6d7cf503d545d7d78d9db166cb33926e`.

עדכון זה הוא תיעודי בלבד ואינו משנה את המקור של גרסה `0.1.0` שכבר פורסמה. לא נוצרו tag או GitHub Release, ולא בוצע מיזוג ל־`main`.
