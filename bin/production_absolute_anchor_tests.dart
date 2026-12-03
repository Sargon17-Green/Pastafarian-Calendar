import 'package:pastafari_calendar_dart_hebrew/pastafari_calendar_dart_hebrew.dart';
import 'package:pastafari_calendar_dart_hebrew/src/monster_year_eligibility.dart';
import 'package:pastafari_calendar_dart_hebrew/src/monster_year_selection.dart';
import 'package:pastafari_calendar_dart_hebrew/src/monster_year_traversal.dart'
    show MonsterTraversedYear, MonsterYearTraversal;

import '../test_support/normative_reference.dart' as reference;

typedef Pair = (int, int);
var checks = 0;

void require(bool condition, String label) {
  checks++;
  if (!condition) {
    throw StateError(label);
  }
}

void comparePair(
  MonsterYearCandidate actual,
  Pair expected,
  List<BigInt> gates,
) {
  require(actual.openOrdinal == BigInt.from(expected.$1), 'open ordinal');
  require(actual.closeOrdinal == BigInt.from(expected.$2), 'close ordinal');
  require(actual.openGate == gates[expected.$1], 'open day');
  require(actual.closeGate == gates[expected.$2], 'close day');
  require(actual.length == actual.closeGate - actual.openGate, 'length');
  require(
    actual.intervalCount == BigInt.from(expected.$2 - expected.$1),
    'interval count',
  );
  require(actual.eligible, 'eligible');
}

void main() {
  final watch = Stopwatch()..start();
  final c = BigInt.from(
    DateTime.utc(2026, 11, 28).difference(DateTime.utc(1, 1, 1)).inDays + 1,
  );
  require(
    GregorianCivilDate(BigInt.from(2026), 11, 28).toSerialDay() == c,
    'independent fixed civil day',
  );
  final oracle = reference.NormativeReference();
  final gates = <BigInt>[reference.NormativeReference.foundationDay];
  final minLength = BigInt.from(252);
  final maxLength = BigInt.from(5778);
  require(
      c > gates.first + maxLength * BigInt.from(2), 'positive prefix domain');
  // Start at ordinal zero; never seed from a production gate or selector.
  // The first gate strictly beyond c+5778 is a sufficient right sentinel.
  while (gates.last <= c + maxLength) {
    require(gates.length <= 400000, 'absolute gap-call budget');
    require(watch.elapsedMilliseconds <= 700000, 'oracle prefix time budget');
    final gap = oracle.positiveGateGap(BigInt.from(gates.length));
    require(gap >= BigInt.from(42) && gap <= BigInt.from(963), 'gap bounds');
    gates.add(gates.last + gap);
  }
  final candidates = <Pair>[];
  for (var i = 0; i < gates.length && gates[i] < c; i++) {
    if (gates[i] < c - maxLength) {
      continue;
    }
    for (var j = i + 6; j < gates.length; j++) {
      final length = gates[j] - gates[i];
      if (length > maxLength) {
        break;
      }
      if (length >= minLength && gates[j] >= c) {
        candidates.add((i, j));
      }
    }
  }
  candidates.sort((a, b) {
    final order =
        (gates[a.$2] - gates[a.$1]).compareTo(gates[b.$2] - gates[b.$1]);
    return order == 0 ? a.$1.compareTo(b.$1) : order;
  });
  require(candidates.isNotEmpty, 'nonempty anchor family');
  BigInt rank(BigInt target, int seal, int count) {
    final sauce = reference.NormativeReference.sauce(c, target);
    final stream = reference.NormativeReference.askBowl(sauce, 1, seal);
    // For these small families the rejected tail is strictly shorter
    // than count. The reference short selector is consequently bounded.
    return reference.NormativeReference.chooseRank(stream, BigInt.from(count));
  }

  final anchorRank = rank(c, 10, candidates.length);
  final anchor = candidates[anchorRank.toInt() - 1];
  final previousCandidates = <Pair>[];
  for (var i = anchor.$1 - 6; i >= 0; i--) {
    final length = gates[anchor.$1] - gates[i];
    if (length > maxLength) {
      break;
    }
    if (length >= minLength) {
      previousCandidates.add((i, anchor.$1));
    }
  }
  require(previousCandidates.isNotEmpty, 'nonempty previous family');
  final previousRank = rank(gates[anchor.$1], 12, previousCandidates.length);
  final previous = previousCandidates[previousRank.toInt() - 1];
  print('ABSOLUTE_ORACLE c=$c prefix_gaps=${gates.length - 1} '
      'anchor_count=${candidates.length} anchor_rank=$anchorRank '
      'anchor=${anchor.$1},${anchor.$2},'
      '${gates[anchor.$1]},${gates[anchor.$2]} '
      'previous_count=${previousCandidates.length} previous_rank=$previousRank '
      'previous=${previous.$1},${previous.$2},'
      '${gates[previous.$1]},${gates[previous.$2]} '
      'oracle_ms=${watch.elapsedMilliseconds}');
  // All expected values above exist before the first production invocation.
  final actual = MonsterYear5000Selector().select(c);
  require(actual.yearNumber == BigInt.from(5000), 'anchor year number');
  require(actual.candidateCount == BigInt.from(candidates.length), 'count');
  require(actual.choiceIndex == anchorRank, 'anchor seal10 rank');
  comparePair(actual.selectedYear, anchor, gates);
  final actualPrevious = MonsterYearTraversal().previous(
    c,
    MonsterTraversedYear.from5000(actual),
  );
  require(actualPrevious.yearNumber == BigInt.from(4999), 'previous number');
  require(
    actualPrevious.candidateCount == BigInt.from(previousCandidates.length),
    'previous count',
  );
  require(actualPrevious.choiceIndex == previousRank, 'previous seal12 rank');
  require(actualPrevious.questionGate == gates[anchor.$1], 'question gate');
  require(actualPrevious.questionSeal == 12, 'question seal');
  comparePair(actualPrevious.candidate, previous, gates);
  final boundary = gates[anchor.$1];
  require(actualPrevious.contains(boundary), '4999 owns shared gate');
  require(!actual.selectedYear.contains(boundary), '5000 excludes shared gate');
  require(!actualPrevious.contains(boundary + BigInt.one), '4999 ends');
  require(actual.selectedYear.contains(boundary + BigInt.one), '5000 begins');
  require(actual.selectedYear.contains(c), 'anchor contains fixed c');
  require(watch.elapsedMilliseconds <= 1000000, 'total time budget');
  print('PRODUCTION_ABSOLUTE_ANCHOR_PASS checks=$checks '
      'fixed_c=2026-11-28 anchor_conditioned=false '
      'elapsed_ms=${watch.elapsedMilliseconds}');
}
