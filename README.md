# Calendarul Pastafarian — J + română

Acest arbore continuă Stage 1 (Bootstrap) prin Stage 2 (DISCOVERY 01) al unei linii de implementare independente, pornite de la zero. Limbajul de programare al întregii linii este J, iar limba-sursă umană este româna.

## Scopul Stage 1

Stage 1 fixează catalogul de limbă-sursă, construiește referința normativă de test direct din specificația încorporată, pregătește infrastructura neutră a monstrului și definește un ham de test local. Stage 1 nu conținea defecte legacy sau patch-uri; Stage 2 introduce exclusiv restul istoric.

## Reguli de independență

Codul activ este derivat din specificația originală și din baza J Stage 1 acceptată. Documentația unei alte linii a fost consultată în timpul căutării istorice, dar nu este sursa codului sau testelor. Nu s-au copiat teste, fixture-uri, rezultate așteptate, tabele generate, urme sau hash-uri de la o altă linie. Referința normativă din `test/normative_reference.ijs` este scrisă pentru această linie exclusiv din specificația Stage 1.

## Rulare

Din rădăcina proiectului, cu un runtime J 9.7.x, finalizarea Stage 1 se face printr-o singură comandă:

```text
jconsole test/complete_stage01.ijs
```

Runnerul generează `test/stage01_fixtures.tsv`, execută suita locală și actualizează `DEVELOPMENT_STAGE.md` numai după succes. Generatorul folosește numai referința normativă J din această linie. Pentru detalii, vedeți `HANDOFF_STAGE_01.md`.

## Precizie numerică

Toate calculele normative folosesc întregi extinși J (`x`) și, unde este necesară o împărțire intermediară, operatori exacți care păstrează domeniul întreg/rational. Nu se folosește aritmetică în virgulă mobilă pentru decizii normative.

## Starea dezvoltării

Vezi `DEVELOPMENT_STAGE.md`. Etapele canonice 1–5 sunt acceptate; Stage 5 PATCH 02 este acceptat nativ, GREEN. Stage 6 DISCOVERY 03 implementat; verificarea nativă este în așteptare.

## Realiniere canonica Stage 2

Dupa auditul specificatiei originale, istoricul anterior este conservat la commit 842f6044b2689f20b39a28afad56be5da23c893e. Nu se ruleaza din nou v16/v17. Pentru noul DISCOVERY 01 se ruleaza separat generatorul de fixtures Stage 1, testele Stage 1 si test/stage02_discovery01_tests.ijs cu J9.7.1. Nu se foloseste complete_stage01.ijs, deoarece acesta rescrie starea etapei. Se cer trei RED normative si un control GREEN, cu martori si regresii GREEN. Stage 2 acceptat nativ: 63/63 regresii, 18/18 martori, trei RED intenționate și un control GREEN. Vezi DEVELOPMENT_STAGE.md. PATCH 01 este acceptat ulterior, GREEN.

## Stage 3 — PATCH 01

Pentru verificarea curentă, folosiți generatorul de fixtures, testele Stage 1 și `test/stage02_discovery01_tests.ijs`. Contractul normativ este neschimbat; toate cele patru aserțiuni trebuie să fie GREEN, iar martorii legacy rămân valizi. Data publică este NOT_INTEGRATED.

2026-11-28 — Stage 3 PATCH 01 ACCEPTAT nativ pe J9.7.1 Windows x64, runner v20. Sursa executată: 8adc978d973f01669ba45ef0243be94885457c62, tree 855d1eb71ef9d909aacfdaddbaaecfd1e5fa7537. Rezultate: 63/63 Stage1, 17 fixtures, 18/18 martori, 6/6 PATCH01, GREEN 0,1,2,3, zero RED; exit 0, receipt PASSED, stderr gol. CRC PASS, manifest 27/27 verificat independent; 21/21 blob IDs conform jurnalului runnerului (sursa nu este în arhivă). LAST_COMPLETED_STAGE=3. Data publică NOT_INTEGRATED. Stage 4 nu a fost început; nu se repetă v20.

## Stage 4 — DISCOVERY 02

Ipoteza greșită: eticheta zilei este întotdeauna 2 × distanța absolută față de Fundație. Modulul nou `src/stage04_eticheta_veche.ijs` păstrează exact această formulă, iar ruta publică introduce etichetele de calcul și țintă în context, la indicii 11 și 12, fără a modifica indexul SAVE. Oracolul de test și regresiile precedente rămân neschimbate. Pentru offseturile -2, -1, 0, +1, +2, rezultatele legacy sunt 4, 2, 0, 2, 4, iar cele normative sunt 4, 2, 1, 3, 5. Se cer controalele GREEN 0,1 și RED intenționate 2,3,4, 33 verificări Stage4 și toate regresiile anterioare. Nu există PATCH 02, nici integrarea datei publice. Execuția nativă încă nu a avut loc; LAST_COMPLETED_STAGE=3.

