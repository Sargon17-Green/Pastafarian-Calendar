# Pastafarian birthday dataset

A lossless projection of the existing birthday-event records, not a new calendar calculation. No names, identity records or personal information are included: keys are possible Gregorian dates of birth.

- Source birth-date range: 1813-11-26 to 2036-11-26 (inclusive).
- Calculation horizon: 213 years after birth, under the source leap-day policy (`march1`).
- Source generator metadata: program 1.0.0; Seer 0.2.5; schema 1.
- 81,451 birth dates, 1,520,294 event records.
- SQLite is the authoritative complete source, including 159,246 action-day rows.

## JSON lookup

Open `birthdays/YYYY.json` for the birth year, then read the array at the ISO Gregorian birth-date key in `birthdays` (for example, `2017-02-18` in `birthdays/2017.json`).

Each array entry follows the file's `fields` list:
`[date, flags, cutlet, cutlet_day, month, month_day]`.
The date is the Gregorian event date in ISO format. The other five values preserve the exact source integers: `events.flags` and `actions.cutlet`, `cutlet_day`, `month`, `month_day`. The flags are deliberately not reinterpreted here. Events are ordered by Gregorian date.

`birthdays/manifest.json` records the source SHA-256, metadata, counts and a SHA-256 for every annual file. The projection was read back and compared row by row to the original ordered SQLite join.

To regenerate in a new directory, run:
```sh
python export_birthdays.py /path/to/birthdays.sqlite /path/to/new-output-dir
```
The exporter refuses to overwrite existing files. Its SQLite source connection is immutable and read-only; use a closed, verified database with no outstanding WAL.

## עברית

התוצאות הן מיפוי של תאריכי לידה אפשריים לתאריכי ימי הולדת פסטפריים; אין כאן מרשם של אנשים. לשליפה, יש לפתוח את הקובץ לפי שנת הלידה ולחפש את מפתח התאריך הגריגוריאני המלא. המסד המקורי הוא מקור האמת; הייצוא השנתי מכיל את כל רשומות האירועים ואת שדות תאריך הפעולה המתאימים, ללא חישוב מחדש.

## Integrity and publication scope

`birthdays/birthdays.sqlite.zip` is a ZIP with the exact original `birthdays.sqlite` as its only member.

- SQLite SHA-256: `18e2c4735fe7115042a18634cc8f3b5bf2b0d40e6f21a4043eb29f7c525b358b`
- ZIP SHA-256: `c172ae2de75725013e1f92c531c4c075a7779c01af79dfe4374c641bd65b6066`

SQLite integrity and the complete export were verified. This establishes faithful publication of the original calculation, not an independent proof of the calculator's correctness. The finite horizon is not a claim that no birthdays exist outside it. Consumers must preserve provider/version provenance, and map canonical day boundaries deliberately when providing local-time reminders.
