# Logo + Ido, Stadio 2 — nombri di kontinui

PC-BRANCH-LOGO-IDO. QA izolita sur `qa/logo-ido-stage2-final-date-audit-20261205`.
Bazo `bf43bf8b185ea2a45c64784764937cdb2fe28224`. La kanonala `Logo+Ido`
restas ye `ad001c6aeeb6c758f5004b206a656fec5d6fc403`.

## Adjudiko dil piloto v2

[Exekuto 49098438384, tasko 151030771134](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098438384/job/151030771134)
finis kun suceso ye la bazo, unesma provo. `piloto.zip` esas la exakta
artifakto 16669559474, 137513 baiti, SHA-256
`551320281e1c6f97d1832de84c9a43bb8cf8aea817ed14daa9a6cec99ba6ce34`.
CRC 13/13 e manifesto 12/12. UCBLogo 6.2.5, SHA
`a0215433f07384e4c42fe247525867f11e6f32f7`, VA 2147483648 baiti.
La du ekir-kodi esas 0. La 2145 mikra aserti pasis en 13.369 s.
La 320 simboli en amba direcioni bezonis 1124.262 s, CPU 1124.256 s,
RSS 85868 KiB. La diferi inter la markoj esas 552.181 s por la desrango
e 572.058 s por la retro-rango inkluzive la intera skribo.
La oraklo rekalkulis 12446 legala bloki. La lasta aperturo eventis ye
255. La du lokala rekontroli per la kontrolilo v2 reproduktis la
originala rezultati inkluzive la haketuri di la programi e logi.

## Nova kalkulo

La desrango konservas nur la nombro B di kontinui pos singla selekto.
La tabelo esas konstruktita en la sama procezo. Singla lektado postulas
la sama enira vektoro, G, nombro di apertita etiketi ed integra vektoro
di resti. La indekso sola ne suficas. La arrayi di la sufixo kopiesas
ante la sequanta chanjo. Se klefo ne konkordas, la ordinara kalkulo
rekomencas de la originala eniro. Malvalida eniro devas produktar [].

La retro-rango komencas ye 1. Ol sumigas la nombri P di vorti preteririta
ante singla etiketo j. Se j esas nova, P = N − B, ube N esas la nombro
ante la selekto. Se j esas la unesma restanta etiketo, P = 0. Altrakaze
m esas la nombro di kopii di j ante la selekto, m > 1, e t esas la sumo
di la resti di la minora etiketi. Inter la etiketi til j, la lasta loko
apartenas a j. La cetera m−1 kopii povas okupar omna m−1 loki inter
t+m−1. La proporciono por minora etiketo do esas t/(t+m−1), e por j
ol esas (m−1)/(t+m−1). La komuna faktoro di la plu granda etiketi
foriras en la quociento. Do P = B·t/(m−1). Nula restajo esas permisita.
La tabelo ne kontenas la eniranta rango, la vorto kom rezulto, P o la
rango dil oraklo.

En bazo 10^12 la divido uzas entjeri minora kam (5778+122)·10^12.
Singla kolumno akumulas maximume 5778 kontribuci de grandeso minora
kam 10^12+5779, kun un fina normaligo. Anke kun la porti la absoluta
valoro restas sub 2^53. La negativa provizora ciferi uzas MODULO.

## Kontroli

`host.log` dokumentas la komparo kun la independanta oraklo per inserto
di simboli. Por omna 4244 pozicioni la oraklo nombris omna legala bloki
(185514 entote), konfirmis la partiso, la exakta P, la intervalo e la
restanta rango. La 45 aperturi, 159 selekti di la unesma restanta etiketo
e 4040 cetera selekti donis la sama rango. La haketuro `word` uzas
etiketi de 0, `labels` etiketi de 1. `trace` uzas la poziciono, etiketo
de 1, P, B e restanta rango, separita per spaco, kun LF pos singla lineo.

`lokala.log` e `mikra.log` dokumentas 2155 lokala Native-kontroli, 2145
originala e 10 suplementa. Lokala UCBLogo de la sama SHA, kun manuala
konfiguro, GCC -O2 -std=gnu17, libtinfo.so.6. La konfiguro diferas de
autoconf en CI. Kodo 0, VA 2 GiB, limo 180 s, 10.740 s, RSS 9856 KiB.

La laborfluo `logo-stage02-weave-counts-v3-qa.yml` konstruktesas segun
la seruri di v2. Ol kontrolas la tri insertoj en la privata kopio, la
2155 aserti e la plena trairo en un procezo sub 2400 s e 2 GiB VA.
La kontrolo postulas omna 4244 B-valori, preciza vorto e retro-rango,
4244 konkordanta klefi, nula manko, 22 markoj en ordino e kodo 0.
La rango dil desrango venas de la verifikita ASK-diagnostiko. La
retro-rango ricevas nur la vorto kalkulita da Logo, v e G.

Ca testo ne exekutas la 24 aserti di ASK(4,32). La originala pordego,
la nomi, la materialigo di cutlets e la fina quinopo restas aparta.
Stadio 2 ne esas aceptita.