2026-11-28 — Stage 4 DISCOVERY 02 ACCEPTAT nativ în starea EXPECTED_RED, J9.7.1 Windows x64, runner v22. Sursa executată: 2d980a1021896b92b2d4a446517d140f3de1d820, tree b22be59a91400bb1ba7b1ed673bb110132cb807a. Rezultate recuperate fără o nouă execuție: results.zip SHA256=37907439d6dd8ed30e7e472fc9f2d9b6cf5712d2ad2953b65491ecbafee0721e; arhiva de recuperare SHA256=dfab6945d33968c25de10d654af3bdadeccd245a1dc0ee0d62ceab78bdec104a. CRC PASS pentru ambele, manifest 29/29 verificat independent, 23/23 blob IDs conform jurnalului runnerului (sursa nu este inclusă în rezultate). Stage1 63/63 și 17 fixtures, Stage2 18/18 și GREEN 0,1,2,3, Stage3 6/6, Stage4 33/33, GREEN 0,1 și RED intenționat 2,3,4; receipt PASSED, native=true, exit 0, stderr gol. LAST_COMPLETED_STAGE=4. Data publică NOT_INTEGRATED. Stage5 nu a fost început; nu se repetă v22.

## Stage 5 — PATCH 02

Învelișul `etichetaZiPatch02` apelează dispecerul legacy intact. Pentru ziua Fundației și zilele ulterioare adaugă 1; păstrează separat garda istorică de la Fundație. Ruta publică folosește învelișul, iar martorii istorici verifică în continuare valorile vechi. Se cer 33 verificări Stage4, cinci marcaje GREEN, zero RED, 20 verificări Stage5 și toate regresiile anterioare. Execuția nativă: ACCEPTAT GREEN; LAST_COMPLETED_STAGE=5. Data publică NOT_INTEGRATED. Stage 6 DISCOVERY 03 nu a fost început.

2026-12-02 — Stage 5 PATCH 02 ACCEPTAT nativ, runner v24, J9.7.1 j64 Windows. Sursa executată: 4db593a59e9f96bafad20bfe6a89cd4b5f666976, tree e828f7bd39989868abd21958c5928764b5975e31. Arhiva results(20261202-165924).zip SHA256=d92d07c6b3d9c3dc83ad21e8e5b7c0513bf1242221e5d7e7fe95b341f71f93ba; CRC PASS, 31/31 intrări manifest și 7/7 hash-uri de pachet verificate independent conform adjudecării din 2026-12-02; 25/25 Git blob IDs conform jurnalului runnerului. Receipt PASSED, native=true, exit 0, stderr gol. Stage1 63/63 și 17 fixtures; Stage2 18/18, GREEN 0–3; Stage3 6/6; Stage4 33/33, GREEN 0–4; Stage5 20/20; total 140/140, zero RED. Probe -js fără marker, fallback stdin cu marker J9.7.1. LAST_COMPLETED_STAGE=5/55. Nu se repetă v24. Data publică NOT_INTEGRATED. Următoarea etapă: Stage 6 DISCOVERY 03 exclusiv, după reconcilierea documentară; fără PATCH 03.

## Stage 6 — DISCOVERY 03

Ce s-a crezut: diferența absolută dintre etichetele zilelor este distanța calendaristică. Ce s-a descoperit: `distantaVeche` apelează etichetele active PATCH 02 și întoarce exact diferența absolută, fără increment sau corecție cronologică; referința normativă cere distanța cronologică plus unu. Dispecerul este conectat efectiv la ruta publică Bootstrap, la indexul 13 al contextului; indicii existenți rămân intacți. Pentru offseturile față de Fundație (0,0), (0,1), (-1,1), (-2,-1), (-2,1), (1,3), (1,-1), (0,2), legacy: 0,2,1,2,1,4,1,4; normativ: 1,2,3,2,4,3,3,3. Regresia verifică 74 martori (64 pentru cele opt perechi și 10 suplimentari), GREEN 1,3 și RED intenționat 0,2,4,5,6,7. Toate cele 140 verificări anterioare și 17 fixtures trebuie să treacă. Execuția nativă NU A AVUT LOC; LAST_COMPLETED_STAGE=5; Stage 6 NOT_ACCEPTED. Data publică NOT_INTEGRATED; fără PATCH 03.

2026-12-05 — Stage 6 DISCOVERY 03 ACCEPTAT nativ EXPECTED_RED, J9.7.1 Windows, v25, sursa 85c71aff0a77a16047ac34874195df3051f6ed60. results.zip SHA256=fb582b2b4c0872002710eaf60966a2d8a98b9541c33a4d5ae7c795140e8b93d0; CRC PASS, manifest 33/33, 28/28 blob-uri, 214/214 verificari si 17/17 fixtures, GREEN 1,3, RED intentionat 0,2,4,5,6,7, exit 0. LAST_COMPLETED_STAGE=6. Dovada istorica ramane intacta.

## Stage 7 — PATCH 03

Proprietarul a autorizat continuarea la Stage 7 la 2026-12-06. Conform 06-implementation-prompt.md (sectiunile 5, 9–12, anexa B), distantaPatch03 apeleaza dispecerDistantaVeche, calculeaza diferenta cronologica absoluta dintre zilele intregi exacte, suprascrie rezultatul legacy numai daca difera, apoi adauga 1. Modulul Stage6 ramane neschimbat. Ruta Bootstrap foloseste noul invelis, fara schimbarea indicilor contextului. Regresia Stage6 pastreaza martorii legacy si cere toate opt GREEN; 74 verificari, 140 anterioare si 17 fixtures neschimbate. Stage7 adauga 114 verificari (49 perechi x 2 +16 controale), total 328. Native NOT_RUN, Stage7 NOT_ACCEPTED, LAST_COMPLETED_STAGE=6. Data publica NOT_INTEGRATED; fara Stage8/main/merge/release.
