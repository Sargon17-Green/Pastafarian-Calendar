module SauceWithScars {
  use BigInteger;
  use ExactMath only M, save, square, wrap1;
  use MonsterBootstrap only MonsterContext, MonsterPhase, MonsterStatus;
  use LegacyBowlPours only initialBowlsThroughOldFactory;
  use Patch07Adapter only patchedVisibleDrop;
  use Patch08Adapter only patchedOrderFromDrop;
  use Patch09BowlAlias only installOrderAliases, patchedPours;
  use Patch10SnapshotBowlUpdate only legacySnapshotBowlUpdatePatched;
  use Discovery14LegacyWideSelector only Discovery14Context, makeDiscovery14Context;

  private proc checkPermutation(const ref order: [1..6] int) throws {
    var seen: [1..6] bool;
    for id in order {
      if id < 1 || id > 6 then throw new owned Error("Індекс чаші поза межами.");
      if seen[id] then throw new owned Error("Чаша повторилася в перестановці.");
      seen[id] = true;
    }
  }

  private proc checkContext(const ref ctx: Discovery14Context,
                            const ref c: bigint, const ref t: bigint) throws {
    const ref prior = ctx.prior.scar.prior;
    if prior.status != MonsterStatus.patch11Only ||
       prior.phase != MonsterPhase.stoppedAtPatch11Boundary ||
       prior.calculationDay != c || prior.targetDay != t then
      throw new owned Error("Історичний контекст не відповідає запиту соусу.");
    if !prior.discovery03CalculationPatch02Verified || !prior.discovery03TargetPatch02Verified ||
       prior.patch06HiddenMappingCount != 7 || prior.patch06PositiveReadCount != 1 ||
       !prior.patch07VisibleDropHasValue || prior.patch07GrindsCompleted != 11 ||
       prior.discovery11VisibleDropCount != 46 || prior.patch11LatchWriteCount != 1 ||
       prior.patch11PostStirCount != 12 || prior.patch11SuccessorCorrectCount != 6 ||
       prior.patch11SuccessorMismatchCount != 0 || ctx.prior.scar.queryCount != 6 ||
       ctx.prior.queryCount != 6 || ctx.shortDispatches != 0 || ctx.wideDispatches != 0 then
      throw new owned Error("Неповна історія обчислення соусу.");
    for k in 1..7 {
      if !prior.patch06MappedHasValue[k] || prior.patch06MappedHiddenIndexes[k] != k ||
         prior.patch06MappedSlots[k] != 1-k ||
         prior.patch06MappedValues[k] != prior.patch05HiddenStorage[8-k] then
        throw new owned Error("Не збігається відновлена прихована крапля.");
    }
  }

  // Зміни поточної краплі стають видимими тільки під час фіксації.
  // Попередні краплі та чаші лишаються цілими до завершення перевірки.
  private proc replayDrops(const ref prior: MonsterContext, ref bowls: [1..6] bigint,
                           ref latch: [1..6] int, retryBudget: int,
                           injected: int, ref retries: int) throws {
    var drops: [1..46] bigint;
    var pending: [1..6] bigint;
    var order: [1..6] int;
    var value: bigint;
    var i = 1;
    var writes = 0;
    var programCounter = 1;
    while programCounter != 0 {
      select programCounter {
        when 1 {
          const drop = patchedVisibleDrop(drops, prior.patch05HiddenStorage,
                                         prior.discovery05Counts, prior.patch04StoneTable, i);
          if !drop.hasValue || drop.inputIndex != i || drop.grindsCompleted != 11 ||
             drop.value != prior.discovery11VisibleDrops[i] then
            throw new owned Error("Не збігається видима крапля " + i:string);
          value = drop.value;
          const permutation = patchedOrderFromDrop(value);
          if !permutation.hasOrder || permutation.outOfRange then
            throw new owned Error("Не вдалося відновити порядок чаш.");
          order = permutation.order;
          checkPermutation(order);
          if i == 1 {
            if drop.baseValue != prior.patch07BaseValue || value != prior.patch07Value ||
               permutation.legacyRank0 != prior.patch08LegacyRank0 then
              throw new owned Error("Не збігається знімок першої краплі.");
            for j in 1..11 do if drop.grindValues[j] != prior.patch07GrindValues[j] then
              throw new owned Error("Не збігається перетирання першої краплі.");
          }
          if i == 46 && (value != prior.discovery11Drop46Value ||
                         permutation.legacyRank0 != prior.discovery11Drop46Rank0) then
            throw new owned Error("Не збігається ранг останньої краплі.");
          programCounter = 2;
        }
        when 2 {
          const aliases = installOrderAliases(order);
          const pours = patchedPours(i, value, prior.patch04StoneTable[i], bowls, aliases);
          pending = bowls;
          legacySnapshotBowlUpdatePatched(i, value, prior.patch04StoneTable[i], order, pours, pending);
          for j in 1..6 {
            if i == 1 && (bowls[j] != prior.discovery09OldBowls[j] ||
                           order[j] != prior.patch08Order[j] || aliases[j] != prior.patch09BowlAlias[j] ||
                           pours[j] != prior.patch09Pours[j] || pending[j] != prior.patch10PatchedBowls[j]) then
              throw new owned Error("Не збігається знімок першого оновлення чаш.");
            if i == 46 && (pending[j] != prior.discovery11PrePostStirBowls[j] ||
                            order[j] != prior.discovery11OrderAtDrop46[j]) then
              throw new owned Error("Не збігається знімок перед пізніми перемішуваннями.");
          }
          programCounter = 3;
        }
        when 3 {
          // Тимчасова відмова перед фіксацією останньої краплі.
          // Перехід до першої команди повторює саме поточний крок.
          if i == 46 && retries < injected {
            if retries >= retryBudget then throw new owned Error("Вичерпано бюджет повторів соусу.");
            retries += 1;
            programCounter = 1;
          } else {
            drops[i] = value;
            bowls = pending;
            if i == 46 {
              latch = order;
              writes += 1;
            }
            i += 1;
            programCounter = if i <= 46 then 1 else 0;
          }
        }
        otherwise do throw new owned Error("Невідома команда обчислення краплі.");
      }
    }
    if i != 47 || writes != 1 || retries != injected then
      throw new owned Error("Порушено кількість крапель, записів порядку або повторів.");
  }

  // В історичній процедурі дванадцять кроків нероздільні. Тут кожен
  // перехід читає один знімок і окремо перевіряє його суму й порядок.
  private proc replayStirs(const ref prior: MonsterContext, ref bowls: [1..6] bigint) throws {
    var pending: [1..6] bigint;
    var order: [1..6] int;
    var saved: bigint;
    var stir = 1;
    var programCounter = 1;
    while programCounter != 0 {
      select programCounter {
        when 1 {
          saved = save(bowls[1]+bowls[2]+bowls[3]+bowls[4]+bowls[5]+bowls[6]+149*stir);
          const permutation = patchedOrderFromDrop(saved);
          if !permutation.hasOrder || permutation.outOfRange ||
             saved != prior.patch11PostStirSavedSums[stir] ||
             permutation.oneBasedOrderNumber != prior.patch11PostStirOrderNumbers[stir] then
            throw new owned Error("Невірний знімок перемішування " + stir:string);
          order = permutation.order;
          checkPermutation(order);
          programCounter = 2;
        }
        when 2 {
          for pos in 1..6 {
            const id = order[pos];
            if id != prior.patch11PostStirOrders[stir,pos] then
              throw new owned Error("Не збігається порядок пізнього перемішування.");
            const left = bowls[order[wrap1(pos-1,6)]];
            const right = bowls[order[wrap1(pos+1,6)]];
            const mixed = bowls[id] + 3*left + 5*right + saved + stir + pos*pos;
            pending[id] = save(square(mixed) + 7*left*right);
          }
          programCounter = 3;
        }
        when 3 {
          bowls = pending;
          stir += 1;
          programCounter = if stir <= 12 then 1 else 0;
        }
        otherwise do throw new owned Error("Невідома команда перемішування.");
      }
    }
    for pos in 1..6 do if order[pos] != prior.patch11PostStirFinalOrder[pos] ||
                           bowls[pos] != prior.patch11FinalBowls[pos] ||
                           bowls[pos] < 1 || bowls[pos] > M then
      throw new owned Error("Не збігається кінцевий стан чаш.");
  }

  private proc validateSauce(const ref ctx: Discovery14Context,
                             const ref c: bigint, const ref t: bigint,
                             retryBudget: int, injected: int, ref retries: int) throws {
    checkContext(ctx, c, t);
    const ref prior = ctx.prior.scar.prior;
    var bowls = initialBowlsThroughOldFactory(prior.discovery05Counts);
    var latch: [1..6] int;
    replayDrops(prior, bowls, latch, retryBudget, injected, retries);
    replayStirs(prior, bowls);
    for pos in 1..6 {
      const id = latch[pos];
      if id != prior.patch11OrderAt46Latch[pos] || id != prior.patch11QueryOrder[pos] ||
         ctx.prior.actualSuccessors[id] != latch[wrap1(pos+1,6)] ||
         ctx.prior.scar.actualSuccessors[id] != wrap1(id+1,6) then
        throw new owned Error("Порушено збережений порядок краплі 46 або наступника чаші.");
    }
  }

  proc sauceWithScars(const ref calculationDay: bigint, const ref targetDay: bigint,
                      retryBudget: int, injected: int, ref retries: int): Discovery14Context throws {
    retries = 0;
    if retryBudget < 0 || injected < 0 then throw new owned Error("Від’ємний параметр повторів соусу.");
    var candidate = makeDiscovery14Context(calculationDay, targetDay);
    validateSauce(candidate, calculationDay, targetDay, retryBudget, injected, retries);
    return candidate;
  }

  proc sauceWithScars(const ref calculationDay: bigint, const ref targetDay: bigint): Discovery14Context {
    var retries = 0;
    return try! sauceWithScars(calculationDay, targetDay, 0, 0, retries);
  }
}
