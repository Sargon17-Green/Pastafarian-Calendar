# Етап 8 — DISCOVERY 04: послідовна мутація п'яти каменів

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN
Status: CLOSED_EXPECTED_RED on exact HEAD ba449af8b3c5956a288760a14afc4f47ceeb05df; Stage 8 Native step completed SUCCESS. Stage 9 / PATCH 04 is separate and not implemented.
Base: 9d12944f78bed5f667cc13c0a6f4de87cadc5901.

## Канонічний контракт

Оригінальний `06-implementation-prompt.md`, розділ про камені та визначення Patch 04:
- `mutateStonesWrong(i,S)` змінює п'ять полів in-place; кожне наступне присвоєння читає вже оновлений стан;
- normative snapshot обчислює всі п'ять значень лише з копії `old`;
- Patch 04 має зберегти реальний виклик legacy на clone, а потім перезаписати всі п'ять полів із `old`; це належить Stage 9, не Stage 8.

Stage 8 відкриває лише legacy-поведінку й під'єднує її до реального builder. Він не виправляє її.

## Вхід і вихід

Початковий стан:
`[wheat=17, barley=29, salt=43, bitter=71, red=101]`.

Для кожного індексу `i=2..46` legacy mutator виконує послідовно:
```
w = SAVE(w*w + 3*b + i)
b = SAVE(b*b + 5*s + w_new)
s = SAVE(s*s + 7*m + b_new)
m = SAVE(m*m + 11*r + s_new)
r = SAVE(r*r + 13*w_new + m_new)
```

`getStoneTableThroughLegacyBuilder()` зберігає початковий рядок у slot 1, потім викликає саме `mutateStonesWrong` для кожного рядка 2..46 і повертає 46 рядків.

Нормативний test-only snapshot обчислює всі поля лише з `old`:
```
w' = SAVE(old.w*old.w + 3*old.b + i)
b' = SAVE(old.b*old.b + 5*old.s + old.w)
s' = SAVE(old.s*old.s + 7*old.m + old.b)
m' = SAVE(old.m*old.m + 11*old.r + old.s)
r' = SAVE(old.r*old.r + 13*old.w + old.m)
```

Для першого переходу `i=2`:
- snapshot: `[378, 1073, 2375, 6195, 10493]`;
- sequential legacy: `[378, 1434, 3780, 9932, 25047]`;
- рівно чотири з п'яти полів відрізняються. Усі значення менші за `M=2^127-1`, тому SAVE їх не згортає.

## Архітектура

- Додано `LegacyStoneMutation.mutateStonesWrong` і `getStoneTableThroughLegacyBuilder`.
- `makeDiscovery04Context) проходить через прийнятий `makePatch03Context), перевіряє лише попередні `status/phase` і зберігає 46-рядкову legacy-таблицю.
- Metrics і branchTrace лишаються спостережними; вони не керують маршрутом.
- `NormativeOracle` залишається test-only і не імпортується production-кодом.
- Не додаються `stonePatch`, snapshot correction, адаптер чи нормативний fallback.

## Вимірювані перевірки

1. Chapel 2.10.0; compile ≤240 s, Native ≤60 s, virtual-memory cap 4 GiB.
2. Точний перший перехід: 4/5 divergences і наведені вище п'ять значень.
3. Усі 46 рядків реального legacy builder порівнюються з `NormativeOracle.buildStones()` лише в тесті.
4. Ізоляція Stage 1–7: попередні status, phase, trace-prefix, metrics і Stage 6/7 outputs не змінюються.
5. Stage 1–5: 318/318; Stage 6: точний EXPECTED RED 42/42, 26/16; Stage 7: 42/42 PASS.
6. Canonical names lock PASS; accepted production weaving source remains byte-identical to exact accepted source on HEAD 9d12944.
7. Native executable має завершитися кодом 1 лише після маркера `STAGE_08_DISCOVERY_04_EXPECTED_RED=CONFIRMED` і причини `DISCOVERY04_EXPECTED_RED:`; runner має завершитися кодом 0.
8. Run/job/log/artifact/source SHA/tree/exit codes/manifest зберігаються. Неповний gate = NOT_ACCEPTED.

