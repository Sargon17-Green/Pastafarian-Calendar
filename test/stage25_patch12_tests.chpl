use BigInteger;
use ExactMath only FOUNDATION_DAY, regularMod;
use MonsterBootstrap;
use Discovery12FixedSuccessor;
use Patch12LatchedSuccessor;

var checks = 0;
var failures = 0;
proc check(condition: bool, description: string) {
  checks += 1;
  if !condition {
    failures += 1;
    writeln("FAIL: ", description);
  }
}

proc nextInOrder(const ref order: [1..6] int, queriedId: int): int {
  for position in 1..6 {
    if order[position] == queriedId {
      var nextPosition = position + 1;
      if nextPosition > 6 {
        nextPosition = 1;
      }
      return order[nextPosition];
    }
  }
  return 0;
}

proc isPermutation(const ref order: [1..6] int): bool {
  var seen: [1..6] bool;
  for position in 1..6 {
    const id = order[position];
    if id < 1 || id > 6 || seen[id] {
      return false;
    }
    seen[id] = true;
  }
  return true;
}

proc main() {
  const offsetsC: [1..6] int = [0, 2, 12345, 0, 0, 0];
  const offsetsT: [1..6] int = [1, -3, 67890, 0, 550, 1006];
  var latchWriteCases = 0;
  var orderPreservedCases = 0;
  var postStirOverwriteCases = 0;
  var successorCorrectTotal = 0;
  var successorMismatchTotal = 0;

  for caseNumber in 1..6 {
    const c = FOUNDATION_DAY + offsetsC[caseNumber];
    const t = FOUNDATION_DAY + offsetsT[caseNumber];
    const patched = makePatch12Context(c, t);
    const ref discovery = patched.scar;
    const ref actual = discovery.prior;
    check(patched.queryCount == 6, "Шість основних запитів Patch12");
    check(isPermutation(patched.actualSuccessors), "Виправлені наступники не повторюються");
    check(discovery.queryCount == 6, "Шість фактичних запитів Discovery12");
    check(isPermutation(discovery.actualSuccessors), "Числові наступники не повторюються");
    var caseMismatches = 0;
    const expectedMismatches: [1..6] int = [5, 5, 5, 3, 3, 5];

    check(actual.status == MonsterStatus.patch11Only &&
          actual.phase == MonsterPhase.stoppedAtPatch11Boundary,
          "Межа Patch11");
    check(actual.discovery11VisibleDropCount == 46 &&
          actual.patch11PostStirCount == 12,
          "46 видимих крапель і 12 завершальних перемішувань");
    check(actual.branchTrace.size == 22 &&
          actual.branchTrace[20] == "PATCH_10_SNAPSHOT_BOWL_UPDATE" &&
          actual.branchTrace[21] == "PATCH_11_LATCH_ORDER_AT_DROP46_BEFORE_POSTSTIR12",
          "Передавання від Stage21 і трасування Patch11");
    check(actual.metrics.get("discovery11.calls", 0) == 1 &&
          actual.metrics.get("discovery11.visibleDrop.calls", 0) == 46 &&
          actual.metrics.get("discovery11.permutation.calls", 0) == 46 &&
          actual.metrics.get("discovery11.bowlUpdate.calls", 0) == 46,
          "Спільні метрики підготовки Discovery11");
    check(actual.metrics.get("patch11.calls", 0) == 1 &&
          actual.metrics.get("patch11.latch.write.calls", 0) == 1 &&
          actual.metrics.get("patch11.postStir.calls", 0) == 12 &&
          actual.metrics.get("patch11.query.calls", 0) == 6 &&
          actual.metrics.get("patch11.query.correct.calls", 0) == 6,
          "Метрики фіксації й запитів Patch11");
    check(actual.patch11LatchWriteCount == 1 &&
          actual.patch11PostStirCount == 12,
          "Одна фіксація порядку перед дванадцятьма завершальними перемішуваннями");
    check(actual.discovery11VisibleDrops[1] == actual.patch07Value &&
          actual.discovery11Drop46Value == actual.discovery11VisibleDrops[46] &&
          actual.discovery11Drop46Rank0 ==
            regularMod(actual.discovery11Drop46Value - 1, 720),
          "Прийнята перша крапля й нормалізований ранг краплі 46");
    check(isPermutation(actual.discovery11OrderAtDrop46) &&
          isPermutation(actual.patch11OrderAt46Latch) &&
          isPermutation(actual.patch11PostStirFinalOrder) &&
          isPermutation(actual.patch11QueryOrder),
          "Порядки краплі 46, фіксації, завершального перемішування й запиту є перестановками");
    check(actual.patch11SuccessorCorrectCount == 6 &&
          actual.patch11SuccessorMismatchCount == 0,
          "Усі шість наступників у запитах визначено за зафіксованим порядком");

    writeln("STAGE_25_INPUT|", caseNumber, "|", c, "|", t, "|",
            actual.discovery11Drop46Value, "|", actual.discovery11Drop46Rank0);

    for i in 1..46 {
      check(actual.discovery11VisibleDrops[i] > 0, "Видима крапля наявна");
      writeln("STAGE_25_DROP|", caseNumber, "|", i, "|",
              actual.discovery11VisibleDrops[i]);
    }

    for stir in 1..12 {
      check(actual.patch11PostStirSavedSums[stir] > 0 &&
            actual.patch11PostStirOrderNumbers[stir] >= 1 &&
            actual.patch11PostStirOrderNumbers[stir] <= 720,
            "Збережена сума й допустимий номер порядку після завершального перемішування");
      var order: [1..6] int;
      for position in 1..6 {
        order[position] = actual.patch11PostStirOrders[stir, position];
      }
      check(isPermutation(order), "Порядок після завершального перемішування є перестановкою");
      writeln("STAGE_25_POSTSTIR|", caseNumber, "|", stir, "|",
              actual.patch11PostStirSavedSums[stir], "|",
              actual.patch11PostStirOrderNumbers[stir]);
    }

    var latchMatchesDrop46 = true;
    var postStirOverwroteOrder = false;
    for position in 1..6 {
      const drop46Id = actual.discovery11OrderAtDrop46[position];
      const finalId = actual.patch11PostStirFinalOrder[position];
      const latchId = actual.patch11OrderAt46Latch[position];
      const queryId = actual.patch11QueryOrder[position];
      if latchId != drop46Id then latchMatchesDrop46 = false;
      if finalId != drop46Id then postStirOverwroteOrder = true;
      check(latchId == drop46Id, "Зафіксований порядок точно відтворює порядок краплі 46");
      check(queryId == latchId, "Порядок запиту залишається зафіксованим після завершальних перемішувань");
      check(actual.patch11PostStirOrders[12, position] == finalId,
            "Остаточний змінний порядок відповідає 12-му завершальному перемішуванню");
      writeln("STAGE_25_LATCH|", caseNumber, "|", position, "|",
              drop46Id, "|", finalId, "|", latchId, "|", queryId);
    }
    if latchMatchesDrop46 {
      latchWriteCases += 1;
      orderPreservedCases += 1;
    }
    if postStirOverwroteOrder {
      postStirOverwriteCases += 1;
    }

    for queriedId in 1..6 {
      const expectedNext = nextInOrder(actual.patch11OrderAt46Latch, queriedId);
      const actualNext = patched.actualSuccessors[queriedId];
      const scarNext = discovery.actualSuccessors[queriedId];
      check(scarNext == legacyFixedIdSuccessor(queriedId), "Збережено історичний маршрут");
      check(actualNext == expectedNext, "Наступник за основним циклічним порядком");
      if expectedNext != scarNext then caseMismatches += 1;
      check(expectedNext >= 1 && expectedNext <= 6 &&
            actualNext >= 1 && actualNext <= 6,
            "Пошук наступника визначає ідентифікатор чаші");
      if expectedNext == actualNext {
        successorCorrectTotal += 1;
      } else {
        successorMismatchTotal += 1;
      }
      writeln("STAGE_25_SUCCESSOR|", caseNumber, "|", queriedId, "|",
              expectedNext, "|", actualNext, "|", scarNext);
    }

    check(caseMismatches == expectedMismatches[caseNumber], "Охоплення розбіжностей для кожного випадку");
    const lastId = actual.patch11OrderAt46Latch[6];
    check(patched.actualSuccessors[lastId] == actual.patch11OrderAt46Latch[1], "Перехід від кінця до початку основного циклічного порядку");
    writeln("STAGE_25_WRAP|", caseNumber, "|", lastId, "|", actual.patch11OrderAt46Latch[1], "|", patched.actualSuccessors[lastId]);

    for bowlId in 1..6 {
      check(actual.patch11FinalBowls[bowlId] > 0, "Кінцевий вміст чаші додатний");
      writeln("STAGE_25_FINAL_BOWL|", caseNumber, "|", bowlId, "|",
              actual.patch11FinalBowls[bowlId]);
    }
  }

  writeln("STAGE_25_COVERAGE|latch_writes=", latchWriteCases,
          "/6|order_preserved=", orderPreservedCases,
          "/6|poststir_overwrite=", postStirOverwriteCases,
          "/6|correct=", successorCorrectTotal, "/36|mismatch=", successorMismatchTotal, "/36");
  check(latchWriteCases == 6 && orderPreservedCases == 6 &&
        postStirOverwriteCases == 6 && successorCorrectTotal == 36 &&
        successorMismatchTotal == 0,
        "Patch12 охоплює всі випадки фіксації порядку й точного вибору наступника");
  if failures != 0 {
    halt("STAGE_25_UNEXPECTED_FAILURE");
  }
  writeln("STAGE_25_CHECKS=", checks);
  writeln("STAGE_25_PATCH12_GREEN=CONFIRMED");
}
