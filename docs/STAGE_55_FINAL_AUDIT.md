# Etap 55 — końcowy audyt i natywna weryfikacja

## Cel

Etap 55 jest ostatnim etapem linii MATLAB + polski. Nie dodaje nowej semantyki kalendarza i nie powinien modyfikować kodu produkcyjnego, chyba że rzeczywista weryfikacja ujawni konkretny błąd.

Punktem wejścia jest stan po Etapie 54, w którym `calendarDateSpaghetti` jest już podłączony do `pastafari.finalMonsterIntegration`.

## Warunek zamknięcia

Samo statyczne przygotowanie plików nie zamyka Etapu 55.

Do zamknięcia wymagany jest rzeczywisty natywny przebieg MATLAB-a:

```matlab
addpath('tests');
run_stage55_final_audit
```

Audyt musi zakończyć się markerem:

```text
STAGE_55_FINAL_AUDIT_PASS
```

oraz utworzyć:

```text
logs/STAGE_55_MATLAB_RUN.log
```

Dopiero po sprawdzeniu tego logu można wykonać małą deltę zamykającą, która ustawi `LAST_COMPLETED_STAGE=55`, `STAGE_55_COMPLETE=YES_NATIVE_PASS` i `MATLAB_RERUN_REQUIRED=NO`.

## Zakres

Końcowy audyt:

- wymusza ciężki Stage 54 differential względem niezależnego oracle,
- uruchamia łańcuch wcześniejszych regresji,
- sprawdza kompletność plików etapów 1–55,
- sprawdza reprezentatywne artefakty PATCH 01–26,
- skanuje całą produkcję pod kątem niedozwolonej zależności od `normative_oracle`,
- sprawdza, że metadane nie deklarują przedwcześnie ukończenia Etapu 55,
- sprawdza, że README opisuje rzeczywisty stan po integracji.

## Stan przed uruchomieniem

Przed natywnym PASS prawidłowe metadane to:

```text
CURRENT_STAGE=55
CURRENT_KIND=FINAL_AUDIT_CANDIDATE
LAST_COMPLETED_STAGE=54
STAGE_55_COMPLETE=NO_AWAITING_NATIVE_FINAL_AUDIT
MATLAB_RERUN_REQUIRED=YES
```

Jest to stan celowy. Nie należy zmieniać go na ukończony na podstawie samego audytu statycznego.

## Zgodność regresji historycznych z wejściem końcowym

Przed końcową weryfikacją poprawiono **28 przestarzałych asercji** w 27 plikach testów: Etap 1 (dwa przypadki) oraz parzyste Etapy 2–52 (po jednym przypadku). Dawniej wymagały błędu `Pastafari:Bootstrap:NotImplementedYet`, mimo że po Etapie 54 publiczne `calendarDateSpaghetti` ma zwracać datę, a nie zatrzymywać się na szkielecie.

Każdy z tych przypadków wywołuje teraz testowy `assert_public_calendar_entry_contract`. Sprawdza on walidację dokładnych wejść, zachowanie liczb w kontekście i faktyczne odrzucenie `NaN` przez publiczną funkcję. Ponadto kontroluje podłączenie produkcyjnego `finalMonsterIntegration` i brak starego wyjątku. Nie symuluje wyniku kalendarza i nie przechwytuje jego prawdziwego ciężkiego testu.

`run_stage55_final_audit` wykonuje wstępny przegląd tych 28 miejsc i emituje `STAGE_55_PUBLIC_ENTRY_REGRESSION_AUDIT_PASS`. To tylko bramka statyczna. **Rzeczywisty wynik całego kalendarza** nadal musi zostać obliczony natywnie i porównany z niezależnym oracle w ciężkim `run_stage54_tests`.

Nie wykonano nowej natywnej próby MATLAB tylko przez przygotowanie tej poprawki. Metadane Etapu 55 pozostają w stanie `NO_AWAITING_NATIVE_FINAL_AUDIT` aż do rzeczywistego PASS.

## Automatyczna natywna próba na GitHub Actions

Workflow `.github/workflows/matlab-stage55-native.yml` uruchamia natywne MATLAB R2026a na hostowanym przez GitHub systemie Ubuntu dla gałęzi `MATLAB+Polski`. Repozytorium jest publiczne: akcje MathWorks `setup-matlab@v3` i `run-command@v3` obsługują w tym trybie automatyczne licencjonowanie MATLAB-a, bez dodawania prywatnych kluczy do repozytorium.

Zmiana testów, kodu lub pliku workflow uruchamia pełny audyt Stage 55. Zadanie ma ograniczenie 180 minut. Krok `upload-artifact@v4` zachowuje `logs/STAGE_55_MATLAB_RUN.log` również po niepowodzeniu testu, jeśli plik powstał. Weryfikacja wykonuje oryginalne `run_stage55_final_audit` i **nie używa zastępczego oracle**.

Sukces workflow nie aktualizuje automatycznie `LAST_COMPLETED_STAGE`. Zamknięcie wymaga sprawdzenia, że log dotyczy właściwego commit SHA, zawiera wszystkie wymagane markery PASS, a różnice semantyczne i regresje zostały faktycznie zweryfikowane. Przed uzyskaniem takiego wyniku Stage 55 pozostaje otwarty.

## Code Analyzer preflight (MATLAB native)

Before Stage 54 heavy tests, Stage 55 runs `run_stage55_code_analysis` over all `src/` and `tests/` MATLAB files (including `tests/oracle/`). It uses MathWorks `codeIssues` with factory settings, requires at least 150 analyzed files, and fails on any `Severity=error` diagnostic. All reported diagnostics are included in the Stage 55 failure report and the artifact log, up to the first 100 errors. This is a syntax/static-analysis gate, not a substitute for native semantic and differential verification.

