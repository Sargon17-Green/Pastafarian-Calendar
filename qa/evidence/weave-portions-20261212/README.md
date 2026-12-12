# Logo + Ido — kontrolo di la parto komuna a du exekuti

PC-BRANCH-LOGO-IDO, Stadio 2, QA izolita.

## GitHub, pozicioni 1–255

[Run 48990949880 e job 150685089688](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48990949880/job/150685089688)
finis kun fiasko ye `75e20dbdd786b6a2ec4f0d5e4d4ab3e86bdb6c3f` en
`qa/logo-ido-stage2-final-date-audit-20261205`. La GitHub-logu e
`walk.log` montras 15 progres-marki de 16 til 240, FP_V, FP_Q, FP_N,
pose sis inversa markoj de 16 til 96. La lasta marko indikas nur
progreso. Nula FP_RETRO, FP_LO, FP_GRANDESO o FP_FIN.

La ekstera limigilo atingis 2400.00 s, kodo 124. La kontrolo di la
kodo faligis la GitHub-tasko kun kodo 1. La komparo en la sequanta
tasko ne exekutesis. La du taski por konservar la pruvi sucesis.
`walk.json` mankas. La 0.02 s di CPU e 12388 KiB di RSS en
`resource.log` esas la mezuri di la ekstera programo. Ne uzez oli kom
la kosto di UCBLogo. La limito VA esis 2 GiB.

`fp.zip` esas la originala artifakto 16625735773, 111959 baiti.
SHA256 `140baf2b69446e223e8a9ab5ce9c7a0c21978a2d073dbce31ef1e04b5263b245`.
La git-brancho, SHA, run, job, logu, digest, ZIP-CRC 10/10 e la
9/9 dosieri di la manifesto konkordis. UCBLogo 6.2.5 per autoconf,
`a0215433f07384e4c42fe247525867f11e6f32f7`. La fiasko restas registrita.

## Lokala UCBLogo, pozicioni 256–4244

`sufixo.zip`, 17776 baiti, SHA256
`f08bc26df65e14e0d0292d957fd256d6234aed519f4d7f11abfc2d3d61e9ab7e`.
ZIP-CRC 6/6 e manifesto 5/5. La lokala konstruo dil sama UCBLogo uzas
manuala konfiguro, GCC e libtinfo, segun `../weave-join-20261212/README.md`.
La eniranta dosiero `qa/logo_weave_open_tail_v1.logo` havas SHA256
`587f22bc05404aa977024b7f8dc8fe5602df02ce5d28cb06a222d0870e9885af`.

La host kalkulis la stato pos la aperto di la 45ma etiketo. Ol donis a
Logo nur la restantaji, la interna rango e la grandeso dil intervalo.
Logo produktis la 3989 etiketi, atingis rango 1 e grandeso 1 e kalkulis
la inversa rango de la sama vorto en la sama procezo. La du aserti,
FT_FIN, la oraklo por 175993 legala bloki e FT_PASIS konkordis.
Muro-tempo 2074.657 s, CPU 2068.688 s, RSS 31212 KiB, VA 2 GiB,
kodo 0. La exekuto uzis `qa/logo_weave_factor_prefix_meter_v3.py`
kun 2400 s. La reala enira stato esis sendepende konfirmita pos la
fino di la GitHub-runo.

## Komuna kontrolo

`logo_weave_link_audit_v1.js` rekreas la du test-programi. La absoluta
voyo dil unesma load di la GitHub-programo esas rekonstruktita por
komparo di la dosiero. La kontrolilo ne exekutas la ekstraktita kodo.

La oraklo kalkulis 9521 plus 175993 bloki, totale 185514. La
kumulita sumo di la plu mikra bloki plus 1 donas la unesma rango
lo di la intervalo. La reala rango egalas lo + q − 1. La reziduala
DP kontrolis la komenca nombro e la grandeso pos poziciono 255.
La du Native-dosieri donas la sama vektoro di resti, q e grandeso.
La 4244 etiketi konkordas kun la host-vorto, la multiplicesi e la
ordino di unesma e lasta apari. La SHA256 di la vorto, etiketi de 0
separita per komo sen fina lineo, esas
`b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f`.

La rezulto en `link.log` esas PARTALA_KONTROLO. La du partoprenanta
procezi ne pruvas un integra Native-trairo o la originala 24 aserti.
Nula acepto di ASK, nomi, materialigo di cutlets, quinopo o Stadio 2.

## Rekontrolo sen nova Native-exekuto

Uzez vakua labor-kopio kun qa e test. La pruvi di la kurta numerala
komparo esas en [paro.md](paro.md).

```sh
set -eu
d=qa/evidence/weave-portions-20261212
p=qa/evidence/weave-prefix-20261212
(cd "$d" && sha256sum -c manifest.sha256)
echo "4c0116696dcd71ee40d36adf2670917af9f0ca2f7d04ea71cece47f7579c56c4  $p/wf.zip" | sha256sum -c -
unzip -q "$p/wf.zip" -d wf
unzip -q "$d/fp.zip" -d fp
unzip -q "$d/sufixo.zip" -d loka
for k in wf fp loka; do (cd "$k" && sha256sum -c manifest.sha256); done
cp -r loka/tailfull .
cp "$p/bi-optimized.logo" wf/diagnostic.log tailfull/
node --max-old-space-size=960 qa/logo_weave_open_tail_gate_v1.js kontrolo tailfull plena > ft.log
cmp ft.log tailfull/verify.log
node --max-old-space-size=960 qa/logo_weave_link_audit_v1.js fina wf tailfull fp > ligilo.log
cmp ligilo.log "$d/link.log"
```

## Plusa kontrolo dil inversa prefixo

La du-araya varianto di `paro.md` donis motivo por aparta inversa testo
sen repetar la desrango. `logo_weave_inverse_255_gate_v1.js` postulas la
kontrolita FP_V, la pezi G e la longesi en la Logo-programo. Nula eniranta
rango en ta programo. La host kontrolas la 15 markoj, la prefixo,
la unesma rango e grandeso di lua intervalo, la 9521 bloki, la sumo
kun la reziduala rango di FT_2 e la retro-rango dil tota vorto.
Omna valori devas konkordar kun la diagnostiko e la aparta oraklo.
La limo restas 2400 s e 2 GiB VA. Ca definado ipsa ne asertas suceso.
