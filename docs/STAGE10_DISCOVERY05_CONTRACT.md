# Етап 10 — DISCOVERY 05: зворотні коефіцієнти прихованих крапель

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: ced2d6ba8fc6bbb61959203cb10b6bceea175ec3  
Status: CLOSED_EXPECTED_RED  
Дозвіл власника: отримано 2026-12-05
Implementation HEAD: 4d73654272df7fd17e9157e6d1486463b3619d8d
Exact-head CI run: 47498620520 (IN_PROGRESS; verify job SUCCESS, Native job running)
Exact-head CI run: 47498267118 (IN_PROGRESS; Native job is still in package setup, Stage10 step pending)

## Канонічне зіставлення

Оригінальне джерело: `06-implementation-prompt.md`, розділ 3 «Приховані краплі: масив записаний у зворотному порядку й обгорнутий перекладачем індексів», а також карта 55 етапів: Stage 10 = DISCOVERY 05, Stage 11 = PATCH 05.

Нормативний порядок коефіцієнтів для k=1..7:

| k | A | B | C | D |
|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 6 | 8 |
| 2 | 5 | 7 | 10 | 12 |
| 3 | 7 | 10 | 14 | 16 |
| 4 | 9 | 13 | 18 | 20 |
| 5 | 11 | 16 | 22 | 24 |
| 6 | 13 | 19 | 26 | 28 |
| 7 | 15 | 22 | 30 | 32 |

Історичні таблиці збережені у зворотному порядку:
- A = [15,13,11,9,7,5,3]
- B = [22,19,16,13,10,7,4]
- C = [30,26,22,18,14,10,6]
- D = [32,28,24,20,16,12,8]

Stage 10 навмисно читає рядок `k` безпосередньо для near-first `k=1..7`; він не застосовує виправний переклад індексу `8-k`. У результаті центральний рядок k=4 симетричний і є одним control. Решта шести рядків мають відрізнятися. На цьому етапі не можна додавати виправлення Patch05.

## Реальний маршрут і стан

`makeDiscovery05Context` викликає прийнятий `makePatch04Context`, перевіряє лише його status/phase та зберігає всі попередні значення контексту. WorkCounts збираються з прийнятих попередніх результатів:
- action = тег дня розрахунку зі Stage 6 (результат Patch02)
- target = тег дня цілі зі Stage 6 (результат Patch02)
- distance = виправлена відстань Stage 7 (abs(target-calculation)+1)
- connection = action + target
- direction = 1 якщо target<calculation, 2 якщо рівні, 3 якщо target>calculation

Обчислення прихованої краплі використовує 46-рядкову таблицю каменів Patch04. Для кожного k:
1. Почати з action + A[k]·target + B[k]·distance + C[k]·connection + D[k]·direction.
2. Додати п'ять значень каменів із рядка k.
3. Застосувати SAVE.
4. Для grind 1..7 застосувати SAVE(x² + 3x + selectedStone + grind), послідовність каменів: wheat, barley, salt, bitter, red, wheat, barley.

Сім результатів фізично зберігаються у слоті 8-k і читаються відповідним accessor `hiddenByNearness`. Цей порядок зберігання не є очікуваним дефектом; дефект — незмінене зворотне читання коефіцієнтів.

Виробничий код не імпортує `NormativeOracle`. Test-only reference може викликати `NormativeOracle.buildHiddenDrops`; незалежний Python oracle має самостійно побудувати snapshot stones і всі сім значень прихованих крапель.

## Вимірюваний expected-red gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; обмеження віртуальної пам'яті 4 GiB.
- Чотири фіксовані пари:
  1. (F, F+1)
  2. (F+2, F-3)
  3. (F+12345, F+67890)
  4. (F, F)
  де F=-15055671.
- Сім прихованих значень на пару; рівно 6/7 відрізняються від нормативного порядку коефіцієнтів, k=4 — єдиний control.
- Сукупний незалежний аудит: 28 значень, 24 розбіжності, 4 controls.
- Перевірити ізоляцію маршруту: таблиця Stage8 legacy, таблиця Stage9 Patch04, попередні status/phase, trace prefix та metrics не змінюються.
- CI запускає регресії Stage1–9 та canonical names lock на точному новому HEAD.
- Native exit 1 очікується лише після всіх перевірок і точного expected-red marker; runner exit 0 можливий лише після успіху незалежного Python-аудиту.
- Зберігати evidence, compiler, source HEAD/tree, logs, differential output, runner exit та SHA-256 manifest і в разі помилки.

## Межі

Stage 10 додає лише DISCOVERY05. Він не додає `coeffForHidden`, не виправляє зворотні коефіцієнти й не реалізує Stage11/PATCH05. Без Stage12, main, merge, release, змін canonical names або імпорту production-oracle.


## Перша спроба exact-head CI

Run 47498267118 на HEAD 87692b8e7e8a6b3a9ac17cb4f420fcb8a97f9bea: verify job SUCCESS; Stage1–9 Native кроки SUCCESS; Stage10 compile зупинився до запуску Native. Артефакт15923397610 SHA256 56bd1f4936e3a2956035d72f50a682d8b27f2b78279663e41e5c30a184b17ae5; runner.exit=1. Причини — зарезервований ідентифікатор `index` у двох тестових функціях і зайва закривальна дужка після однорядкового циклу. Native NOT_RUN; це не алгоритмічний результат. Виправлено лише тестовий синтаксис; потрібна одна автоматична перевірка нового HEAD.


## Повторний exact-head запуск

Після вузького виправлення синтаксису тестів створено новий HEAD `4d73654272df7fd17e9157e6d1486463b3619d8d`. Run `47498620520`: verify job145607321195 COMPLETED/SUCCESS; native-stage01 job145607321470 IN_PROGRESS; Stage10 Native крок ще очікує попередні регресії. Stage10 не прийнято до завершення точного Native та незалежного аудиту.



## Приймання Stage 10

Exact code HEAD: `4d73654272df7fd17e9157e6d1486463b3619d8d`; tree: `e7d2cbf4741cad05f76f5ede59985cabde99cfa7`; run `47498620520`; Native job `145607321470`; Stage10 execution step COMPLETED/SUCCESS. Verify job145607321195 SUCCESS; GMP research job145607321385 SUCCESS. Native job/run overall remains IN_PROGRESS only on later research-only tail; no overall workflow SUCCESS claim.

Artifact15923976459 SHA256 `b68e14294030b3c928d66c4269e58cbfeaef8842cabb6c6ca659facbf553e893`; downloaded ZIP SHA matches API digest; CRC PASS; inner manifest7/7; source HEAD/tree exact. Chapel2.10.0; 124 checks; Stage1–9 regressions SUCCESS; canonical names lock PASS; production oracle isolation PASS. Native exit1 expected; runner exit0. Independent recomputation: four cases, 28 values, 24 divergent and 4 controls. Stage10 is CLOSED_EXPECTED_RED. Stage11/PATCH05 is tracked separately; this Stage10 contract does not include its correction.
