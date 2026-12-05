# Етап 9 — PATCH 04: snapshot над послідовною мутацією каменів

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 6e7296ae7ee2dacb394592f8f3e99e0c98f46a91  
Stage 8 code/evidence HEAD: ba449af8b3c5956a288760a14afc4f47ceeb05df  
Status: IMPLEMENTED_NATIVE_PENDING

## Канонічний контракт

Джерело: оригінальний `06-implementation-prompt.md`, розділ про послідовну мутацію каменів і snapshot-корекцію, зокрема псевдокод `mutateStonesWrong`, `stonePatch` і 46-рядкового builder.

1. Не змінювати `mutateStonesWrong(i,S)`: він послідовно перезаписує wheat, barley, salt, bitter, red, і кожне наступне присвоєння бачить попередній новий результат.
2. До legacy-виклику зафіксувати `old = clone(S)`.
3. Викликати `mutateStonesWrong(i, clone(S))` на окремій копії та зберегти його результат у `garbage`.
4. Перезаписати всі п'ять полів `garbage` виключно з `old`:
   - wheat = SAVE(old.wheat² + 3·old.barley + i)
   - barley = SAVE(old.barley² + 5·old.salt + old.wheat)
   - salt = SAVE(old.salt² + 7·old.bitter + old.barley)
   - bitter = SAVE(old.bitter² + 11·old.red + old.salt)
   - red = SAVE(old.red² + 13·old.wheat + old.bitter)
5. Повернути `garbage`. Не видаляти legacy-виклик і не скорочувати snapshot-обхід до прямого чистого builder.

## Канонічний builder та маршрут

Seed row 1: `[17, 29, 43, 71, 101]`. Для кожного `i=2..46` викликати `stonePatch(i,S)`, зберігати результат у slot `i`, повернути 46 рядків.

Stage 8 `getStoneTableThroughLegacyBuilder`, `mutateStonesWrong` та `discovery04StoneTable` залишаються без змін. Новий `getStoneTableThroughPatch04Builder` будує окрему виправлену таблицю. `makePatch04Context` проходить через `makeDiscovery04Context`, перевіряє лише status/phase попереднього маршруту, зберігає всі Stage 8 дані й додає окремі Patch 04 status/phase, trace та observational metric. Metrics/trace не керують маршрутом. `NormativeOracle` не імпортується production-кодом.

## Вимірювані перевірки

- Chapel 2.10.0; compile ≤240 s; Native ≤60 s; virtual-memory cap 4 GiB.
- Перший snapshot row 2: `[378,1073,2375,6195,10493]`.
- Усі 46 рядків / 230 полів Patch 04 дорівнюють `NormativeOracle.buildStones()` у test-only тесті.
- Незалежний Python oracle обчислює SAVE як `1 + ((x - 1) mod (2^127 - 1))` та звіряє кожне з 230 полів із Native output.
- Stage 8 scar зберігається: 45 legacy rows diverge, 224 fields diverge, row 2 = 4/5.
- Route isolation: Stage 8 legacy table та попередні status/phase, trace-prefix і metrics збережені; Patch 04 додає лише власну межу й спостережні поля.
- CI запускає Stage 1–8 regressions до Stage 9 та canonical names lock.
- Native exit 0, `STAGE_09_PATCH_04_RESULT=PASS`, independent differential PASS, artifact manifest valid.

## Межі

Stage 9 не включає Stage 10, main, merge, release або зміну canonical names. Неповний exact-head Native gate означає NOT_ACCEPTED.
