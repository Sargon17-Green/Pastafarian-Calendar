# N e W en du pari di arrayi

PC-BRANCH-LOGO-IDO. QA nur, bazo `be551dcbde384517b8a4932ae1e04a2e500b3a85`.

La trairo v1 kalkulas la nombro di vorti N e la pezo W per la sama
fraciono por singla examinata etiketo. La modelo di la reala 255
pozicioni bezonas 13970207 eniranta cifri en bazo 10000 per direcino
por ta fracioni. Videz `../weave-prefix-20261212/cost.log`. En la nova
varianto `qa.fh.block`, singla nombro konvertesas unfoye a bazo 10^12
ante la interna buklo. Dum la sercho on interchanjas la du arrayi por N
e la du arrayi por W. Nur pos la selekto on konvertas la rezultaji retro.
La helpilo expektas valida stato de `qa.fj.walk`. La komuna faktoro F
por la apertita bloki esas pozitiva entjero. Pro N=W·F, la kapacito
kalkulita por N suficas por W anke. La stato retenas amba entjeri,
sen kalkular aproximita proporcio.

La kontrolilo generas tri izolita programi. `bazo` extraktas la interna
buklo dil serurita `qa.fj.walk`. `paro` vokas la nova proceduro. Por la
reala pozicioni 42, 116 e 210, la du metodi ricevas la sama stato ante
la selekto. La serchi vizitas respektive 22, 37 e 41 etiketi. La host
rikalkulas la grandi di singla bloko per la sufixa distribuo e kontrolas
W ante e pos la selekto per aparta reziduala DP. Por la desrango Logo
recevas la interna rango, sen la atendita etiketo. Por la inversa kontrolo
ol recevas la etiketo. La kontrolo komparas la etiketo, la restanta
nombro ante konsumo, la sumo di la plu mikra bloki, la nova W e la
nova N. La du logi konkordas baitope.

| Provo | Kontroli | Sekundi | RSS en KiB |
|---|---:|---:|---:|
| bazo | 6/6 | 19.401 | 24176 |
| paro | 6/6 | 2.738 | 11340 |
| ligo | 2145/2145 | 13.381 | 9344 |

`ligo` substitucas nur la interna buklo en memoro, kontrolas la inversa
redakto e komparas la tota logu kun la antea 2145 kontroli. La kurta
vektori bezonis plu multa tempo kam ye la antea 10.790 s. La raporto
di 7.09 inter la tempi por tri reala stati ne prediktas la tempo por
tota prefixo. La tri provi uzis la lokala UCBLogo e la limiti
180 s e 2 GiB VA, singla kun kodo 0.

`paro.zip` havas 154252 baiti, SHA256
`827da10038ec650c61a29f32c4903e4e9131781ca042353b39cf9871409c1908`.
CRC 13/13, manifesto 12/12. Por verifikar sen nova Native-exekuto,
uzez vakua labor-kopio kun qa e test. La dosieri en `join` esas de
la korektita testo.

```sh
set -eu
d=qa/evidence/weave-portions-20261212
p=qa/evidence/weave-prefix-20261212
j=qa/evidence/weave-join-20261212
(cd "$d" && sha256sum -c manifest.sha256)
unzip -q "$p/wf.zip" -d wf
unzip -q "$j/lokala.zip" -d malnova
unzip -q "$d/paro.zip" -d du
for i in wf malnova du; do (cd "$i" && sha256sum -c manifest.sha256); done
cp -r malnova/join .
mkdir proof
cp "$p/bi-optimized.logo" proof/
for k in ligo paro bazo; do
  cp -r "du/fh$k" .
  cp "$p/bi-optimized.logo" "fh$k/"
  node --max-old-space-size=920 qa/logo_weave_frontier_pair_gate_v1.js kontrolo "fh$k" "$k"
done
cmp fhbazo/walk.log fhparo/walk.log
```
