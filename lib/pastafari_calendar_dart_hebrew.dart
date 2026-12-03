/// A dependency-free Dart API for the five-field Pastafarian calendar.
///
/// The library exposes the calendar model, its Hebrew canonical name catalog,
/// and a proleptic Gregorian adapter. Inverse conversion must use the same
/// calculation date that was used for the corresponding forward conversion.
library pastafari_calendar_dart_hebrew;

export 'src/monster_base.dart';
export 'src/monster_five_field_calendar.dart';
export 'src/source_language_catalog.dart';
export 'src/gregorian_converter.dart';
export 'src/monster_year_traversal.dart' show IncompleteMonsterYearTraversal;
