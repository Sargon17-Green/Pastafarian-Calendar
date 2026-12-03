# Arhitectura curentă — J + română

## Principii

Linia J + română pornește de la zero și păstrează o separare strictă între producție și referința normativă de test. Niciun fișier de producție nu încarcă test/normative_reference. Catalogul românesc este înghețat, iar deciziile numerice folosesc întregi extinși J.

## Straturile acceptate

- Stage 1: context per invocare, dispatcher neutru, validator, înveliș determinist de erori și metrici.
- Stage 2: restul legacy rămâne în src/stage02_rest_vechi.ijs.
- Stage 3: salvarePatch01 învelește dispecerul vechi și repară doar reziduul zero.
- Stage 4: etichetaZiVeche păstrează formula istorică greșită.
- Stage 5: etichetaZiPatch02 învelește eticheta legacy și introduce garda istorică de la Fundație; sursa legacy rămâne intactă.
- Stage 6: oldDistance păstrează ipoteza greșită despre diferența etichetelor și este conectată prin dispatcher și adapter la ruta reală.

## Contextul de producție

src/monster_base.ijs păstrează câmpurile de bază la indicii 0–10. Ruta din src/calendar_spaghetti.ijs adaugă eticheta zilei de calcul la indexul 11 și eticheta zilei țintă la indexul 12. Stage 6 adaugă distanța legacy la indexul 13, cu accessor dedicat monsterContextLegacyDistance. Contextul este nou pentru fiecare invocare; o invocare ulterioară nu modifică starea celei precedente.

Ordinea de încărcare în producție este: catalog, monster base, Stage 2 rest legacy, Stage 3 SAVE patch, Stage 4 day-tag legacy, Stage 5 day-tag patch, Stage 6 distance legacy. calendarDateSpaghettiBootstrap apelează calendarDistanceSpaghetti, care apelează dispecerDistantaVeche și oldDistance. oldDistance folosește exclusiv calendarEtichetaZiSpaghete pentru cele două etichete.

## Separarea oracle-ului

test/normative_reference.ijs rămâne test-only. El definește nr_workCounts, inclusiv distanța normativă 1+abs(targetDay-calculationDay). Codul Stage 6 nu apelează nr_workCounts și nu îl încarcă.

## Starea curentă

Stage 1–5 sunt acceptate; Stage 5 PATCH 02 a fost verificat nativ pe J9.7.1 Windows x64 cu 140/140 verificări cumulate, 17 fixtures, 25/25 blobs și zero RED. Stage 6 DISCOVERY 03 adaugă numai oldDistance și conectarea sa la ruta de producție. Starea așteptată a repository-ului este EXPECTED_RED: patru divergențe intenționate și un control MATCH. Nu există corecție PATCH 03. Verificarea nativă v25 așteaptă execuția. Calendarul public rămâne NOT_INTEGRATED.