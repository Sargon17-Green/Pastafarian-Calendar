# Konservar la binomiali dum la trairo

PC-BRANCH-LOGO-IDO, Stadio 2. Ca izolita varianto uzas la du pari di
arrayi ja kontrolita en `../weave-portions-20261212/paro.md`.
La samtempa aparta testo dil inversa prefixo uzas la antea kalkulo di
binomiali. Ne atribuez lua tempo a la nova varianto.

Por etiketo j ankore ne apertita, d_j esas la sumo di v_i−1 por i<j.
Se h simboli ja pases e o etiketi apertis, la argumento esas
s_j=d_j−(h−o). La koeficiento B(s,m) egalas C(s+m−2,m−2) por m≥2.
Aperturo augmentas h e o per 1. Do la argumento dil cetera koeficienti
ne chanjas. Konsumo di ja apertita simbolo augmentas h sola e
diminutas omna cetera argumenti per 1. La aktiva argumento esas
pozitiva ante tala konsumo.

La identeso di apudanta binomiali donas

    B(s−1,m) = B(s,m) · s / (s+m−2).

La divido esas exakta. Se m=2, B=1. Se m=1, B(s,1)=1 nur por s=0,
do pos la diminuto B esas 1 nur se s esis 1 ante ol. La renovo
eventas pos la sustraho uzanta la antea B e G. La originala etiketo
indicas la loko en la privata arrayo. La sequanta strato uzas s+m−1.
La trairo en la altra direcino komencas kun nova arrayo.

La reala 45 longesi sumesas a 4244. La poziciono 255 finas la serio
di 45 aperturi e 210 konsumi. La restanta sumo esas 3989.
La oraklo rekalkulas singla binomialo per produkto de entjeri en BigInt,
direte de d_j, h e o. La 45 komenca valori, 254 valor-lekti ante la
provo di nova etiketo e 1174 renovigi konkordis kun Logo. Por la
kalkulo di B la nombro di voki di `qa.fw.ratio` diminutis de 121811 a
5215, inkluzive la inicialigo. La nombri ne inkluzas la multiplikadi
per G, la selekto di la etiketi o la retro-rango.

La lokala Native-provo di koeficienti bezonis 1.213 s por la registrita
FP_V, kodo 0. Ca specifika provo ricevas la konocata prefixo por
examinar lua aritmetiko. En la aparta reduktita trairo, la inversigebla
substituco en la test-programo pasis la 2145 kontroli en 12.476 s,
kodo 0. RSS 9344 KiB por singla provo, limiti 180 s e 2 GiB VA.
La konstruo di UCBLogo esas ta dil lokala provari en
`../weave-join-20261212/README.md`.

`koeficienti.zip` havas 149275 baiti, SHA256
`389af5955633fdc95f8d4cfe837540a2d8f28951f822536b0d72b3dfb7e5e762`,
CRC 9/9, manifesto 8/8. Por kontrolar la logi en vakua labor-kopio
kun qa e test, sen ripetar la Native-exekuti, uzez la sequanta komandi.

```sh
set -eu
d=qa/evidence/weave-inverse-20261212
h=qa/evidence/weave-portions-20261212
p=qa/evidence/weave-prefix-20261212
(cd "$d" && sha256sum -c manifest.sha256)
(cd "$h" && sha256sum -c manifest.sha256)
unzip -q "$p/wf.zip" -d wf
unzip -q "$h/fp.zip" -d fp
unzip -q "$h/paro.zip" -d du
unzip -q "$d/koeficienti.zip" -d fc
for i in wf fp du fc; do (cd "$i" && sha256sum -c manifest.sha256); done
cp -r du/fhligo .
mkdir proof
cp "$p/bi-optimized.logo" proof/
for k in mikra reala; do
  cp -r "fc/fc$k" .
  cp "$p/bi-optimized.logo" "fc$k/"
  node qa/logo_weave_coefficient_gate_v1.js kontrolo "fc$k" "$k"
done
```
