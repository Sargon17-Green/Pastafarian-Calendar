# Пастафаріанський календар — Chapel + українська

Це незалежна лінія реалізації, створена з нуля за вбудованим нормативним описом. Завершено етапи 1–7 із 55: Stage 6 DISCOVERY03 закрито як EXPECTED RED, Stage 7 PATCH03 — CLOSED_PASS. Окремий checked production-weaving integration gate пройшов на HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901. Stage 8 DISCOVERY04 закрито як EXPECTED RED: legacy builder створює 46 рядків, 45 із них розходяться з нормативним snapshot; Native expected-red і артефакт перевірені. Stage 9 PATCH04 закрито як CLOSED_PASS: exact-head Native GREEN, 46/46 рядків і 230/230 полів без розбіжностей; Stage 8 expected-red scar збережено. Stage 10 DISCOVERY05 відкрито; точний Native expected-red gate очікує CI. Початково було підготовлено: початковий каркас, точна арифметика, тестовий нормативний еталон, заморожений каталог назв українською мовою та нейтральна інфраструктура майбутнього «монстра».

## Межі етапу 1

У виробничому маршруті ще немає жодного з 26 історичних дефектів і жодної з відповідних латок. Вони мають з’являтися лише у визначених наступних етапах. Нормативний еталон існує виключно в тестовому просторі й не є резервним шляхом для виробничого коду.

## Мова й точність

Увесь виконуваний код написано Chapel. Для довільно великих цілих значень використовується стандартний тип `bigint` модуля `BigInteger`; обчислення нормативного алгоритму не використовують числа з рухомою комою.

Усі семантичні вибори назв виконуються за незмінним `canonicalIndex`. Український текст ніколи не бере участі у сортуванні, ранжуванні, відкритті рангу, ключах семантичного кешу або виборі результату.

## Запуск локальних тестів

```text
chpl -M src -M test test/stage01_tests.chpl -o stage01_tests
./stage01_tests
```

Очікуваний підсумок після наявності компілятора: усі перевірки етапу 1 проходять і друкується `STAGE_01_RESULT=PASS`.

## Етап 2 — Discovery 01 (завершено)

Виконуваний маршрут `makeDiscovery01Context` через `Discovery01Dispatcher` документує перший історичний дефект. `oldRemainder(x)` обчислює звичайну остачу `x mod M`, що дає **0** на `M`, `2M` і `3M`, тоді як нормативна `SAVE(x)` дає **M**. Ця відмінність є очікуваним *дефектом для відтворення*, а не правильним календарним результатом.

Новий маршрут не звертається до `NormativeOracle`, не виправляє остачу й не повертає п'яти компонентів календарної дати. Тест Discovery перевіряє відтворення дефекту та ізоляцію від Bootstrap. `STAGE_02_DISCOVERY_01_RESULT=PASS` означає, що дефект відтворено й обмежено; це **не** означає нормативної правильності. Patch 01 і етап 3 не відкрито.

Локальний запуск: `bash test/run_stage02_tests.sh`. Нативний CI запускає тести першого етапу, потім Discovery 01, окремо зберігаючи журнали.

Підтвердження завершення: Chapel 2.10.0, нативні 27/27 перевірок Discovery 01 та регресійні 51/51 перевірок Bootstrap, обидва набори без помилок. `verify` підтвердив каталог. Доказ: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41032545295 (вихідний коміт `a7f205bcf3520226a079034ead0d9784ff83d7f6`). Етап 3 не дозволено.

## Етап 3 — Patch 01 (завершено)

Виробничий `makePatch01Context` викликає історичний шлях Discovery 01 та окремий `Patch01Adapter`. Адаптер отримує звичайну остачу в [0, M), перетворює лише 0 на M та зберігає інші значення. Історичний `oldRemainder` **не змінено**; новий шлях не викликає тестовий `NormativeOracle` і не обчислює п'ять компонентів дати. Запуск: `bash test/run_stage03_tests.sh`. Закриття потребує нативних тестів Patch01, регресій етапів 1 і 2 та `verify`.


