module AuditPrimitives {
  use BigInteger;
  use ExactMath only M, FOUNDATION_DAY, save, regularMod, floorDiv, wrap1;
  use LegacyRemainder only oldRemainder;
  use Patch01Adapter only applyPatch01;
  use LegacyBowlPours only initialBowlsThroughOldFactory;
  use Patch08Adapter only patchedOrderFromDrop;
  use Patch09BowlAlias only installOrderAliases, patchedPours;
  use Patch10SnapshotBowlUpdate only legacySnapshotBowlUpdatePatched;
  use Discovery13BiasedSelector only Discovery13Stream;
  use Discovery14LegacyWideSelector only Discovery14Context, discovery14Ask;
  use Patch14WideSelector only patch14Pick, acceptWideNumber;
  use Patch15SignedGateQuestion only patch15GateRequest;
  use Patch18YearWalk only HistoricalGateLedger;
  use SauceWithScars only sauceWithScars;
  import NormativeOracle;

  private proc checkAudit(ok: bool, message: string) throws {
    if !ok then throw new owned Error(message);
  }

  private proc checkSave(const ref x: bigint, const ref expected: bigint) throws {
    checkAudit(save(x) == expected && applyPatch01(oldRemainder(x)) == expected,
               "Хибна нормалізація числа на кільці.");
  }

  private proc arithmetic() throws {
    const one = new bigint(1);
    checkAudit(M == (one << 127)-1, "Неправильний модуль.");
    checkSave(one, one);
    checkSave(M-1, M-1);
    checkSave(M, M);
    checkSave(M+1, one);
    checkSave(2*M, M);
    checkSave(one-1, M);
    checkSave(one-2, M-1);
    checkSave(one-M, one);
    checkSave(-M, M);
    checkAudit(regularMod(one-M-2,M) == M-1 && floorDiv(one-M-2,M) == -2 &&
               floorDiv(M-1,M) == 0 && floorDiv(-M,M) == -1, "Помилка віднімання чи ділення вниз.");
    checkAudit(wrap1(0,6) == 6 && wrap1(7,6) == 1 && wrap1(-6,6) == 6 &&
               wrap1(13,6) == 1, "Помилка циклічного індексу.");
    for r in 1..720 {
      const actual = patchedOrderFromDrop(new bigint(r));
      const order = NormativeOracle.permutationUnrank1(r);
      checkAudit(actual.hasOrder && !actual.outOfRange && actual.legacyRank0 == r-1 &&
                 actual.oneBasedOrderNumber == r, "Неправильний ранг перестановки.");
      for j in 1..6 {
        checkAudit(actual.order[j] == order[j], "Розбіжність перестановок.");
        if r == 1 then checkAudit(order[j] == j, "Початкова перестановка не зростає.");
        if r == 720 then checkAudit(order[j] == 7-j, "Кінцева перестановка не спадає.");
      }
    }
  }

  private proc checkWide(ref ctx: Discovery14Context, direction: int, width: int,
                         spaceInput: string, power: string, value: string, rank: string) throws {
    const n = new bigint(spaceInput);
    const expectedWide = new bigint(value);
    const expectedSpace = new bigint(power);
    const expectedRank = new bigint(rank);
    var size = new bigint(1);
    for j in 1..width do size *= M;
    var expected = new bigint(0);
    for j in 0..<width by -1 {
      expected *= M;
      expected += 3+j*direction;
    }
    expected += 1;
    if n:string != spaceInput || size != expectedSpace || expected != expectedWide ||
       1+regularMod(expectedWide-1,n) != expectedRank {
      writeln("INPUT|",direction,"|",n,"|",size,"|",expected,"|",expectedRank);
      throw new owned Error("Перевірка вхідних векторів широкого вибору.");
    }
    const source = new Discovery13Stream(new bigint(4),direction);
    const actual = patch14Pick(ctx,source,n);
    checkAudit(n:string == spaceInput,"Змінено N у виборі.");
    const reference = new NormativeOracle.AnswerStream(new bigint(4),direction);
    const normative = NormativeOracle.chooseRank(reference,n);
    if actual.places != width || actual.space != expectedSpace ||
       actual.wide0 != expectedWide || actual.rejected != 0 ||
       actual.accepted != expectedWide || actual.selected != expectedRank ||
       normative != expectedRank || n:string != spaceInput {
      writeln("PROBE|",direction,"|",n,"|",actual.places,"|",actual.space,"|",actual.wide0,
              "|",actual.rejected,"|",actual.accepted,"|",actual.selected,"|",normative);
      throw new owned Error("Помилка розрядності чи рангу широкого вибору.");
    }
  }

