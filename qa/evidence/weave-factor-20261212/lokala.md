# Logo + Ido, Stadio 2 — QA izolita

## Fonti e medio

Bazo ante la laboro `beb4cfbc7198223c18b5e2198001924bc2715732`. La modulara kandidato, la modelo e la oraklo esas en `d28103950be0809f86792ac334214163a9163563`. La testo dil trairo uzas la dosieri `qa/logo_weave_factor_walk*` di la sama commit kam ca dokumento. La kalkulo ne bezonas hardkodita vorto o listo di la elektenda etiketi.

La diagnostiko ASK(4,32) venas de run 48963105406, job 150596640949, SHA `8b2a3346d89e45b859f1009793d6f765690aadd6`, artifakto 16612655748, ZIP SHA256 `9b06d4cb3311fb7f563abca6cca6f6fbeb7740fd4f99839c0560dc2363fb8b52`. CRC e la 96 elementi di la quar manifesti konkordis. La BI-dosiero di la sama artifakto havas SHA256 `3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7`. La kontrolilo refuzas altra BI-verso.

Lokala UCBLogo 6.2.5, fonto `a0215433f07384e4c42fe247525867f11e6f32f7`, GCC -O2 -std=gnu17, konfiguro manuala sen grafiko kun libtinfo. SHA256 dil lokala exekutilo `df6b0008dee1d8fc3d23970ff72804be06d3526b7512db766fa83927183d2005`. Node v24.24.0, Python 3.12.16. La lokala konstruo diferas de la autoconf-konstruo di CI. La mezuri di RSS esas en KiB, la tempo en sekundi.

## Pruvo dil redukto

Numerizite de 0 en host, de 1 en Logo, la etiketi havas ordonita unesma e lasta apari. Inter la ja apertita, ne fermita etiketi, posez S_j egala a la sumo di resti til j, R egala a la sumo di omna tala resti. La nombro di ordini di ca R literi esas W = prod_j C(S_j−1, r_j−1). Dum inserto di j, la lasta loko apartenas a j. La restanta r_j−1 loki esas libera.

Omna R literi devas preirar la unesma fermo dil sufixo ne-apertita. La faktoro G_o(R) nombras la manieri di interkalacar ta literi en fixa ordino, kun o etiketi apertita. La totalo esas W G_o(R). G_K(R)=1. Se m esas la longeso dil proxima nova etiketo e m≥2, la partiso segun la unesma litero donas

    G_o(u) = G_o(u−1) + C(u+m−2,m−2) G_(o+1)(u+m−1), G_o(−1)=0.

Se m=1, la etiketo povas aparar nur pos omna u literi, do G_o(u)=G_(o+1)(0). Inter la W ordini, la proporcio kun unesma litero ante j inter la etiketi til j esas S_(j−1)/(S_j−1) per inserto. Por la unesma aktiva etiketo la precedanta sumo esas nul, inkluzive la kazo S_j=1. La komuna pezo por omna bloki ja apertita esas G_o(R−1).

En la modulara kalkulo H_o(u)=u! G_o(u) prod (m−2)! por omna ne-apertita m≥2. Alora H_o(u)=u H_o(u−1)+H_(o+1)(u+m−1)/(u+m−1) por m≥2. La inversi existas pro ke la primi superiras la longeso. Por p<2^26, p²+5778p<2^53. La algoritmo skribas u nur pos lektar la bezonata pli alta indico. Ol konservas la 46 valori G_o(d_o), kun d_o=sumo di (v_i−1) por la o unesma etiketi. En la trairo, apertar nova etiketo forprenas la unesma valoro. Por konsumar jam apertita litero, la sama identeso per sustraho diminutas la indico di omna restanta valori per un. Ca trairo bezonas nur O(K) gardita valori di G. La komenco uzas un arrayo kun O(L) celuli.

## Lokala rezulti e limiti

- La modulara varianto pasis 340 vektori, 8762 stati, 15982 bloki per komparo kun la literala rekursado. La maxima nombro 177260 esas plu mikra kam la primo 67108859. Videz `tiny-check.log`.
- En host, 4244 pozicioni e omna 185514 legala bloki konkordis kun la oraklo bazita sur distribuo di la unesma fermo. La retro-rango konkordis. La unesma poziciono kun omna etiketi apertita esas 255. Videz `host.log`. La du kalkuli uzas la sama identeso pri W. La oraklo kalkulas singla infanto aparte e ne uzas la rekuro di G. La kontrolo per `countResidual` en CI esas aparta de amba.
- La nefinita lokala piloto per un procezo produktis 98 kompleta grupi en cirkume 336 s ante la interrupto, kodo 130. La 98 grupi di `pilot98.log` konkordis kun la oraklo. Ca piloto ne pruvas CRT. La du primi di un kurta provo bezonis 1.15 s. To motivis la separita serio kun un komuna tempo-limito, sen paralela exekuto. La sinteza kontrolo dil analizilo ne esas Native-pruvo.
- La trairo en Logo pasis 344 vektori, 888 rangi en amba direcioni e 18 refuzi, 2138 kontroli totale. La 340 vektori uzas literala rekursado. La quar plu granda vektori uzas `countResidual`. Ekiro 0, tempo 13.0874 s, CPU 12.9850 s, RSS 7436 KiB, VA 2 GiB. Videz `walk.log`, `walk.json` e `walk-verify.log`.
- La QA-kandidato ne esas konektita a la 24-aserta pordego. La skalo di la plena trairo dependas de la kusto di la BI-operaci. Nula acepto di la reala Native-desrango, ASK, nomi, materialigo di cutlets, quinopo o Stadio 2.

## Reproduktado di la reduktita trairo

Extraktez la verifikita diagnostiko en `diag/`. `LOGO_BIN` indikas la exekutilo UCBLogo. Por kontrolar la ja registrita logi sen nova Native-exekuto, uzez la lasta komando pos kopio di `walk.log` e `walk.json` en `proof/` e la generado di `walk.logo`.

```sh
set -eu
mkdir -p proof
cp diag/bi-optimized.logo proof/
node qa/logo_weave_factor_walk_gate_v1.js preti proof
python3 qa/logo_weave_factor_walk_meter_v1.py "$LOGO_BIN" proof
node qa/logo_weave_factor_walk_gate_v1.js kontrolo proof
```