Підтверджене завершення: Chapel 2.10.0, Patch 01 — 115/115, Discovery 01 — 27/27, Bootstrap — 51/51; завдання `verify` успішне. Історичний `oldRemainder` не змінено, п'ятикомпонентний результат не створюється. Доказ: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41055649858 (SHA `655f3ab2923b4810eafa943f26765dcd32efddc2`).

## Етап 4 — Discovery 02 (завершено)

Другий історичний дефект — `oldDayTag(d)=2|d−F|`, де `F=-15055671`: до дня заснування результат збігається з тестовим еталоном; для `F,F+1,F+2` старі значення `0,2,4` замість `1,3,5`. Новий маршрут `makeDiscovery02Context` використовує справжній старий код і зберігає попередній Patch 01. Поки що жодного виправлення другого дефекту. Приймання вимагає точно три відхилення у вікні F−2..F+2, тесту понад 256 біт, незалежності контекстів та регресій етапів 1–3 разом з `verify`. Запуск: `bash test/run_stage04_tests.sh`.


Нативне підтвердження Discovery 02: Chapel 2.10.0, 48/48 перевірок етапу 4, 115/115 Patch 01, 27/27 Discovery 01, 51/51 Bootstrap і незалежний `verify`; без помилок. Доказ: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41092317475 (SHA `80977e11e1b71d58af14ca6b83992a2113a7d2d2`).

## Етап 5 — Patch 02 (завершено)

Наступна латка має виправляти лише парність тега дня починаючи з `F` включно, не змінюючи `oldDayTag` і його історичний маршрут. Виправлена формула: для `d<F` — `2·|d−F|`; для `d≥F` — `2·|d−F|+1`. Доданий `Patch02Adapter` отримує історичний результат і повертає його без змін до F, а від F включно додає 1. `makePatch02Context` є новим ізольованим виробничим маршрутом після Discovery 02; попередні функції та маршрути не змінено. `bash test/run_stage05_tests.sh` перевіряє межу F−2..F+2, незалежний еталон, великі додатні й від'ємні 257–600-бітні числа, ізоляцію та простежуваність. Native Chapel 2.10.0, регресії етапів 1–4 і `verify` мають бути підтверджені CI перед закриттям.


Нативне закриття Stage 5: Chapel 2.10.0, Patch 02 — 77/77, регресії Stage 4 — 48/48, Stage 3 — 115/115, Stage 2 — 27/27, Stage 1 — 51/51; `verify` успішне (усього 318 перевірок). Джерело: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41097490914 (SHA `6b91cce0bf2d5f36e05b9d242f09c3004d7599b5`). Історичний `oldDayTag` не змінювався. Stage 6 DISCOVERY03 згодом було реалізовано й закрито як EXPECTED RED; окремий Stage 7 PATCH03 також пройшов приймання. Поточний стан зафіксовано в DEVELOPMENT_STAGE.md.

## Етап 6 — Discovery 03 (закрито: EXPECTED RED)

Native Chapel 2.10.0: 42/42, 26 divergences і 16 controls; точний expected-red marker підтверджено. Доказ: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47415289854.

## Етап 7 — Patch 03 (закрито: PASS)

Native 42/42; історичний Stage 6 збережений; включна хронологічна відстань і same-day=1 підтверджені. Production weaving integration пройшов окремий gate на HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901.

## Етап 8 — Discovery 04 (закрито: EXPECTED RED)

Поточний legacy-дефект — послідовна in-place мутація п'яти каменів. Реальний builder повертає 46 рядків; нормативний snapshot та Patch 04 не додаються на цьому етапі. Див. docs/STAGE08_DISCOVERY04_CONTRACT.md.

Stage 9 PATCH04 прийнято окремо; Stage 8 legacy scar збережено.

