# Stadio 2 — kunligo di ASK(4,32) e la nombri di kontinui

PC-BRANCH-LOGO-IDO. Bazo `6a361274457f2afb6ee6df3317290ceece684d7c`.
Nur izolita QA. Nula chanjo di src, test, la originala 24 aserti, la
kanonala brancho o la kriterii di acepto. La aparta testo di la
4244 pozicioni apartenas a [49104486539](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104486539).
La rezultati suba ne inkluzas tala integra trairo.

## Fonti e kontrolado

La serurita 749-aserta artifakto 16567086138 di 48868773226, SHA-256
`6db22ea8a28ac7c71148bce90fce364c59d1230b054caeb7a01e872e12a58ad6`,
pasas la CRC-kontroli, inkluzive la du interna ZIP, e la tri manifesti
(22+18+33). La BI-kopio konkordas baitope kun la prefixa pruvo.
La du memorita klefi di CRT restas la originali. La 46 komencala
koeficienti venas de la serurita `wf/corners.json` por la sama vektoro.
Ili ne kontenas la vorto o la rango di ASK. Por altra vektoro la
kalkulo uzas `qa.fw.start`. La registrita eniro di ASK por la plena
testo esas la yaro e la kalkulo-dio. La testo ipsa produktas SAUCE,
la longi, la fluo e la rango.

En la lokala eksperimenti UCBLogo 6.2.5 venas de la fonto
`a0215433f07384e4c42fe247525867f11e6f32f7`. Videz `uc/fonti.txt`
por la Git-haketuri, la manuala konfiguro e la konstruktala komando en
la ZIP. La CI uzas autoconf. VA 2 GiB por singla procezo. La limitita
kompari di tempo parte koincidis, do la muro-tempi ne esas rekte
komparebla kun la tempo en GitHub.

| Provo | Verifikita rezulto |
|---|---|
| fza | 49/49, 2.040 s. Originala BI-kopio. |
| fzb | 49/49, 1.810 s. Privata divido sen la komenca quociento-nuli. La logi di fza e fzb esas identa. |
| fzg | 207/207, 18.384 s. 187 binomiali, 6 triopi di nombro, desrango e retro-rango, 2 refuzi. |
| fn | 351/351 pari di quociento e restajo, 97 kompari kun la originala BI e refuzo di nul, 4.686 s. |
| fzn | Reala fluo, totalo, 45 longi e rango, inkluzive la normativa `nr.choose.rank`. Kodo 0, muro 427.013 s, CPU 389.119 s, RSS 46448 KiB. |

Por fza e fzb, la quar reduktita eniri havas 8, 13, 70 e 72 simboli,
en amba direcioni dil fluo por CHOOSE.SHORT e CHOOSE.WIDE. La testi
komparas la efektiva ASK e la normativa ASK kun kalkulo per BigInt.
Ili anke kontrolas la klefo di CRT, nekompleta G, chanjita komencala
totalo, malvalida eniri e la limo 5778.

La binomiali di la privata trairo uzas `C(n,k)=B(n-h,h+2)` por
`h=min(k,n−k)`. La tabelo havas nula preplenigita nombro.
La sendependa oraklo di kompozuri sumas la antea rango di la tabelo
per fenestro di longi 4..123. La testo inkluzas la reala vektoro e
du diferanta ordini kun sumo 5778. La 2751 kalkuli e 14961 reuzi
apartenas a la ensemblo di ca testi.

La nova divido FN modifikas un voko en efemera kopio di
`bi.divmod.floor`. La teksto di la inversa substituco devas egalar
la originala kopio. La argumenti esas kanonikala magnitudi. Por
denominatoro de un cifero, rekta divido suficas. Por plu longa
denominatoro d kun k ciferi en bazo b=10000, prenez D=b^(k−2).
En singla paso la dividendo x esas < bd. Por q=floor(x/d),
floor(x/D) ≥ q·floor(d/D). La propozo floor(floor(x/D)/floor(d/D))
do esas adminime q. La diferenco inter la ne-rondigita quociento
e x/d esas minora kam b/floor(d/D) ≤ 1. La propozo do esas q o q+1.
Limitez ol ad 9999 e korektez unfoye se la produkto superas x.
La fina kontrolo postulas 0 ≤ restajo < d. La intera supra nombro
esas <10^12 e la singla cifera produkto kun porto esas <10^8.
La host kalkulis 30 korekti e 6 limiti en la prova serio. La du
dividi di la reala rango komparesis kun BigInt.

Por fzn, la dek unesma aserti di la programo, la fluo, la tuta N,
K, la longi, la retrovajo di G, la nombro di CRT-lekti, la kandidata
rango e la normativa rango konkordas kun la aparta kontroli.
La kontrolilo komparas omna linei. La fazi komencis ye 0.056 s
(SAUCE), 54.333 s (monati), 76.195 s (ASK), 76.306 s (kandidato)
e 125.895 s (oraklo). La rango di 6764 ciferi havas SHA-256
`160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3`.
La mezuro omisas desrango e retro-rango di la teksado. Ol ne esas
la 24-aserta ASK-testo e ne pruvas ke la integra tempo suficos.

