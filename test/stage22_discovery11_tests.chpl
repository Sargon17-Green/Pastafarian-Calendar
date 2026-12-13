use BigInteger;
use ExactMath only FOUNDATION_DAY, regularMod;
use MonsterBootstrap;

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
  var overwrittenCases = 0;
  var successorMismatches = 0;
  var successorControls = 0;

  for caseNumber in 1..6 {
    const c = FOUNDATION_DAY + offsetsC[caseNumber];
    const t = FOUNDATION_DAY + offsetsT[caseNumber];
    const actual = makeDiscovery11Context(c, t);

    check(actual.status == MonsterStatus.discovery11Only &&
          actual.phase == MonsterPhase.stoppedAtDiscovery11Boundary,
          "Межа Discovery11");
    check(actual.discovery11VisibleDropCount == 46 &&
          actual.discovery11PostStirCount == 12, "46 крапель і 12 завершальних перемішувань");
    check(actual.branchTrace.size == 22 &&
          actual.branchTrace[20] == "PATCH_10_SNAPSHOT_BOWL_UPDATE" &&
          actual.branchTrace[21] == "DISCOVERY_11_ORDER_46_OVERWRITTEN_BY_POSTSTIR12",
          "Передавання від Stage21 і трасування Discovery11");
    check(actual.metrics.get("discovery11.calls", 0) == 1 &&
          actual.metrics.get("discovery11.visibleDrop.calls", 0) == 46 &&
          actual.metrics.get("discovery11.permutation.calls", 0) == 46 &&
          actual.metrics.get("discovery11.bowlUpdate.calls", 0) == 46 &&
          actual.metrics.get("discovery11.postStir.calls", 0) == 12 &&
          actual.metrics.get("discovery11.overwriteDetected.calls", 0) == 1,
          "Метрики Discovery11");
    check(actual.discovery11VisibleDrops[1] == actual.patch07Value,
          "Повторно використано прийняту першу краплю Stage21");
    check(actual.discovery11Drop46Value == actual.discovery11VisibleDrops[46] &&
          actual.discovery11Drop46Rank0 ==
            regularMod(actual.discovery11Drop46Value - 1, 720),
          "Нормалізований ранг краплі 46");
    check(isPermutation(actual.discovery11OrderAtDrop46) &&
          isPermutation(actual.discovery11OverwrittenOrder),
          "Обидва порядки є перестановками");

    writeln("STAGE_22_INPUT|", caseNumber, "|", c, "|", t, "|",
            actual.discovery11Drop46Value, "|", actual.discovery11Drop46Rank0);

    for i in 1..46 {
      check(actual.discovery11VisibleDrops[i] > 0, "Видима крапля наявна");
      writeln("STAGE_22_DROP|", caseNumber, "|", i, "|",
              actual.discovery11VisibleDrops[i]);
    }

    for stir in 1..12 {
      check(actual.discovery11PostStirSavedSums[stir] > 0 &&
            actual.discovery11PostStirOrderNumbers[stir] >= 1 &&
            actual.discovery11PostStirOrderNumbers[stir] <= 720,
            "Збережена сума й допустимий номер порядку після завершального перемішування");
      var order: [1..6] int;
      for position in 1..6 do
        order[position] = actual.discovery11PostStirOrders[stir, position];
      check(isPermutation(order), "Порядок після завершального перемішування є перестановкою");
      writeln("STAGE_22_POSTSTIR|", caseNumber, "|", stir, "|",
              actual.discovery11PostStirSavedSums[stir], "|",
              actual.discovery11PostStirOrderNumbers[stir]);
    }

    var orderDiffers = false;
    for position in 1..6 {
      const at46 = actual.discovery11OrderAtDrop46[position];
      const overwritten = actual.discovery11OverwrittenOrder[position];
      if at46 != overwritten {
        orderDiffers = true;
      }
      check(actual.discovery11PostStirOrders[12, position] == overwritten,
            "Остаточний змінний порядок відповідає 12-му завершальному перемішуванню");
      check(actual.discovery11QueryOrder[position] == overwritten,
            "Запит використовує порядок після перезапису 12-м завершальним перемішуванням");
      writeln("STAGE_22_ORDER|", caseNumber, "|", position, "|",
              at46, "|", overwritten);
    }
    if orderDiffers {
      overwrittenCases += 1;
    }

    for queriedId in 1..6 {
      const correctNext = nextInOrder(actual.discovery11OrderAtDrop46, queriedId);
      const overwrittenNext = nextInOrder(actual.discovery11QueryOrder, queriedId);
      check(correctNext >= 1 && correctNext <= 6 &&
            overwrittenNext >= 1 && overwrittenNext <= 6,
            "Пошук наступника визначає ідентифікатор чаші");
      if correctNext == overwrittenNext {
        successorControls += 1;
      } else {
        successorMismatches += 1;
      }
      writeln("STAGE_22_SUCCESSOR|", caseNumber, "|", queriedId, "|",
              correctNext, "|", overwrittenNext);
    }

    for bowlId in 1..6 {
      check(actual.discovery11FinalBowls[bowlId] > 0, "Кінцевий вміст чаші додатний");
      writeln("STAGE_22_FINAL_BOWL|", caseNumber, "|", bowlId, "|",
              actual.discovery11FinalBowls[bowlId]);
    }
  }

  check(overwrittenCases == 6, "Порядок краплі 46 перезаписано в усіх шести випадках");
  writeln("STAGE_22_COVERAGE|order_overwritten=", overwrittenCases,
          "/6|successor_mismatch=", successorMismatches,
          "/36|controls=", successorControls, "/36");
  check(successorMismatches == 30 && successorControls == 6,
        "Охоплення очікуваних розбіжностей вибору наступника");
  check(successorMismatches == 36 - successorControls,
        "Розподіл розбіжностей вибору наступника й контрольних збігів");
  if failures != 0 {
    halt("STAGE_22_UNEXPECTED_FAILURE");
  }
  writeln("STAGE_22_CHECKS=", checks);
  writeln("STAGE_22_DISCOVERY11_EXPECTED_RED=CONFIRMED");
  halt("STAGE_22_EXPECTED_RED");
}
