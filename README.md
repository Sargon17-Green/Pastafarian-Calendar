# Calendarul Pastafarian — J + română

Aceasta este linia independentă de implementare în limbajul J, cu româna drept limbă-sursă umană. Catalogul limbii-sursă și referința normativă aparțin exclusiv acestei linii; nu se preiau teste, fixture-uri, rezultate sau hash-uri din alte implementări.

## Starea acceptată

Stage 1 Bootstrap, Stage 2 DISCOVERY 01, Stage 3 PATCH 01, Stage 4 DISCOVERY 02 și Stage 5 PATCH 02 sunt acceptate. Stage 5 a fost verificat nativ pe J9.7.1 Windows x64: 140/140 verificări cumulate, 17 fixture-uri, 25/25 blob-uri sursă, manifest 31/31, exit 0 și zero RED. Dovada este arhiva results(20261202-165924).zip, SHA256 d92d07c6b3d9c3dc83ad21e8e5b7c0513bf1242221e5d7e7fe95b341f71f93ba.

## Stage 6 — DISCOVERY 03

Stage 6 introduce ipoteza legacy greșită că distanța dintre două zile este diferența absolută dintre etichetele lor corectate:

`oldDistance(c,t)=|dayTag(c)-dayTag(t)|`

Referința normativă definește distanța inclusivă ca `1+|t-c|`. Funcția istorică este păstrată separat, apelată prin dispatcher și adapter în ruta reală de producție, iar rezultatul legacy este stocat în contextul invocării la indexul 13.

Probele acestei linii J sunt: F→F: 0 față de 1 (EXPECTED_RED); F−2→F+2: 1 față de 5 (EXPECTED_RED); F+2→F+5: 6 față de 4 (EXPECTED_RED); F−4→F−2: 4 față de 3 (EXPECTED_RED); F+1→F+2: 2 față de 2 (MATCH). Sunt așteptate patru divergențe și un control conform.

Stage 6 nu include corecția PATCH 03. Stage 6 Native QA v25 trebuie să confirme starea EXPECTED_RED, păstrând regresiile Stage 1–5 GREEN. Data publică rămâne NOT_INTEGRATED.

## Rulare

Runnerul Stage 6 Native QA v25 este fixat la commitul și tree-ul sursei din această etapă. Se rulează o singură dată pe Windows x64 cu J9.7.1; se returnează arhiva results.zip chiar și la eșec.