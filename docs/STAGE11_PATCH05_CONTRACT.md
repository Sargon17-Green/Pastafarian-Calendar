# Етап 11 — PATCH 05: переклад індексу прихованих коефіцієнтів

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: e40efe736f0355531b7ff0ea4ea3c20b753dda8d
Attempt 1 HEAD: ea6618737215c74ce53814b2c902858fff71759a (run47499354138: compile syntax failure)
Attempt 2 HEAD: d28d61f9f4dc50c21918739308c8ad8164f07e2c (run47499655366: compile syntax failure)
Accepted code HEAD: 349395aa93c321598662b9a88ffdcdded03ebdd3; tree 66a84146de689f8c219811f572c39f8453712bd2
Exact-head CI run: 47499977348 (Stage11 step COMPLETED_SUCCESS)
Status: CLOSED_PASS  
Попередній етап: Stage10 DISCOVERY05 CLOSED_EXPECTED_RED

## Канонічний контракт

Оригінальне джерело: `06-implementation-prompt.md`, розділ 3. Patch05 додає:
- `coeffForHidden(k)`: повертає `LEGACY_HIDDEN_COEFF_REVERSED[8-k]`; k=1 — найближча крапля, а legacy[1] відповідає найдальшій.
- `hiddenStoneKind(grind)`: послідовність wheat, barley, salt, bitter, red, wheat, barley. Реалізація вже існує в Stage10 і не змінюється.
- `makeHiddenPatched(k, counts, stones)`: обчислює corrected hidden value з виправленими коефіцієнтами.
- `buildHiddenWithBackwardStorage`: записує `patchedHidden[8-k]`.
- `hiddenByNearness`: зчитує `storage[8-k]`; accessor із Stage10 повторно використовується без змін.

## Обчислення

Для кожного k=1..7:
1. Взяти A/B/C/D із зворотної legacy-таблиці за індексом 8-k.
2. Обчислити action + A·target + B·distance + C·connection + D·direction.
3. Додати п'ять каменів рядка k.
4. Застосувати SAVE.
5. Виконати сім кроків SAVE(x² + 3x + stones[k][hiddenStoneKind(g)] + g).

WorkCounts та 46-рядкова таблиця каменів походять із прийнятого Stage10/Stage9 context. Production code не імпортує `NormativeOracle`. Stage10 `discovery05HiddenStorage` залишається незмінним; corrected output зберігається окремо у `patch05HiddenStorage`.

## Вимірюваний GREEN gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; VM cap 4 GiB.
- Ті самі чотири фіксовані пари Stage10: (F,F+1), (F+2,F-3), (F+12345,F+67890), (F,F), F=-15055671.
- Для кожної пари всі 7 patched values мають збігтися з test-only `NormativeOracle.buildHiddenDrops`: 28/28.
- Stage10 legacy route має зберегти 6/7 розбіжностей та центральний k=4 control у кожній парі: 24/28 divergences, 4 controls.
- Native route isolation: status/phase boundary, trace prefix, metrics, Stage8 legacy table, Stage9 Patch04 table, Stage10 legacy storage та попередні outputs не змінюються.
- Незалежний Python oracle перебудовує snapshot stones і обчислює corrected та legacy arrays самостійно.
- CI запускає regressions Stage1–10 і canonical names lock на exact HEAD.
- Native exit0; runner exit0; artifact з compiler, source HEAD/tree, logs, differential, exit codes та SHA-256 manifest.

## Межі

Це лише Stage11/PATCH05. Не відкривати Stage12 у межах цього commit. Без змін Stage10 legacy code, NormativeOracle production import, canonical names, main, merge або release.


## Перша спроба exact-head CI

Run47499354138 на HEAD `ea6618737215c74ce53814b2c902858fff71759a`: Stage1–10 regressions SUCCESS; Stage11 compile зупинився до Native через пропущене `do` у single-statement loop у testRouteIsolation. Артефакт15924231263 SHA256 `f02938d256234a2f785c93840bf243a0ea1e916fa1f71a5ef4204327da46077d`, CRC PASS, runner1; canonical names lock та production-oracle isolation PASS. Native NOT_RUN. Виправлено лише синтаксис тесту; новий exact-head запуск потрібен.


## תיקוני harness — שני ניסיונות compile

Attempt 1 נכשל לפני Native בשל missing `do` בלולאת שימור Stage10. Attempt 2 תיקן זאת, אך נכשל לפני Native משום שלולאת metrics השתמשה ב-`do` ובכל זאת נסגרה ב-`}`, מה שגרם ל-parser cascade. תוקן כעת opener של לולאת metrics ל-`{`. שני הכשלים הם בקובץ הבדיקות בלבד; אין תוצאה סמנטית של Stage11 משני הניסיונות. נדרשת ריצת exact-head חדשה.


## Третій exact-head запуск

Після переведення всіх однорядкових циклів у testRouteIsolation на явні блоки створено HEAD `349395aa93c321598662b9a88ffdcdded03ebdd3`. Run47499977348 IN_PROGRESS: verify145611564297 SUCCESS; native145611564608 та GMP145611564663 IN_PROGRESS на етапі завантаження Chapel. Stage11 Native ще не виконувався; результат не заявляється.


## קבלת Stage 11 — ראיות exact-head

Run47499977348 על HEAD `349395aa93c321598662b9a88ffdcdded03ebdd3` / tree `66a84146de689f8c219811f572c39f8453712bd2`:
- verify job145611564297 SUCCESS; gmpy2 job145611564663 SUCCESS.
- Native job145611564608: כל שלבי Stage1–11 הושלמו SUCCESS; ה-job נשאר IN_PROGRESS רק על זנב מחקרי נפרד של 4244, שאינו חלק משערי Stage11.
- Stage11 Native step SUCCESS; Chapel2.10.0; 140 checks; Native exit0; runner exit0.
- Patched output 28/28 תואם test-only normative oracle; Stage10 legacy scar נשמר: 24 divergences ו-4 controls.
- Independent Python audit: `STAGE_11_DIFFERENTIAL_RESULT=PASS`.
- Canonical names lock ו-production-oracle isolation PASS.
- Artifact15924371432 SHA256 `350183c0af8c786c365cd514a940d1cc24048beb35577b51dafa88c09cd5909a`; ZIP CRC PASS; inner manifest7/7; SOURCE_HEAD/tree תואמים.

Stage11 נסגר כ-`CLOSED_PASS`. אין לטעון שה-workflow כולו הסתיים; הזנב המחקרי נשאר נפרד. Stage12 DISCOVERY06 הוא השלב הבא לפי המפה המקורית.



## Stage 11 acceptance evidence

Exact code HEAD `349395aa93c321598662b9a88ffdcdded03ebdd3`; tree `66a84146de689f8c219811f572c39f8453712bd2`; run `47499977348`; Native job `145611564608`; Stage11 step COMPLETED/SUCCESS. Verify145611564297 and GMP145611564663 SUCCESS. Native job/run overall remains IN_PROGRESS only on independent research-only tail; no overall workflow SUCCESS claim.

Artifact15924371432 SHA256 `350183c0af8c786c365cd514a940d1cc24048beb35577b51dafa88c09cd5909a`; ZIP CRC PASS; manifest7/7; source/tree exact. Chapel2.10.0; 140 checks; Native0; runner0; patched28/28; Stage10 scar24/4; independent Python recompute PASS; canonical names lock and production-oracle isolation PASS. Stage11 CLOSED_PASS. Stage12 is a separate Discovery06 stage.
