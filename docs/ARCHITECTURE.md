# Архітектура після етапу 1

Поточна архітектура навмисно ще не є історичним спагеті. Вона містить лише нейтральну основу, на яку наступні етапи поступово нашаровуватимуть застарілу поведінку й точні обхідні латки.

## Володіння станом

Кожен `MonsterContext` належить одній операції. Семантичний стан не спільний між викликами. Метрики й журнальні події є лише засобами спостереження та не можуть бути прочитані назад для прийняття нормативного рішення.

## Тестовий еталон

`NormativeOracle` — окремий тестовий модуль. Виробничий каркас не імпортує його і не може використовувати його як резервний шлях.

## Майбутнє зростання

Жодного поля або координатора, специфічного для латок 01–26, на етапі 1 немає. Такі елементи мають виникати лише у власному історичному етапі.

## Етап 2 — ізольоване історичне відкриття

Доданий Chapel-модуль `LegacyRemainder` зберігає стару семантику остачі. Маршрут `makeDiscovery01Context` активує `Discovery01Dispatcher` після базового входу й завершується у `stoppedAtDiscovery01Boundary`. У контексті окремо зберігаються `discovery01Input` та `discovery01LegacyOutput`; метрики не впливають на результат. `makeBootstrapContext` має незмінний маршрут.

Наразі існує лише діагностична обчислювальна гілка — жодного нормативного фінального результату у виробничому каркасі немає. `NormativeOracle` використовується тільки тестами. Адаптер виправлення Patch 01 не додано.

Гейт етапу 2 закрито на підставі нативної перевірки 27/27 та регресійної 51/51, з незалежним замком назв: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41032545295. Відомий нуль на кратних M лишається в історичній гілці. Етап 3 залишається неавторизованим.

## Етап 3 — адаптер латки 01 (завершено)

`Patch01Adapter` окремо коригує нульову остачу до M. `Patch01Dispatcher` отримує історичний результат, записує `patch01CorrectedOutput` і зупиняється на `stoppedAtPatch01Boundary`. Маршрут Discovery та старий дефект не змінено; нормативну дату поки не обчислено.


Етап 3 закрито на основі Native CI 115/115, регресій 27/27 і 51/51 та `verify`: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41055649858.

## Етап 4 — Discovery 02 (завершено)

Модуль `LegacyDayTag` навмисно обчислює парний тег `2·abs(d−F)` без виправлення непарності для d≥F. `Discovery02Dispatcher` додає шар після Patch 01, зберігає окремі `discovery02Input` та `discovery02LegacyOutput` і завершує роботу в `stoppedAtDiscovery02Boundary`. Лічильник `discovery02.calls` тільки спостерігає, а старі маршрути не викликають нового коду. Нормативний еталон парності існує тільки в тестах; жодного виправлення (Patch 02) або підрахунку п'яти компонентів на цьому етапі немає.


Етап 4 закрито на підставі Native CI 48/48, регресій 115/115, 27/27, 51/51 та `verify`: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41092317475.

## Етап 5 — Patch 02 (завершено)

`Patch02Adapter.applyPatch02` залишає історичний `LegacyDayTag.oldDayTag` незмінним та додає непарну одиницю до результату для днів від F включно. `makePatch02Context` після `makeDiscovery02Context` записує лише `patch02CorrectedOutput`, окремий статус, фазу, лічильник і подію трасування. Попередні маршрути не викликають адаптер; нормативний оракул залишається лише в тестах. Native Chapel 2.10.0 підтвердив 77/77 тестів Patch 02 і 241/241 регресійних тестів; незалежний `verify` завершився успішно: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/41097490914. Stage 6 is now in progress under the separate DISCOVERY03 contract; Patch03 remains out of scope until Stage 6 acceptance.

## Етап 6 — Discovery 03 (закрито: CLOSED_EXPECTED_RED)

המודול LegacyDistance מוסיף את oldDistance(abs(tag(c)-tag(t))): המרחק ההיסטורי בין תגי היום המתוקנים של Patch 02. המסלול makeDiscovery03Context יוצר שני הקשרי Patch 02 עצמאיים — עבור יום החישוב ועבור יום היעד — ובודק רק את ה-status וה-phase שלהם לפני העברת התגים ל-Discovery03Dispatcher. אין שימוש ב-NormativeOracle בייצור ואין תיקון כרונולוגי בשלב זה.

