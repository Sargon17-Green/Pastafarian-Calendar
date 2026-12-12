# Istoria dezvoltării monstrului spaghetti

## Stage 1 — Bootstrap

### Ce exista la început

Nimic. Linia J + română a fost pornită într-un arbore gol, exclusiv din specificația furnizată pentru această linie.

### Ce s-a construit

S-au introdus numai mecanisme generale, neutre: un context de invocare, un dispatcher de faze, un validator de bază, un înveliș determinist pentru erori, un registru de metrici și jurnalizare ne-semantică. Niciunul nu conține cunoaștere despre defectele legacy sau despre patch-urile 01–26.

S-a creat și referința normativă de test în J, separată de scheletul de producție. Referința nu este disponibilă ca fallback pentru producție.

### Catalogul de limbă-sursă

Catalogul românesc este înghețat în Stage 1. Ordinea semantică este definită exclusiv de `canonicalIndex`; textul românesc nu participă la sortare, rank, unrank, cache-uri semantice sau selecții.

### Stratul de monstru adăugat

Stratul adăugat este intenționat modest și neutru: context + dispatcher + validator + error wrapper + metrici. El este observațional sau structural și nu schimbă niciun rezultat normativ.

Nu există încă secțiuni pentru patch-uri. Ele vor fi adăugate numai atunci când etapele istorice respective vor avea loc.

## Stage 2 — DISCOVERY 01 — realiniere canonica

Specificația independentă originală, 06-implementation-prompt.md, 2026-08-26, fixează succesiunea DISCOVERY 01/PATCH 01. Ipoteza veche este că modulo obișnuit este SAVE; la M, 2M și 3M rezultă zero în loc de M, iar la M+1 rezultatul coincide. Producția păstrează restVechi, dispecerRestVechi și ruta calendarSalvareSpaghete; contextul public observă rezultatul, fără a pretinde integrarea datei. Nu există corecția PATCH 01. Aserțiunile normative sunt separate și se cer trei RED exacte și un control GREEN. Execuția nativă a confirmat starea EXPECTED_RED; DISCOVERY 01 este acceptat.

Istoricul anterior, inclusiv rezultatul nativ v17 (115/115), este păstrat integral prin părintele 842f6044b2689f20b39a28afad56be5da23c893e. Baza canonică activă este Stage 1 acceptat, 7c23a7e46b521adf2b52c42987366fb17aa901ee. Acceptarea istorică a rezultatelor nu este anulată; conformitatea ordinală a etapelor 2–4 a fost infirmată de specificație. Nu se introduc etape viitoare.

### Acceptare nativă

2026-11-28 — DISCOVERY 01 ACCEPTAT nativ, în starea intenționată EXPECTED_RED. Arhiva results(20261128-094801).zip, SHA256=12b2aee364bc300fed8ea8d5b4002a4b4ab009202aa638e2204d61e92a495818; CRC PASS; 27/27 înregistrări manifest verificate independent; patru loguri finale goale sunt în afara manifestului. Sursa executată: 4c93da154362e5f9ce0e9da4a9196760eb587a37, tree 048d84901bcd57bd7cffc7c6459663a4d5d89647; jurnalul runnerului confirmă 20/20 Git blob IDs (fișierele sursă nu sunt incluse în arhiva de rezultate). J9.7.1 j64 Windows; probe -js fără marker, fallback stdin reușit. 63/63 regresii Stage1, 17 fixtures, 18/18 martori Stage2, RED 0,1,2, control GREEN 3, receipt PASSED, exit 0. Contorizare independentă din stdout, stderr gol. Wrapper v19, runner intern v18. LAST_COMPLETED_STAGE=2. Etapa următoare: Stage 3 PATCH 01, păstrarea intactă a restVechi și a martorilor, strat suplimentar 0→M; nu a fost implementată. Data publică NOT_INTEGRATED. Nu se repetă v18/v19.

## Stage 3 — PATCH 01

Învelișul `salvarePatch01` cheamă dispecerul istoric, înlocuiește doar restul zero cu M și păstrează orice alt rest. Fișierul legacy rămâne intact. Ruta publică folosește noul înveliș; martorii istorici verifică dispecerul, iar aserțiunile normative neschimbate sunt obligatoriu GREEN. Execuția nativă este ACCEPTAT GREEN; Stage 3 este ultima etapă acceptată.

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

Proprietarul a autorizat continuarea la Stage 7 la 2026-12-06. Conform 06-implementation-prompt.md (sectiunile 5, 9–12, anexa B), distantaPatch03 apeleaza dispecerDistantaVeche, calculeaza diferenta cronologica absoluta dintre zilele intregi exacte, suprascrie rezultatul legacy numai daca difera, apoi adauga 1. Modulul Stage6 ramane neschimbat. Ruta Bootstrap foloseste noul invelis, fara schimbarea indicilor contextului. Regresia Stage6 pastreaza martorii legacy si cere toate opt GREEN; 74 verificari, 140 anterioare si 17 fixtures neschimbate. Stage7 adauga 114 verificari (49 perechi x 2 +16 controale), total 328. Starea istorică înaintea execuției native din 2026-12-08: Native NOT_RUN, Stage7 NOT_ACCEPTED, LAST_COMPLETED_STAGE=6. Data publica NOT_INTEGRATED; fara Stage8/main/merge/release.

