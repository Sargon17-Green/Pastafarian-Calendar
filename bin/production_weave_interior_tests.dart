import '../lib/src/monster_month_lengths.dart';
import '../lib/src/monster_month_weave_counter.dart';
import '../lib/src/monster_month_weave_planner.dart';
import '../lib/src/monster_work_counts.dart';
import '../lib/src/monster_year_selection.dart';
import '../lib/src/monster_year_traversal.dart';
import '../test_support/normative_reference.dart' as reference;

var checks = 0;

void require(bool condition, String label) {
  checks++;
  if (!condition) {
    throw StateError(label);
  }
}

// For two labels, the first and last tokens are forced. The interior
// is an unrestricted binary multiset; count its subsets directly.
BigInt choose(int n, int k) {
  var result = BigInt.one;
  for (var i = 1; i <= k; i++) {
    result = result * BigInt.from(n - i + 1) ~/ BigInt.from(i);
  }
  return result;
}

BigInt pairCount(int a, int b) => choose(a + b - 2, a - 1);

List<int> pairWord(int a, int b, int id, BigInt rank) {
  var x = a - 1;
  var y = b - 1;
  var count = pairCount(a, b);
  final word = <int>[id];
  while (x + y > 0) {
    final firstBlock = count * BigInt.from(x) ~/ BigInt.from(x + y);
    if (rank <= firstBlock) {
      word.add(id);
      count = firstBlock;
      x--;
    } else {
      rank -= firstBlock;
      word.add(id + 1);
      count -= firstBlock;
      y--;
    }
  }
  require(rank == BigInt.one, 'binary residual rank');
  word.add(id + 1);
  return word;
}

// A singleton of ID j forces every earlier color to finish before it
// and every later color to start after it. Thus the domain is a
// Cartesian product of independent two-color blocks.
BigInt productCount(List<int> lengths) {
  var total = BigInt.one;
  for (var i = 0; i < lengths.length; i += 3) {
    total *= pairCount(lengths[i], lengths[i + 1]);
    if (i + 2 < lengths.length) {
      require(lengths[i + 2] == 1, 'singleton separator');
    }
  }
  return total;
}

List<int> productWord(List<int> lengths, BigInt rank) {
  var tail = productCount(lengths);
  final result = <int>[];
  for (var i = 0; i < lengths.length; i += 3) {
    tail ~/= pairCount(lengths[i], lengths[i + 1]);
    final digit = (rank - BigInt.one) ~/ tail + BigInt.one;
    rank = (rank - BigInt.one) % tail + BigInt.one;
    result.addAll(pairWord(lengths[i], lengths[i + 1], i + 1, digit));
    if (i + 2 < lengths.length) {
      result.add(i + 3);
    }
  }
  require(rank == BigInt.one, 'product residual rank');
  return result;
}

void fullCase(List<int> lengths, int divisor) {
  final total = productCount(lengths);
  require(
    MonsterMonthWeaveCounter.countWholeWeaves(lengths) == total,
    'independent full count',
  );
  final rank = total ~/ BigInt.from(divisor);
  require(rank > BigInt.one && rank < total, 'strict interior rank');
  final expected = productWord(lengths, rank);
  final actual = MonsterMonthWeavePlanner.unrankFull(lengths, rank);
  require(actual.length == 5778, 'full length');
  require(actual.length == expected.length, 'oracle length');
  for (var i = 0; i < expected.length; i++) {
    require(actual[i] == expected[i], 'exact lex token at $i');
  }
  print('WEAVE_INTERIOR months=${lengths.length} days=${actual.length} '
      'count=$total rank=$rank divisor=$divisor');
}

void canonicalSeal() {
  final c = MonsterWorkCounter.foundationDay;
  final year = MonsterTraversedYear.from5000(
    MonsterYear5000Selector().select(c),
  );
  final lengths = const MonsterMonthLengthPlanner().plan(c, year);
  final oracle = reference.NormativeReference();
  final candidate = year.candidate;
  final conditionedYear = reference.Year(
    number: year.yearNumber,
    openGateIndex: candidate.openOrdinal,
    closeGateIndex: candidate.closeOrdinal,
    openGateDay: candidate.openGate,
    closeGateDay: candidate.closeGate,
  );
  final sauce = reference.NormativeReference.sauce(
    c,
    candidate.openGate + BigInt.one,
  );
  final monthCount = oracle.chooseMonthCount(sauce, conditionedYear);
  final expectedLengths = oracle.chooseMonthLengths(
    sauce,
    conditionedYear,
    monthCount,
  );
  require(
    lengths.lengths.join(',') == expectedLengths.join(','),
    'independent conditioned month lengths',
  );
  final actual = const MonsterMonthWeavePlanner().plan(c, year, lengths);
  final stream = reference.NormativeReference.askBowl(sauce, 4, 32);
  // Conditional on the production modulus, not an independent count
  // for an arbitrary canonical vector.
  final rank = reference.NormativeReference.chooseRank(
    stream,
    actual.weaveCount,
  );
  require(actual.weaveChoice.modulus == actual.weaveCount, 'seal modulus');
  require(actual.weaveChoice.result == rank, 'independent seal32 rank');
  print('WEAVE_SEAL32_CONDITIONED count=${actual.weaveCount} rank=$rank');
}

void main() {
  final watch = Stopwatch()..start();
  fullCase(<int>[2889, 2889], 2);
  fullCase(<int>[2889, 2889], 3);
  final lengths = <int>[
    for (var i = 0; i < 16; i++) ...<int>[
      i == 0 ? 183 : 180,
      180,
      if (i != 15) 1,
    ],
  ];
  require(lengths.length == 47, 'max month count');
  fullCase(lengths, 3);
  canonicalSeal();
  require(watch.elapsedMilliseconds <= 1000000, 'total time budget');
  print('PRODUCTION_WEAVE_INTERIOR_PASS checks=$checks '
      'full_cases=3 canonical_seal_conditioned=true '
      'elapsed_ms=${watch.elapsedMilliseconds}');
}