ה-metrics וה-branchTrace הם תצפיתיים בלבד. קוד הייצור אינו קורא אותם כדי להחליט אם להמשיך; בדיקות Stage 6 בוחנות בנפרד את עקבות שני ההקשרים ואת בידוד המדדים. מטריצת Native מצופה להציג Expected RED ביחס למרחק הכרונולוגי הכולל abs(t-c)+1. Patch03 לא יתווסף לפני קבלת Discovery03.

## Етап 7 — Patch 03 (закрито: CLOSED_PASS)

Patch03Adapter зберігає історичний результат Discovery 03, порівнює його з abs(targetDay-calculationDay), замінює лише локальне значення за потреби й повертає виправлене значення +1. Історичні теги, legacy-вихід, status/phase та попередні маршрути збережені; metrics і branchTrace лишаються спостережними. Native Chapel 2.10.0 підтвердив 42/42, 26 історичних divergences і 16 controls; Stage 6 зберіг точний EXPECTED RED. Доказ на HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901, run 47415289854, artifact 15884921306.

## Інтеграція production weaving (окремий gate: PASS)

На тому самому HEAD перевірено checked production kernels, структуру 147/0, п'ять порівнянь calendarDate, API 7/0 і шість незалежних полів differential. Повний вибір має 45 довжин / 4244 символи, root 22470 bits, residual 0, total 1; SHA root/rank/word збігаються з незалежними references. Структура — 61.793 s / 235968 KiB; API — 61.359 s / 237544 KiB; обидва процеси в межах 240 s / 512 MiB. Цей gate окремий від семантичного приймання Stage 6/7.

## Етап 8 — Discovery 04 (закрито: CLOSED_EXPECTED_RED)

LegacyStoneMutation додає mutateStonesWrong, що послідовно змінює п'ять полів StoneState in-place. getStoneTableThroughLegacyBuilder зберігає seed у slot 1 і будує slots 2..46 через legacy mutator. makeDiscovery04Context проходить через прийнятий makePatch03Context, перевіряє лише status/phase та зберігає 46-рядкову таблицю. NormativeOracle залишається test-only; production-код його не імпортує. Stage 8 закрито як EXPECTED_RED: 46 рядків, 45 рядків розходяться з snapshot oracle, 224 різні поля; перший перехід має 4/5 розбіжностей. Native exit 1 очікуваний, runner exit 0, артефакт і маніфест перевірені. Stage 9 / Patch 04 — реалізовано окремий snapshot-адаптер; exact-head Native GREEN gate ще очікує перевірки.


## Етап 9 — Patch 04 (CLOSED_PASS)

Patch04Adapter зберігає `mutateStonesWrong` і викликає його на окремій копії рядка. До виклику створюється snapshot; після нього всі п'ять полів результату перезаписуються формулами, що читають лише snapshot. Новий `getStoneTableThroughPatch04Builder` формує окрему виправлену таблицю на 46 рядків. Історичний `getStoneTableThroughLegacyBuilder` і `discovery04StoneTable` залишаються незмінними.

`makePatch04Context` проходить через прийнятий Stage 8, перевіряє його status/phase і додає власну таблицю, межу, trace-подію та спостережну метрику. Metrics і branchTrace не беруть участі в семантичному рішенні. `NormativeOracle` залишається test-only і не імпортується production-кодом.

Приймання Stage 9: run 47496376142, Native job145600305896, Native step COMPLETED_SUCCESS; verify145600306135 SUCCESS. Exact source HEAD a2272b52cefea43f1e8301527291527f27440b8e/tree4861cb3a78e95e6cfa8f11aeb60d33364ef3eadc. Chapel2.10.0, 72 checks, Native exit0, runner0; artifact15921948645 SHA256 c6eb0593aa71d3e15359ce69e28523f9cb6115db8adb83cc66bf7725a46dc776, CRC/manifest7/7. Differential 46/46 rows, 230/230 fields, 0 mismatches; Stage8 scar preserved 45/224, row2=4/5. Stage1–8 regressions and canonical names lock passed. Run 47496376142 завершився COMPLETED/SUCCESS. Stage10 закрито як CLOSED_EXPECTED_RED на run47498620520; Native step та незалежний аудит прийняті. Overall run47498620520 лишається IN_PROGRESS лише на окремому research-only tail.


## Етап 10 — Discovery 05 (CLOSED_EXPECTED_RED)

