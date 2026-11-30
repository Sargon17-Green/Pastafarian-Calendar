# בדיקות וחבילת המקור

הבדיקות הניידות נכתבו ב־Dart בלבד, כקובצי הרצה עצמאיים תחת bin. אין תלות בחבילת test או בחבילות runtime חיצוניות. חבילת המקור כוללת את קובצי הבדיקה, test_support/normative_reference.dart, את fixtures/stage1_expected.json, את מחולל ה־fixtures ואת דוגמת הצרכן החיצוני.

## סביבת בדיקה

- Dart SDK 3.13.2.
- אין חבילות חיצוניות ב־pubspec.yaml.
- תאריך חישוב c חייב להישאר זהה בין בדיקה קדימה לבדיקה הפוכה.
- בדיקות ארוכות מוגבלות בזמן ב־CI; אין להסיק PASS מתהליך שלא הסתיים.

~~~text
dart pub get
dart format --output=none --set-exit-if-changed .
dart analyze
~~~

## בדיקות שלב 1

~~~text
dart run bin/stage1_tests.dart
~~~

הבדיקה כוללת קבועי יסוד, SAVE, מנייני יום ועבודה, תמורות, rejection קדימה ואחורה, בחירה, שלמות אינדקסים קנוניים, בידוד MonsterContext וחסימת ה־stub ההיסטורי. היא קוראת את fixtures/stage1_expected.json.

## בדיקות Stage 2

יש להריץ כל קובץ בנפרד:

~~~text
dart run bin/stage2_discovery01.dart
dart run bin/stage2_discovery13_weave_count_tests.dart
dart run bin/stage2_discovery17_coverage_tests.dart
dart run bin/stage2_production01_tests.dart
dart run bin/stage2_production02_tests.dart
dart run bin/stage2_production03_tests.dart
dart run bin/stage2_production04_tests.dart
dart run bin/stage2_production05_tests.dart
dart run bin/stage2_production06_tests.dart
dart run bin/stage2_production07_tests.dart
dart run bin/stage2_production08_tests.dart
dart run bin/stage2_production09_selection_tests.dart
dart run bin/stage2_production09_tests.dart
dart run bin/stage2_production10_year_walk_tests.dart
dart run bin/stage2_production11_meatball_tests.dart
dart run bin/stage2_production12_month_lengths_tests.dart
dart run bin/stage2_production14_weave_tests.dart
dart run bin/stage2_production15_month_names_tests.dart
dart run bin/stage2_production16_date_tests.dart
~~~

## בדיקות Production readiness

~~~text
dart run bin/production_absolute_anchor_tests.dart
dart run bin/production_gregorian_tests.dart
dart run bin/production_inverse_fixed_c_tests.dart
dart run bin/production_inverse_previous_tests.dart
dart run bin/production_streaming_q_tests.dart --modern
dart run bin/production_weave_interior_tests.dart
dart run bin/stage3_public_api_tests.dart
dart run bin/stage4_package_consumer_tests.dart
~~~

חלק מהבדיקות האלה כבדות. ב־CI הן רצות תחת timeout מפורש ונדרשות להפיק את סמני ה־PASS שלהן. קבלת בדיקה מחייבת run ו־job שהסתיימו בהצלחה, SHA מדויק, לוג וראיה מתאימה; queued או in_progress אינם PASS.

## צרכן חיצוני

דוגמת הצרכן נמצאת ב־integration/dart_hebrew_consumer. היא משתמשת ב־path dependency למאגר ומוודאת שה־API הציבורי נצרך מחבילה נפרדת. מתוך תיקיית הדוגמה:

~~~text
dart pub get
dart run bin/main.dart
~~~

## Fixtures וגבולות החבילה

ליצירה מחדש של fixture של שלב 1:

~~~text
dart run tool/generate_stage1_fixtures.dart
~~~

יש לבדוק את השינוי ב־fixtures לפני שמקבלים אותו; אין לייצר מחדש fixtures רק כדי להשתיק בדיקה.

חבילת המקור הניידת כוללת את בדיקות ה־Dart העצמאיות ואת ה־oracle וה־fixtures הדרושים להן. היא אינה כוללת את production_weave_canonical_tests.dart ואת production_weave_modern_tests.dart, משום שמנהלי הבדיקות האלה מפעילים oracle חיצוני ב־Node, ואינה כוללת את stage7_weave_hotpath_profile.dart, המשתמש ב־sha256sum. בדיקות אלה וכלי הפרופיילינג נשארים ב־CI; לא הוספנו runtime או פקודות משפה אחרת לחבילת המקור.