## Етап 10 — Discovery 05 (CLOSED_EXPECTED_RED)

Додано окремий legacy-маршрут прихованих крапель. Таблиця коефіцієнтів зберігається у зворотному порядку й читається без near/far-перекладача: це навмисний історичний дефект Stage 10. Маршрут проходить через прийнятий Patch 04, використовує його 46-рядкову таблицю каменів і зберігає Stage 8 та Stage 9 окремо. Чотири тестові пари мають показати 6/7 розбіжностей на кожній; центральний коефіцієнт k=4 є control. Test-only NormativeOracle та незалежний Python oracle перевіряють 28 значень. Stage10 exact-head Native та незалежний аудит прийнято: 124 checks; 4 пари; 28 значень; 24 розбіжності та 4 controls; Native exit1 очікуваний; runner0; artifact15923976459 SHA256 b68e14294030b3c928d66c4269e58cbfeaef8842cabb6c6ca659facbf553e893. Stage11 Patch05 — окремий наступний етап.


## Етап 11 — Patch 05 (CI_QUEUED)

Додано окремий виправлений маршрут `makePatch05Context`. `coeffForHidden(k)` читає зворотну legacy-таблицю за індексом `8-k`; `makeHiddenPatched` створює окремий corrected output і зберігає Stage10 legacy scar без змін. Очікується GREEN differential: 28/28 patched значень відповідають нормативному oracle; Stage10 має зберегти 24/28 історичних розбіжностей і 4 controls. Stage1–10 regressions та canonical names lock входять до exact-head CI.


## Stage 11 — Patch 05 (CLOSED_PASS)

Patch05 додає перекладач коефіцієнтів `8-k` і окремий corrected hidden storage, не змінюючи Stage10 legacy scar. Exact-head Native: 140 checks; 28/28 patched values відповідають normative oracle; Stage10 зберігає 24/28 divergences і 4 controls. Independent Python audit, canonical names lock, production-oracle isolation, artifact CRC і manifest7/7 — PASS. Run47499977348; artifact15924371432 SHA256 `350183c0af8c786c365cd514a940d1cc24048beb35577b51dafa88c09cd5909a`. Stage12 DISCOVERY06 — наступний окремий етап.


## Stage 12 — Discovery 06 (CLOSED_EXPECTED_RED)

`legacyPrior(dropStore,i,back)` reads only visible `dropStore[i-back]`. The valid production probe uses i=2/back=1/slot1 and reads current corrected Patch05 hidden1. Three missing-history cases i=1/back=1,3,7 yield slots 0,-2,-6 and no value. No hidden fallback, `hiddenK=1-slot`, `priorPatch`, or visible-drop grind is included. Expected gate: 3 EXPECTED_RED, 0 MATCH; NormativeOracle remains test-only.


Next in sequence: Stage13 PATCH06. Recover its exact canonical contract before implementation; Stage12 remains preserved as the visible-only expected-red scar.


Stage12 Discovery06 is CLOSED_EXPECTED_RED after exact-head range hardening: positive visible slots1,3,43,45 work; missing slots0,-2,-6 remain expected-red. Run47501792899; 54 checks; artifact15924554846 SHA256 `967cd8106fa3758cbfb223d53614ada4d888a4639e7ed5bb841b0aeddc0dab54`. Stage13 Patch06 is next.


## Stage 13 — Patch 06 (IMPLEMENTED_CI_PENDING)

נוסף `priorPatch` נפרד: slot חיובי מועבר ל-`legacyPrior` הבלתי־משתנה; slot לא־חיובי מתורגם ל-`hiddenK=1-slot` ונקרא דרך `hiddenByNearness`. נבדקים שבעת האינדקסים הנסתרים בארבעה זוגות ימים (28 ערכים), וכן ענף positive slots1,3,43,45. ה-scar הגולמי של Stage12 נשמר. לא נוספה עדיין לוגיקת visible-drop grind או שלבים מאוחרים.