Новий `LegacyHiddenDrops` зберігає коефіцієнти прихованих крапель у зворотному порядку та навмисно індексує їх без near/far-перекладача. `makeDiscovery05Context` проходить через прийнятий `makePatch04Context`, бере виправлену таблицю каменів Patch 04 і попередні лічильники з контекстів Stage 6–9, а потім зупиняється на окремій межі Stage 10. Фізичне зберігання семи значень лишається зворотним із відповідним accessor; це не виправляє помилку коефіцієнтів. `NormativeOracle` використовується тільки в тестах. Очікуваний результат: 6/7 розбіжностей та один центральний control на кожній із чотирьох пар. Stage 11 / Patch 05 не реалізовано.


## Етап 11 — Patch 05 (CI_QUEUED)

`Patch05Adapter.coeffForHidden(k)` перекладає near-first індекс через `LEGACY_HIDDEN_COEFF_REVERSED[8-k]`. `makeHiddenPatched` використовує ті самі accepted WorkCounts та 46-рядкову таблицю Patch04, додає п'ять каменів через checksum, застосовує SAVE і сім кроків grind з `hiddenStoneKind`. `buildHiddenWithBackwardStorage` зберігає результати у слотах 8-k; accessor `hiddenByNearness` зберігає near-first семантику. `makePatch05Context` додає лише окремі status/phase, trace і metric. Stage10 `discovery05HiddenStorage` залишається незмінним як історичний scar. Очікується GREEN differential 28/28 та незалежний Python oracle; Stage1–10 regressions і canonical names lock обов'язкові. Stage12 не відкрито.


## Stage 11 — Patch 05 (CLOSED_PASS)

`coeffForHidden(k)` reads `LEGACY_HIDDEN_COEFF_REVERSED[8-k]`; the patched outputs are stored separately in backward slots. The exact-head Native gate on HEAD `349395aa93c321598662b9a88ffdcdded03ebdd3` passed 140 checks, 28/28 normative patched values, and preserved the Stage10 scar (24 divergences / 4 controls). Independent Python differential, canonical names lock and production-oracle isolation passed. Artifact15924371432 SHA256 `350183c0af8c786c365cd514a940d1cc24048beb35577b51dafa88c09cd5909a`, ZIP CRC PASS, manifest7/7. The overall Native job remains in progress only on a separate research-only 4244 tail. Stage12 DISCOVERY06 is next; no Stage13 implementation is included here.


## Stage 12 — Discovery 06 (CLOSED_EXPECTED_RED)

Raw `legacyPrior` sees only visible `dropStore[i-back]`. The production proof is one valid probe i=2/back=1/slot1 containing corrected Patch05 hidden1. Three missing-history cases produce slots 0,-2,-6 with no value; no hidden fallback, `priorPatch`, or visible-drop grind is present. Expected gate: 3 EXPECTED_RED, 0 MATCH, independent Python audit, Stage1–11 regressions and canonical names lock.


## Stage 13 — Patch 06 (NOT_STARTED)

The next contract must preserve the raw visible-only `legacyPrior` scar from Stage12 and add a separate corrected `priorPatch` route. The precise canonical contract must be recovered before implementation. No visible-drop grind or later-stage logic is included at this point.


## Stage 12 — Discovery 06 (CLOSED_EXPECTED_RED)

Exact-head range-hardening run47501792899 on HEAD `19d5e0e065b4406914bfce56919484c7435b95d2` passed: 54 checks; valid prior slots1,3,43,45; missing slots0,-2,-6; Native1 expected, runner0; independent Python audit, canonical names lock, production-oracle isolation, ZIP CRC and manifest7/7 PASS. Artifact15924554846 SHA256 `967cd8106fa3758cbfb223d53614ada4d888a4639e7ed5bb841b0aeddc0dab54`. The helper's positive range is the full1..46 visible store. Stage13/Patch06 is next.


## Stage 13 — Patch 06 (IMPLEMENTED_CI_PENDING)

Added a separate `priorPatch` adapter. For positive `slot=i-back`, it delegates to the unchanged full-range `legacyPrior`; for nonpositive slots it computes `hiddenK=1-slot` and reads `hiddenByNearness(hiddenStore, hiddenK)`. The real Patch06 dispatcher probes all seven hidden indices and a positive visible-history slot. Stage12's raw visible-only missing-history scar is retained unchanged. The gate covers 28 hidden mappings across four fixed day pairs, positive slots1,3,43,45, Stage1–12 regressions and an independent Python oracle. No visible-drop grind or later-stage logic is included.
