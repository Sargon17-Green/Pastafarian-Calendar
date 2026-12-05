# Етап 9 — PATCH 04: snapshot над послідовною мутацією каменів

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 6e7296ae7ee2dacb394592f8f3e99e0c98f46a91  
Stage 8 code/evidence HEAD: ba449af8b3c5956a288760a14afc4f47ceeb05df  
Status: CLOSED_PASS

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


## Результат приймання

- Implementation commit: `142e505e569241200aa21c359d6372793577f1ed`.
- Exact tested HEAD/tree: `a2272b52cefea43f1e8301527291527f27440b8e` / `4861cb3a78e95e6cfa8f11aeb60d33364ef3eadc`.
- Run `47496376142`; Native job `145600305896`; Stage 9 Native step COMPLETED/SUCCESS; verify job `145600306135` SUCCESS.
- Chapel 2.10.0; 72 checks; compile succeeded; Native exit 0; runner exit 0.
- Artifact `15921948645`, SHA-256 `c6eb0593aa71d3e15359ce69e28523f9cb6115db8adb83cc66bf7725a46dc776`; ZIP CRC PASS; inner manifest 7/7; source/tree exact.
- Native output: 46 rows; independent audit 230 fields, 0 mismatches; test-only NormativeOracle PASS; independent Python integer oracle PASS.
- Stage 8 expected-red scar remains 45 divergent rows, 224 fields, row 2 = 4/5.
- Stage 1–8 regression steps and canonical names lock succeeded.
- The overall run 47496376142 later completed SUCCESS; native-stage01 job145600305896, verify145600306135 and gmpy2-research145600306144 are all COMPLETED/SUCCESS.
- Stage 10 DISCOVERY05 was subsequently authorized by the owner and is tracked separately in docs/STAGE10_DISCOVERY05_CONTRACT.md. No main, merge, or release.