## Reprodukto

Uzante vakua labor-dosieruyo dil QA-brancho, reproduktez la preparo
di v3 per la komandi dil laborfluo. Metez la kontrolita
`crt-cache.logo` en la radiko. `qa/logo_weave_counts_gate_v3.js preti`
produktas `v3.logo`. La arkivo suba kontenas la lokala programi,
kruda logi, mezuri e kontroli. Por kontrolar sen repetar la Native
exekuti, extraktez ol e verifikez la interna manifesto. La granda
dosieri `arit.logo`, `komenco.logo` e `plena.logo` povas esar
regenerita en provizora dosieruyo per la komandi `preti` ante extrakto
dil logi. La komandi supozas ke la dosieruyi existas.

```sh
node qa/logo_weave_ask_counts_gate_v1.js preti fza
node qa/logo_weave_ask_counts_gate_v1.js preti fzb
node qa/logo_weave_month_bin_gate_v1.js preti
node qa/logo_weave_short_div_gate_v1.js preti
python3 qa/logo_weave_ask_budget_v1.py preti
python3 qa/logo_weave_ask_budget_v1.py preti fn
unzip -oq qa/evidence/weave-ask-budget-20261213/lokala.zip
sha256sum -c manifest.sha256
node qa/logo_weave_ask_counts_gate_v1.js kontrolo fza
node qa/logo_weave_ask_counts_gate_v1.js kontrolo fzb
node qa/logo_weave_month_bin_gate_v1.js kontrolo
node qa/logo_weave_short_div_gate_v1.js kontrolo
python3 qa/logo_weave_ask_budget_v1.py kontrolo fn
```

## Plena pordego

La dosiero `.github/workflows/logo-stage02-weave-ask-counts-v1.yml`
lansas nur la izolita ASK-kontrolo. La testo bezonas la previa verifikita v3-pruvo e
la originala antea seruri. La plena programo uzas la originala
fonti segun la seruri, la privata aritmetiko FN e la tabelo di
binomiali. La 24 aserti di la originala programo restas baitope
identa. La host-analizilo di ASK restas baitope identa. Lua
lexikografiala helpilo uzas la ja kontrolita kalkulo per inserto
por la intera stati e la originala DP por la komencala totalo.
Plusa kontrolo postulas 4244 preciza klefi sen manko. La reala logu
devas anke konkordar kun la ses serurita marki di la
diagnostiko. La limiti restas 2400 s e 2 GiB VA. Nula anticipita
acepto di ASK, nomi, cutlets, fina quinopo o Stadio 2.

## Adjudiko e selekto por la integra provo

[49104486539 / 151049853456](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104486539/job/151049853456)
finis kun suceso ye la bazo, unesma provo, omna tasko-pasi sukcesis.
Artifakto 16672014705, 7495402 baiti, SHA-256
`544cd6a135a076efe1f12bfc273ddae4c36470f194b8ffbb7de2d4ae9c0275b4`,
CRC 14/14, manifesto 13/13. La 2155 reduktita kontroli pasis en
8.962 s. La plena trairo en un procezo finis kun kodo 0 en 1162.427 s,
CPU 1162.374 s, RSS 128964 KiB e VA 2 GiB. La retro-rango pos la
skribo dil tabelo bezonis 27.864 s. La kontado registris 4244 trovita
klefi e nula manko. La lokala rekalkulo di omna 185514 legala bloki
komparis omna 4244 memorita nombri, la integra vorto, la rango e 22
tempo-marki. La logu di kontrolo konkordis baitope, FM_PLENA_PASIS.
La enira rango venis de la diagnostiko. Estas aceptita la trairo
sola. La plena ASK postulas nova kalkulo de la kruda ankor-datumi.

La kompara lokala provo fzt kun la anciena evitado di komencala
nuli atingis la interna limo 1198 s (ekstera limo 1200 s).
Kodo 124, muro 1198.007 s, CPU 1163.085 s, RSS 39232 KiB.
Lasta marko FZ_ORAKLO ye 1132.988 s. Nula fina komparo e nula
acepto. La procezo uzis la unesma versio di la mezurilo
(Git-haketuro 9f566b7b31840141214a46cf44eb74531efc8786).
La aktuala versio adjuntas la opciono fn. La generita fzt/walk.logo
restas identa. La limito di la mezuro ne chanjas la 2400 s di ASK.

La varianto fzn pasis. Por la integra QA ol uzas la sama
`test/normative_reference.logo`, la sama multipliko e un reversibla
substituco por la exakta divido. La komuna BI-uzo esas suplementata
per la sendependa BigInt-kontrolo e la ses rezultati di la originala
diagnostiko. La 56 fonto-seruri e la 24 aserti esis kontrolita ante
lanso. La SHA-256 dil plena programo kun du suplementa mezuri esas
`27f141a7ae8fe05c2d500ff495ba17b5de8b81114ea3abd5541082bf0a1556c5`.
La sumo di tempo-mezuri en diferanta medii ne pruvas la daur o la
rezulto di la integra testo.
