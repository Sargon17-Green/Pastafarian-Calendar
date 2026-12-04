# Етап 8 — DISCOVERY 04: послідовна мутація п'яти каменів

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN
Status: IN_PROGRESS; EXPECTED_RED; PATCH04_NOT_IMPLEMENTED.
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