## Межі

- Stage 8 завершується у `CLOSED_EXPECTED_RED` лише після completed exact-head CI та незалежної перевірки artifact.
- Stage 9 / PATCH 04 не входить до цього commit.
- Немає main, merge, release або зміни canonical names.

## First CI attempt — runner preflight only, no Native execution

Run 47440508391 on exact HEAD 34ccc4e6dea97b6443c53c7ed4ad58ca2d94de72 failed at the Stage 8 runner step before `source.txt`, compiler capture or Chapel compilation. The outer workflow had created `chapel-stage08-native.log` inside the checkout with `tee`; the runner's clean-tree preflight correctly rejected that untracked file. The Native test did not execute. Failure artifact 15898470391, ZIP SHA-256 1bf2403915e2889ad2fc496b5321c83db1908ff0c1c57dc2fc9a4e81159d1ec1, contains only the outer log, runner.exit=1 and manifest. This is a harness-path defect, not an algorithmic result.

The workflow fix writes the outer log to `RUNNER_TEMP` and keeps the clean-checkout guard intact. A new exact-head CI run on the harness-fix commit is required; the failed attempt is not retried on the same SHA.

## Second CI attempt — late clean-tree check, still no Native execution

Run 47441159978 on exact HEAD c4f09662b704063e804da7c365b96b3488692292 again stopped before `source.txt` and compilation. The outer Stage 8 log was correctly moved to `RUNNER_TEMP`, but the runner's late `git status --porcelain` check saw legitimate untracked evidence logs and release metadata created by earlier Stage 1–7 workflow steps. Native did not execute. Artifact 15899006264, SHA-256 8ea4e4adc0c90ed15ce13a4cb8a91c2a8d5a459b4efff282fab994c42add7d34, contains only the outer log, runner.exit=1 and manifest.

The corrected design performs the full clean-checkout assertion immediately after checkout, before any generated evidence exists. The Stage 8 runner retains both tracked-diff guards but no longer rejects the expected workflow-generated untracked logs. Evidence remains outside the checkout.

## Exact-head acceptance evidence

Run https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47441727944; exact checkout ba449af8b3c5956a288760a14afc4f47ceeb05df; source tree 1656148c0d8fd6b13a50d0a581e3043417abb156.
- Native job: 145420898032; the Stage 8 execution step completed SUCCESS. The job itself remains IN_PROGRESS only on later independent research-only probes; no overall workflow SUCCESS is claimed.
- Stage 1–8 execution steps completed SUCCESS; verify job 145420898210 SUCCESS; GMP research job 145420897701 SUCCESS.
- Chapel 2.10.0; 30 Stage 8 checks; 46 rows; 45 divergent rows; 224 differing fields; row 2 has 4/5 differences.
- Native exit 1 is the intentional expected-red result; runner exit 0; exact marker present.
- Artifact 15897407812; ZIP SHA-256 be63ac7d01f606a492c29cb4b463142099806c5054bc43050ea720482a124105; CRC valid; manifest 7/7; SOURCE_HEAD/tree exact; compiler 2.10.0; canonical names lock and production-oracle isolation PASS.
- Stage 6 and Stage 7 artifacts on the same HEAD were independently downloaded and verified: 15898952462 / 70beeda62b79e90373e8fc6e4c0b048533ab0ce1b9361094a6eafaf043cc65f4; 15898732835 / ab7e109ef518cc4e66523b019bd88a57dcc203cb40cf784dc956dbcac722078b. Both CRC/manifests valid and runner exit 0.
- The accepted production weaving source/gates remain unchanged; the exact-head preservation step passed.

Stage 8 is closed as EXPECTED_RED. No snapshot correction, `stonePatch`, Stage 9 or Stage 10 code is included.