  private proc selections() throws {
    var ctx: Discovery14Context;
    const one = new bigint(1);
    const ten = new bigint(10);
    const m2 = M*M;
    const m3 = m2*M;
    const signs: [1..2] int = [1,-1];
    for step in signs {
      const start = if step == 1 then M else one;
      const stream = new Discovery13Stream(start,step);
      const oracle = new NormativeOracle.AnswerStream(start,step);
      const wrapped = if step == 1 then one else M;
      checkAudit(NormativeOracle.answerAt(oracle,1) == wrapped &&
                 NormativeOracle.answerAt(oracle,M) == start &&
                 NormativeOracle.answerAt(oracle,2*M+1) == wrapped,
                 "Не відтворено обгортання потоку.");
      const singleton = patch14Pick(ctx,stream,one);
      const full = patch14Pick(ctx,stream,M);
      checkAudit(singleton.selected == 1 && full.selected == start &&
                 singleton.rejected == 0 && full.rejected == 0, "Хибна межа короткого вибору.");
      // 2^127−1 має остачу 7 за модулем 10. Проходимо всі сім відхилень і межу.
      for d in 0..7 {
        const x = M-d;
        const actual = patch14Pick(ctx,new Discovery13Stream(x,step),ten);
        const expected = NormativeOracle.chooseRank(new NormativeOracle.AnswerStream(x,step),ten);
        const skipped = if d == 7 then 0 else if step == 1 then d+1 else 7-d;
        checkAudit(actual.limit == M-7 && actual.rejected == skipped &&
                   actual.accepted == save(x+step*skipped) && actual.selected == expected,
                   "Порушено коротке відхилення або напрямок.");
      }
      // Останній елемент квадрата є єдиним відхиленням для M+1.
      const edge = acceptWideNumber(m2,step,M+1,m2);
      const accepted = if step == 1 then one else m2-1;
      checkAudit(edge.limit == m2-1 && edge.rejected == 1 && edge.accepted == accepted &&
                 edge.selected == regularMod(accepted-1,M+1)+1, "Хибне широке обгортання.");
      const limit = (M-1)*(m2+1);
      const rejected = acceptWideNumber(limit+1,step,m2+1,m3);
      const skip = if step == 1 then m3-limit else one;
      const last = if step == 1 then one else limit;
      checkAudit(rejected.limit == limit && rejected.rejected == skip && rejected.accepted == last &&
                 rejected.selected == regularMod(last-1,m2+1)+1, "Хибна межа трьох розрядів.");
    }
    // Незалежні десяткові вектори усувають залежність від проміжних значень інших проб.
    checkWide(ctx,1,2,"170141183460469231731687303715884105728","28948022309329048855892746252171976962977213799489202546401021394546514198529",
              "680564733841876926926749214863536422912","170141183460469231731687303715884105728");
    checkWide(ctx,1,2,"28948022309329048855892746252171976962977213799489202546401021394546514198529","28948022309329048855892746252171976962977213799489202546401021394546514198529",
              "680564733841876926926749214863536422912","680564733841876926926749214863536422912");
    checkWide(ctx,1,3,"28948022309329048855892746252171976962977213799489202546401021394546514198530","4925250774549309901534880012517951725548123341880193686925858436774199290547709261477934266526216329006041303875583",
              "144740111546645244279463731260859884815566633731287889658931856187596107415557","680564733841876926926749214863536422907");
    checkWide(ctx,-1,2,"170141183460469231731687303715884105728","28948022309329048855892746252171976962977213799489202546401021394546514198529",
              "340282366920938463463374607431768211458","2");
    checkWide(ctx,-1,2,"28948022309329048855892746252171976962977213799489202546401021394546514198529","28948022309329048855892746252171976962977213799489202546401021394546514198529",
              "340282366920938463463374607431768211458","340282366920938463463374607431768211458");
    checkWide(ctx,-1,3,"28948022309329048855892746252171976962977213799489202546401021394546514198530","4925250774549309901534880012517951725548123341880193686925858436774199290547709261477934266526216329006041303875583",
              "28948022309329048855892746252171976963317496166410141009864396001978282409987","340282366920938463463374607431768211457");
    checkAudit(ctx.shortDispatches == 20 && ctx.wideDispatches == 6, "Хибний маршрут вибору.");
  }

