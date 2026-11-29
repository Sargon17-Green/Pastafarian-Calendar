import 'dart:convert';
import 'dart:io';

import '../lib/src/monster_month_lengths.dart';
import '../lib/src/monster_month_weave_planner.dart';
import '../lib/src/monster_year_selection.dart';
import '../lib/src/monster_year_traversal.dart';
import '../test_support/normative_reference.dart' as reference;

const maxCells = 50000000;
var checks = 0;

void require(bool condition, String label) {
  checks++;
  if (!condition) {
    throw StateError(label);
  }
}

Map<String, dynamic> invoke(
  Directory out,
  String phase,
  Map<String, Object> input,
) {
  final file = File('${out.path}/$phase-input.json');
  file.writeAsStringSync(jsonEncode(input));
  final result = Process.runSync('node', [
    '--max-old-space-size=512',
    'qa/weave_reverse_oracle.cjs',
    file.path,
  ]);
  File('${out.path}/$phase-stderr.log').writeAsStringSync(
    result.stderr.toString(),
  );
  File('${out.path}/$phase-output.json').writeAsStringSync(
    result.stdout.toString(),
  );
  require(result.exitCode == 0, 'oracle $phase: ${result.stderr}');
  return jsonDecode(result.stdout as String) as Map<String, dynamic>;
}

void main(List<String> args) {
  final watch = Stopwatch()..start();
  require(args.length == 1, 'evidence directory required');
  final out = Directory(args.single)..createSync(recursive: true);
  final c = reference.NormativeReference.foundationDay;
  final oracle = reference.NormativeReference();
  final expectedYear = oracle.year5000(c);
  final sauce = reference.NormativeReference.sauce(
    c,
    expectedYear.openGateDay + BigInt.one,
  );
  final monthCount = oracle.chooseMonthCount(sauce, expectedYear);
  final lengths = oracle
      .chooseMonthLengths(sauce, expectedYear, monthCount)
      .map((value) => value.toInt())
      .toList();
  require(lengths.length == monthCount, 'normative month count');
  require(lengths.every((n) => n >= 4 && n <= 123), 'normative bounds');
  require(
    BigInt.from(lengths.fold(0, (sum, n) => sum + n)) ==
        expectedYear.closeGateDay - expectedYear.openGateDay,
    'normative sum',
  );
  final stream = reference.NormativeReference.askBowl(sauce, 4, 32);

  // The candidate word is the only production-derived oracle input. The
  // independent total and normative expected rank are derived separately.
  final year = MonsterTraversedYear.from5000(
    MonsterYear5000Selector().select(c),
  );
  final candidate = year.candidate;
  require(year.yearNumber == expectedYear.number, 'year number');
  require(candidate.openOrdinal == expectedYear.openGateIndex, 'open index');
  require(candidate.closeOrdinal == expectedYear.closeGateIndex, 'close index');
  require(candidate.openGate == expectedYear.openGateDay, 'open day');
  require(candidate.closeGate == expectedYear.closeGateDay, 'close day');
  final actualLengths = const MonsterMonthLengthPlanner().plan(c, year);
  require(actualLengths.lengths.join(',') == lengths.join(','), 'lengths');
  final actual = const MonsterMonthWeavePlanner().plan(
    c,
    year,
    actualLengths,
  );
  File('${out.path}/production.json').writeAsStringSync(
    jsonEncode({
      'lengths': actualLengths.lengths,
      'count': actual.weaveCount.toString(),
      'rank': actual.weaveChoice.result.toString(),
      'word': actual.monthIds,
    }),
  );

  // Rank identity is an exact lexicographic proof: the independent reverse
  // oracle validates the candidate word and sums every smaller legal child
  // block. Equality with the independent normative rank identifies the unique
  // word at that rank, without materializing it through expensive unranking.
  final ranked = invoke(out, 'rank', {
    'lengths': lengths,
    'word': actual.monthIds,
    'maxCells': maxCells,
  });
  final count = BigInt.parse(ranked['count'] as String);
  final independentRank = BigInt.parse(ranked['rank'] as String);
  final cells = ranked['cells'] as int;
  require(count > BigInt.zero, 'positive independent count');
  require(cells >= 0 && cells <= maxCells, 'aggregate cell budget');
  final expectedRank = reference.NormativeReference.chooseRank(stream, count);
  require(
    expectedRank >= BigInt.one && expectedRank <= count,
    'independent rank bounds',
  );
  require(actual.weaveCount == count, 'exact independent count');
  require(
    actual.weaveChoice.modulus == count,
    'exact independent seal modulus',
  );
  require(actual.weaveChoice.result == expectedRank, 'exact seal32 rank');
  require(
    independentRank == expectedRank,
    'exact independent lexicographic rank',
  );
  require(watch.elapsedMilliseconds <= 1000000, 'total elapsed budget');
  print('CANONICAL_WEAVE_DIFFERENTIAL_PASS checks=$checks '
      'months=$monthCount days=${actual.monthIds.length} cells=$cells '
      'elapsed_ms=${watch.elapsedMilliseconds} lex_identity=true');
}