## Diagnostyka czasu wykonania (bez pomijania obliczeń)

Native run `39494750458` wykonał pełne regresje 1–53 i statyczny test Etapu 54, po czym hostowany runner otrzymał sygnał shutdown podczas ciężkiej produkcyjno-oracle'owej kontroli. Nie ma w tym wyniku PASS dla differential ani potwierdzonego błędu obliczeń.

Kolejne przebiegi pod `PASTAFARI_STAGE54_DIAGNOSTICS=1` emitują znaczniki przed i po wywołaniu produkcji i testowego oracle, a produkcja raportuje liczbę rzeczywiście obliczonych odstępów bram co 64 kroki i upływ czasu. Licznik jest tylko obserwacyjny. Nie zmieniono źródeł danych, formuł, kolejności ani zakresu testów. Jeżeli bieg zostanie przerwany, log GitHub Actions pokaże ostatni ukończony fragment bez fałszywego PASS.

## Dalsza diagnostyka (runda 39545208545)

Natywne regresje 1–53 przeszły. Ostatnie znaczniki: `STAGE_54_YEAR_CHAIN_READY GATES=22 SECONDS=386.572`; następnie hostowany runner został wyłączony bez błędu MATLAB podczas tworzenia struktury roku. Instrumentacja diagnostyczna wewnątrz `buildYearStructure` odróżnia teraz etapy sauce, partition, month lengths i whole-month weaving. `WholeMonthWeavingFamily` raportuje też liczbę stanów DAG w przebiegu w przód i w tył. Warunek środowiska `PASTAFARI_STAGE54_DIAGNOSTICS=1` zachowuje całą pracę, bez limitowania stanów czy zmiany wyniku.


## תוצאת הרצה וסגירה — 2026-11-29

האודיט הנוכחי הסתיים בהצלחה בהרצת MATLAB R2026a:

- Run: 46127812094; Job: 140926190876.
- Branch: MATLAB+Polski; source SHA: 341927541dccc940bfc5e2b4073c21c647261278.
- Run/job: completed/success.
- MATLAB: 26.1.0.3346908 (R2026a) Update 5.
- Artifact: 15257835751; ZIP SHA-256: 66a1b65e47f24bb3e20c45c4fb3b7c69c6d92c056a89f18e809b16f52a9d6504.
- STAGE_55_MATLAB_RUN.log: 357600 bytes; SHA-256: e1301f95fc194ee04410fc33b0ae8639def6c38749c06fd10796b9b5eef97e9e.

הלוג מכיל את STAGE_54_HEAVY_DIFFERENTIAL_PASS, STAGE_54_TESTS_PASS, STAGE_55_RECURSIVE_REGRESSIONS_PASS, STAGE_55_STAGE_INVENTORY_PASS, STAGE_55_PRODUCTION_ORACLE_ISOLATION_PASS, STAGE_55_PATCH_01_26_INVENTORY_PASS, STAGE_55_METADATA_CANDIDATE_PASS, STAGE_55_README_STATE_PASS, STAGE_55_REPOSITORY_AUDIT_PASS, STAGE_55_NATIVE_VERIFICATION_PASS ו־STAGE_55_FINAL_AUDIT_PASS.

הריצה בוצעה על source SHA 341927. השוואת Git עד HEAD QA הנוכחי f1350d4e1a847e78d1da3e29b4dd93149c205df7 הראתה שהקומיטים המאוחרים שינו QA/docs/workflow בלבד; לא השתנו src, tests, README, DEVELOPMENT_STAGE, מסמך האודיט הסופי או workflow האודיט. לכן תוצאת ה־Native חלה על קוד הייצור וחוזה האודיט הנוכחיים.

ראיות משלימות:
- Root dual-counter: run 45512084654, artifact 14976925341, SHA-256 5a9d9661f0dc87880eab0291b637735ca9121827e213c92a234c3556816d2905.
- Full-prefix inverse rank: run 45686680226, artifact 15057540500, SHA-256 8863bb2ae94e3ffb1425d43156d868074bf8d1837937f87b08d3df575039fc5e.
- Polish source-rank/cutlet/catalog oracle: run 45691066424, artifact 15059375443, SHA-256 2b4088f0c4bb4556294da634226b3131436089b99b3cee11abec46073482782d; כל 26 קובצי המקור שבמניפסט נשארו זהים ב־HEAD הנוכחי.
- Full public soak: run 46300287877, artifact 15329137026, SHA-256 9749f752d804c52315ce5bfbfc22f372085933827f570ef972edc254769d9995; סקירה עצמאית לאחר הריצה PASS. המועמד נשאר QA בלבד ולא אומץ לייצור.
- Cross-engine projection soak: run 46315053773, artifact 15331501879, SHA-256 1af43a7171991bfea3db1e907ab280261265e635a340e0a44e765149313a938f; 24 ריצות Native, 101856 שורות bytewise ו־48 בדיקות שליליות. היקפו PATCH25 projection בלבד.

לאחר אימות הלוג והראיות, מטא־נתוני הסגירה עודכנו ל־LAST_COMPLETED_STAGE=55, STAGE_55_COMPLETE=YES_NATIVE_PASS ו־MATLAB_RERUN_REQUIRED=NO. זהו סיום Stage55 בלבד: אין Stage56, אין merge/main ואין release. מועמד Mersenne-127 ו־Gate cache לא אומץ לייצור.