  private proc auditPair(const ref c: bigint, const ref t: bigint) throws {
    const ctx = sauceWithScars(c,t);
    const ref history = ctx.prior.scar.prior;
    const counts = NormativeOracle.workCounts(c,t);
    const ref got = history.discovery05Counts;
    checkAudit(got.action == counts.action && got.target == counts.target &&
               got.distance == counts.distance && got.connection == counts.connection &&
               got.direction == counts.direction, "Не збігаються лічильники днів.");
    const stones = NormativeOracle.buildStones();
    const hidden = NormativeOracle.buildHiddenDrops(counts,stones);
    const visible = NormativeOracle.buildVisibleDrops(counts,stones,hidden);
    for j in 1..7 do
      checkAudit(history.patch05HiddenStorage[8-j] == hidden[j] &&
                 history.patch06MappedValues[j] == hidden[j], "Хибна прихована крапля.");
    var actual = initialBowlsThroughOldFactory(got);
    var expected = NormativeOracle.initialBowls(counts);
    for j in 1..6 do checkAudit(actual[j] == expected[j], "Не збігаються початкові чаші.");
    // Еталон повертає лише кінцеві чаші. Для перевірки кожного кроку
    // обчислюємо очікуваний стан зі знімка, еталонної краплі й каменів.
    for i in 1..46 {
      const ref stone = history.patch04StoneTable[i];
      const ref baseline = stones[i];
      checkAudit(stone.wheat == baseline.wheat && stone.barley == baseline.barley &&
                 stone.salt == baseline.salt && stone.bitter == baseline.bitter &&
                 stone.red == baseline.red, "Не збігаються камені.");
      const drop = history.discovery11VisibleDrops[i];
      checkAudit(drop == visible[i], "Не збігаються видимі краплі.");
      const order = patchedOrderFromDrop(drop);
      const expectedOrder = NormativeOracle.bowlOrderFromDrop(visible[i]);
      const aliases = installOrderAliases(order.order);
      const pours = patchedPours(i,drop,stone,actual,aliases);
      legacySnapshotBowlUpdatePatched(i,drop,stone,order.order,pours,actual);
      const old = expected;
      for pos in 1..6 {
        const id = expectedOrder[pos];
        checkAudit(order.order[pos] == id && aliases[pos] == id, "Порушено порядок краплі.");
        const left = old[expectedOrder[1+(pos+4)%6]];
        const right = old[expectedOrder[1+pos%6]];
        const ingredient = baseline.value(1+(pos-1)%5);
        var pour = new bigint(0);
        if pos <= 3 then pour = save(visible[i]*visible[i]+ingredient*old[id]+(2*pos+1)*i);
        const mixed = old[id]+2*left+3*right+pour+visible[i]+ingredient;
        expected[id] = save(mixed*mixed+5*left*right+i*pos);
        checkAudit(pours[pos] == pour && actual[id] == expected[id],
                   "Розбіжність оновлення чаші на краплі " + i:string);
        if i == 46 then checkAudit(history.patch11OrderAt46Latch[pos] == id &&
                                   history.discovery11PrePostStirBowls[id] == expected[id],
                                   "Пошкоджений знімок краплі 46.");
      }
    }
    const reference = NormativeOracle.sauce(c,t);
    for stir in 1..12 {
      const old = expected;
      const previous = actual;
      var sum = new bigint(149*stir);
      for x in old do sum += x;
      const saved = save(sum);
      const rank1 = (regularMod(saved-1,720):int)+1;
      const order = NormativeOracle.permutationUnrank1(rank1);
      checkAudit(saved == history.patch11PostStirSavedSums[stir] &&
                 history.patch11PostStirOrderNumbers[stir] == rank1, "Хибна сума перемішування.");
      for pos in 1..6 {
        const id = order[pos];
        checkAudit(history.patch11PostStirOrders[stir,pos] == id, "Порушено порядок перемішування.");
        const left = old[order[1+(pos+4)%6]];
        const right = old[order[1+pos%6]];
        const mixed = old[id]+3*left+5*right+saved+stir+pos*pos;
        expected[id] = save(mixed*mixed+7*left*right);
        // Відтворюємо крок зі збережених сум і перестановок історичного маршруту.
        const before = previous[history.patch11PostStirOrders[stir,wrap1(pos-1,6)]];
        const after = previous[history.patch11PostStirOrders[stir,wrap1(pos+1,6)]];
        const value = previous[id]+3*before+5*after+history.patch11PostStirSavedSums[stir]+stir+pos*pos;
        actual[id] = save(value*value+7*before*after);
        checkAudit(actual[id] == expected[id], "Розбіжність стану після перемішування.");
      }
    }
    const seals: [1..11] int = [1,10,11,12,20,21,22,30,31,32,33];
    var forward = 0;
    var backward = 0;
    for id in 1..6 {
      checkAudit(history.patch11FinalBowls[id] == reference.bowls[id] &&
                 expected[id] == reference.bowls[id] &&
                 history.patch11OrderAt46Latch[id] == reference.orderAtDrop46[id] &&
                 ctx.prior.actualSuccessors[id] == NormativeOracle.nextBowlInDrop46Order(reference,id),
                 "Порушено кінцевий стан або наступника чаші.");
      for seal in seals {
        const stream = discovery14Ask(ctx,id,new bigint(seal));
        const correct = NormativeOracle.askBowl(reference,id,seal);
        checkAudit(stream.first == correct.first && stream.step == correct.directionStep,
                   "Не збігається відповідь чаші або парність напряму.");
        if stream.step == 1 then forward += 1;
        if stream.step == -1 then backward += 1;
        for j in 0..7 do
          checkAudit(save(stream.first+j*stream.step) == NormativeOracle.answerAt(correct,j),
                     "Не збігається член потоку.");
      }
    }
    checkAudit(forward > 0 && backward > 0 && forward+backward == 66 &&
               ctx.prior.actualSuccessors[reference.orderAtDrop46[6]] == reference.orderAtDrop46[1],
               "Не перевірено обидва напрями чи перехід з останньої чаші.");
  }

