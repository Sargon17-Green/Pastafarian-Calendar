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
  Map<String, Object> input, {
  String oracleScript = 'qa/weave_rank_factor_oracle.cjs',
}) {
  final file = File('${out.path}/$phase-input.json');
  file.writeAsStringSync(jsonEncode(input));
  final result = Process.runSync('node', [
    '--max-old-space-size=512',
    oracleScript,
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

  // Cross-check the optimized independent rank oracle against the full
  // reverse-word DP and brute-force lex order on bounded domains.
  final selfTest = Process.runSync('node', [
    '--max-old-space-size=512',
    'qa/weave_rank_factor_oracle.cjs',
    '--self-test',
  ]);
  File('${out.path}/rank-oracle-self-test-stderr.log').writeAsStringSync(
    selfTest.stderr.toString(),
  );
  File('${out.path}/rank-oracle-self-test-output.json').writeAsStringSync(
    selfTest.stdout.toString(),
  );
  require(
    selfTest.exitCode == 0,
    'independent rank oracle self-test: ${selfTest.stderr}',
  );
  final selfTestData =
      jsonDecode(selfTest.stdout as String) as Map<String, dynamic>;
  require(selfTestData['self_test'] == 'PASS', 'rank oracle self-test marker');
  require(selfTestData['vectors'] == 46, 'rank oracle exhaustive vectors');
  require(selfTestData['words'] == 1594, 'rank oracle exhaustive words');
  require(selfTestData['ranks'] == 1594, 'rank oracle exhaustive ranks');
  final selfTestCells = selfTestData['cells'] as int;
  require(
    selfTestCells >= 0 && selfTestCells < maxCells,
    'rank oracle self-test cell budget',
  );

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

  // The canonical total is first recomputed by the original full reverse-word
  // DP. The fast oracle then independently ranks the production candidate;
  // the two totals must match before the normative rank is accepted.
  final fullCount = invoke(
    out,
    'full-count',
    {
      'lengths': lengths,
      'maxCells': maxCells - selfTestCells,
    },
    oracleScript: 'qa/weave_reverse_oracle.cjs',
  );
  final count = BigInt.parse(fullCount['count'] as String);
  final fullCountCells = fullCount['cells'] as int;
  require(count > BigInt.zero, 'positive full-DP count');
  require(
    fullCountCells >= 0 && selfTestCells + fullCountCells < maxCells,
    'full-DP count cell budget',
  );

  // Rank identity is an exact lexicographic proof: the independent oracle
  // validates the candidate word and sums every smaller legal child block.
  // Equality with the independent normative rank identifies the unique word
  // at that rank, without materializing it through expensive unranking.
  final ranked = invoke(out, 'rank', {
    'lengths': lengths,
    'word': actual.monthIds,
    'maxCells': maxCells - selfTestCells - fullCountCells,
  });
  final fastCount = BigInt.parse(ranked['count'] as String);
  final independentRank = BigInt.parse(ranked['rank'] as String);
  final rankCells = ranked['cells'] as int;
  final cells = selfTestCells + fullCountCells + rankCells;
  require(fastCount == count, 'fast/full independent count equality');
  require(
    rankCells >= 0 && cells <= maxCells,
    'aggregate oracle cell budget',
  );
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
      'months=$monthCount days=${actual.monthIds.length} '
      'cells=$cells selftest_cells=$selfTestCells '
      'full_count_cells=$fullCountCells rank_cells=$rankCells '
      'elapsed_ms=${watch.elapsedMilliseconds} lex_identity=true');
}
