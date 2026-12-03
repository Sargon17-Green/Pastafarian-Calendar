import 'package:pastafari_calendar_dart_hebrew/pastafari_calendar_dart_hebrew.dart';

void main() {
  // The same calculation date must be supplied to both directions.
  final calculationDate = GregorianCivilDate(BigInt.from(2026), 11, 28);
  final requestedDate = GregorianCivilDate(BigInt.from(2026), 11, 28);
  final converter = PastafariGregorianConverter();

  final pastafarianDate = converter.calculate(
    calculationDate,
    requestedDate,
    maxTransitions: 0,
  );
  final restoredDate = converter.toGregorian(
    calculationDate,
    pastafarianDate,
    maxTransitions: 0,
  );

  if (restoredDate.toSerialDay() != requestedDate.toSerialDay()) {
    throw StateError('Forward/inverse round-trip failed.');
  }

  print('Five canonical components: ${pastafarianDate.canonicalComponents}');
  print('Hebrew cutlet: ${pastafarianDate.cutletName}');
  print('Hebrew month: ${pastafarianDate.monthName}');
  print(
    'Restored Gregorian date: '
    '${restoredDate.year}-${restoredDate.month}-${restoredDate.day}',
  );
}