  private proc auditGates() throws {
    var ledger: HistoricalGateLedger;
    var oracle: NormativeOracle.GateOracle;
    const f = FOUNDATION_DAY;
    const zero = patch15GateRequest(new bigint(0));
    checkAudit(!zero.queried && ledger.at(0) == f && oracle.ensureGateIndex(0) == f,
               "Не збігаються нульові ворота.");
    const signedSteps: [1..4] int = [-2,-1,1,2];
    const gaps: [1..4] int = [441,503,345,818];
    for i in 1..4 {
      const j = signedSteps[i];
      const request = patch15GateRequest(new bigint(j));
      const answer = NormativeOracle.askBowl(NormativeOracle.sauce(f,f+j),1,1);
      const day = ledger.at(j);
      const closer = if j > 0 then j-1 else j+1;
      const expectedGap = if j > 0 then day-ledger.at(closer) else ledger.at(closer)-day;
      checkAudit(request.queried && request.questionDay == f+j && request.first == answer.first &&
                 request.directionStep == answer.directionStep &&
                 request.rank == NormativeOracle.chooseRank(answer,922) &&
                 request.gap == gaps[i] && request.gap == expectedGap &&
                 day == oracle.ensureGateIndex(j) && day+ledger.at(-j) != 2*f,
                 "Помилка знака, проміжку чи симетрії воріт.");
    }
  }

  proc auditPrimitives() throws {
    arithmetic();
    selections();
    auditPair(FOUNDATION_DAY,FOUNDATION_DAY);
    auditPair(FOUNDATION_DAY-19,FOUNDATION_DAY+31);
    auditPair(FOUNDATION_DAY+3,FOUNDATION_DAY-5000);
    auditGates();
    writeln("PRIMITIVES|PASS");
  }
}
