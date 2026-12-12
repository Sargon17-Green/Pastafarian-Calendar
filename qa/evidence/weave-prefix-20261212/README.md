# PC-BRANCH-LOGO-IDO — pezi e prefixi di la reala rango

## Verifikita fonti

La run 48988830991, job 150678418550, SHA `d28103950be0809f86792ac334214163a9163563` finis kun suceso. `wf.zip` esas la originala arkivo 16623740108, 404057 baiti, SHA256 `4c0116696dcd71ee40d36adf2670917af9f0ca2f7d04ea71cece47f7579c56c4`. La GitHub-haketuro, ZIP-CRC 27/27 e manifesto 26/26 konkordis. La arkivo restas disponebla pos la fino dil konservotempo di GitHub. La dosiero `bi-optimized.logo` venas senchanje de artifakto 16612655748 dil diagnostiko 48963105406, SHA256 dil BI-dosiero `3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7`. 

UCBLogo 6.2.5, SHA `a0215433f07384e4c42fe247525867f11e6f32f7`. La komuna limiti por la tota Native-serio esas 2400 s e 2 GiB VA. Ekiro 0, muro-tempo 615.34 s, CPU 600.91 s plus 3.08 s, RSS 12904 KiB. UCBLogo kalkulis la rezidui por 879 diferanta primi en 440 sinsekvanta peci. La host-kontrolilo rekonstitucis la exakta entjeri per CRT. La modulo havas 6880 cifri, la libera multinomiala supra limito 6879. La 46 pezi e 6/6 bloki por la unesma tri selekti konkordis kun aparta DP. Quar negativa kontroli pasis. La mikra testo komparis 8762 stati e 15982 bloki. La plena vorto kun 4244 etiketi e 185514 bloki pasis nur en host.

## Lokala Native-provi

La sama lokala konstruo kam por `../weave-factor-20261212/lokala.md`. La subdosieruyi kontenas la mezuri e logi. Nula tabelo di elektenda etiketi eniras Logo. La generatoro postulas exakta vektoro, komenca rango, fina valoro 1 e la 46 pezi. Ante la reala provo ol kontrolas singla pezo denove per `countResidual` kun la korespondanta apertita prefixo.

| Provo | Kontrolo | Rezulto |
|---|---|---|
| replay | Trairo v2 sur la 344 vektori di v1 | 2120/2120 pozitiva kontroli, komparita kun la literala e reziduala orakli |
| limited | 10 pozicioni inter 12 etiketi | 45 bloki e inversa intervalo konkordis |
| actual | 9 pozicioni di ASK(4,32), v2 | 44 bloki, 8 apertita etiketi, rango e intervalo konkordis, 63.0251 s, RSS 25136 KiB |
| packed | Privata multipliko v3 | 247/247 kompari kun BigInt, inkluzive du operandi po 6765 cifri |
| rapid | Sama reala eniro, nur tri privata voki substitucita | 14.6934 s, RSS 25392 KiB. La logu esas baitope identa a `actual/walk.log`, komune konservita |
| testv3 | 56 pozicioni, 12 etiketi, progres-marki | 466 bloki e inversa intervalo konkordis |

Por la 9 pozicioni, Logo donis `[1 2 3 4 5 6 7 4 8]` kun etiketi de 1. La 8ma selekto konsumigas jam apertita etiketo. La 9ma bezonas la pezi aktualigita pos ta konsumo. La retroa kalkulo donas la unesma rango en la intervalo. La oraklo konfirmis anke la grandeso dil intervalo e la exakta identeso rango = unesma rango + reziduala rango − 1. La reala rango havas 6764 cifri. La logu konservas la nombri en bazo 10000.

`cost.log` raportas nombri di termi e ciferi en la modelo v2 por un direcino. La plena trairo bezonus 93891018 termi di la identigita multiplikadi e 89483078 eniranta ciferi di fracioni. La kalkulo ne mezuras la muro-tempo di v3. La privata multipliko v3 uzas bazo 1000000 e sumas singla diagonalo. Kun h≤4000, la akumulilo inkluzive transporto esas ≤3999996000000000, infera a 2^52. La divido per la bazo pos forpreno dil resto esas exakta. La izolita substituco esas inversebla. Ol ne redefinas `bi.mul`.

## Pordego di la 255 unesma selekti

La sendependa host-provo trovis ke etiketo 45 apertas ye poziciono 255. Testez la tota prefixo til e inkluzive ta poziciono, sen donar ol a Logo. Un sola Native-exekuto kun limiti 2400 s e 2 GiB devas desrangar e retro-rangar, raportar omna progres-marki e finar kun kodo 0. La oraklo kalkulas singla legala infanto per sufixa distribuo e komparas la tota intervalo. La aparta reziduala DP kontrolas anke la komenca e fina nombri. Nula komparo dependas de la tempo-projekto. Timeout, mankanta marko, mala manifesto o nekonkordo ne esas PASS.

La ceteri 3989 pozicioni, la originala ASK-kontrolo kun 24 aserti, nomi, cutlets e quinopo restas exter ca provo. Stadio 2 ne esas aceptita.

## Reproduktado

Laborante de la radiko dil QA-brancho, uzez la exakta UCBLogo en `LOGO_BIN`. La probejo devas esar vakua. La laborfluo enhavas la komandi por la nova 255-provo. Ne repetigez la sama exekuto sen nova motivo.

```sh
set -eu
p=qa/evidence/weave-prefix-20261212
(cd "$p" && sha256sum -c manifest.sha256)
unzip -q "$p/wf.zip" -d wf
(cd wf && sha256sum -c manifest.sha256)
mkdir actual
cp "$p/bi-optimized.logo" actual/
node qa/logo_weave_factor_prefix_gate_v2.js preti reala actual 9 wf
cp "$p/actual/walk.json" "$p/actual/walk.log" actual/
node qa/logo_weave_factor_prefix_gate_v2.js kontrolo reala actual 9 wf
python3 qa/logo_weave_factor_pack_compare_v3.py preti rapid
cp "$p/rapid/walk.json" rapid/
cp actual/walk.log rapid/
python3 qa/logo_weave_factor_pack_compare_v3.py kontrolo rapid
node qa/logo_weave_factor_cost_v2.js wf
```
