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
  final countResult = invoke(out, 'count', {'lengths': lengths});
  final count = BigInt.parse(countResult['count'] as String);
  final countCells = countResult['cells'] as int;
  require(count > BigInt.zero, 'positive independent count');
  require(countCells >= 0 && countCells < maxCells, 'count budget');
  final stream = reference.NormativeReference.askBowl(sauce, 4, 32);
  final rank = reference.NormativeReference.chooseRank(stream, count);
  require(rank >= BigInt.one && rank <= count, 'independent rank bounds');
  final expected = invoke(out, 'unrank', {
    'lengths': lengths,
    'rank': rank.toString(),
    'maxCells': maxCells - countCells,
  });
  final cells = countCells + (expected['cells'] as int);
  require(cells <= maxCells, 'aggregate cell budget');
  require(expected['count'] == count.toString(), 'independent recount');
  final word = (expected['word'] as List<dynamic>).cast<int>();
  // No production input has influenced the independent vector, count or rank.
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
  require(actual.weaveCount == count, 'exact independent count');
  require(actual.weaveChoice.modulus == count, 'exact seal modulus');
  require(actual.weaveChoice.result == rank, 'exact seal32 rank');
  require(actual.monthIds.length == word.length, 'word length');
  for (var i = 0; i < word.length; i++) {
    require(actual.monthIds[i] == word[i], 'lex token $i');
  }
  require(watch.elapsedMilliseconds <= 1000000, 'total elapsed budget');
  print('CANONICAL_WEAVE_DIFFERENTIAL_PASS checks=$checks '
      'months=$monthCount days=${word.length} cells=$cells '
      'elapsed_ms=${watch.elapsedMilliseconds}');
}