2026-12-08 — Etapa 7 / PATCH 03 ACCEPTATĂ nativ, GREEN, în domeniul verificat. Revizia sursei testate: 863f94edbf8720e77381a2fab022e8b9d8de3a66; arbore: 6381bd9365e806825718e3c46aca04ef34cac625. Lansator v26 SHA256=de0ec03ba826bbb1736fcc79ebf65b234730c242e068d8aa2f7d725885bbfa95. Arhiva PC-BRANCH-J-ROMANIAN_STAGE07_V26_RESULTS_20261208-214452.zip, 21574 octeți, SHA256=21408db5d79e1de4fd4cc62ef01e962cae4f4a7e507adb45e7ff258a9d3740b4; CRC 41/41, manifest 35/35 verificat independent la adjudecare; patru jurnale finale goale în afara manifestului. J9.7.1 Windows x64, proba -js fără marcaj, intrarea standard validată. 30/30 obiecte Git confirmate de jurnalul lansatorului, nu prin recuperarea independentă a surselor din arhivă. 140 regresii ale etapelor 1–5, 74 verificări ale etapei 6 și 114 ale etapei 7: 328/328; 17/17 seturi de date de test; toate cele opt aserțiuni normative ale etapei 6 GREEN, marcaj final al etapei 7, zero RED, ieșire 0, toate fluxurile de erori goale, confirmare PASSED. Obiectul Job: limite de 2 GiB pentru proces și grup, plafon CPU 50%, vârf raportat 244305920 octeți conform jurnalului, nu măsurat independent. LAST_COMPLETED_STAGE=7/55. Data publică NOT_INTEGRATED. Nu se repetă v26; etapa 8 nu este începută și necesită extinderea explicită a domeniului. Fără integrare în ramura principală, fuziune sau publicare. Reconciliere documentară la 2026-12-09; dovezile anterioare rămân intacte.


## Etapa 8 — DISCOVERY 04 (autorizată la 2026-12-11)

Proprietarul a extins explicit domeniul numai la etapa 8. Baza documentară acceptată: a177a952ec85496371a02257a97e6b91f96e9fe6; sursa executată a etapei 7: 863f94edbf8720e77381a2fab022e8b9d8de3a66, 328 verificări și 17 fixtures. Specificația 06-implementation-prompt.md din 2026-08-26, secțiunile 5, 9–12, harta la linia 963, PATCH 04 la 685–691, APPENDIX A la 1819–1837 și descrierea mecanismului la 3507–3514: mutarea secvențială a celor cinci pietre folosește valorile tocmai actualizate. Implementat în src/stage08_pietre_vechi.ijs, conectat efectiv la contextul Bootstrap la indexul 14. Se păstrează SAVE și indicii 0–13. Tabel 46 x 5, aritmetică întreagă extinsă; rândul 2 legacy 378,1434,3780,9932,25047, normativ 378,1073,2375,6195,10493. Calcul matematic separat al celor două recurențe: egalitate exact la indicii liniari 0–5, divergență la 6–229 (6 GREEN, 224 RED intenționate); aceasta este predicție, nu execuție J. Testul J cere 472 verificări denumite (12 controale, 230 recurențe legacy, 230 comparații normative), în total 800 incluzând 328 regresii anterioare și 17 fixtures. Oracolul J din test/normative_reference.ijs rămâne intact și nu este folosit de producție. Nicio reparație PATCH 04, etapă 9, dată publică, fuziune sau publicare. STAGE08_NATIVE=NOT_RUN; STAGE08_ACCEPTANCE=NO; LAST_COMPLETED_STAGE=7; data publică NOT_INTEGRATED.

2026-12-12 — Etapa 8 / DISCOVERY 04 ACCEPTATĂ în starea EXPECTED_RED, în domeniul testat. Sursa executată: 0a4ab2cc3b4774cfab962db198ac1d2004f9619e, arbore b4b79951b9add0eaefa1b8d2197dd7f87f2706a8. Arhiva originală J_STAGE08_DISCOVERY04_V27_RESULTS.zip (25443 octeți) SHA256=b038f8d45c92cc9fafd7f40e595e8591544a8f840dc08c2efb5a8092bdb0f1a9, copie identică, CRC43/43, manifest37/37 și patru jurnale finale goale în afara manifestului. Lansator v27 33143 octeți SHA256=a52d59ac30585d729d3ef0af11a83dd335acc046373b11fd2c5fdfeca8948c40, ZIP intern 17839 octeți SHA256=85fcf0342bb06fb6dab4eb650ea43b660ed311f4d39720722a123f96fde00d88, CRC9/9, manifest8/8; lista de 32 blob-uri reconstruiește arborele exact, iar jurnalul execuției confirmă validarea lor la descărcare. Nu se pretinde recuperarea independentă a surselor din ZIP-ul de rezultate. Numărare din jurnalele originale: 63+24+33+20+74+114+472=800 aserțiuni distincte, 17 fixtures; etapa 8 are 230 recurențe legacy, 230 comparații normative, 12 controale; GREEN exact 0–5, RED intenționat exact 6–229, toate fluxurile de erori goale, marcaj final și exit0. Recalcularea matematică independentă a ambelor tabele 46×5 confirmă rândurile 2 și 46 și exact aceiași indici de egalitate/divergență. J9.7.1 Windows x64, fallback stdin valid; Job Object conform jurnalului: 2 GiB proces/grup, CPU50%, vârf raportat 261869568 octeți (nu măsurat independent). STAGE08_NATIVE=PASSED_EXPECTED_RED; STAGE08_ACCEPTANCE=YES; LAST_COMPLETED_STAGE=8/55. Documentație reconciliată fără modificarea codului ori a testelor, fără repetarea v27. Decizia 13 autorizează următoarea etapă 9 PATCH04 numai după această acceptare; nu a fost încă implementată în acest commit. Data publică NOT_INTEGRATED; fără main, merge sau release.
