# Logo + Ido — trairo de la unesma aperturi til la fino

PC-BRANCH-LOGO-IDO, Stadio 2. Ca QA sekvas la laboro pri pezi e prefixi ye
`75e20dbdd786b6a2ec4f0d5e4d4ab3e86bdb6c3f`. Nula chanjo di la produktala
fonti, normala referenco, CRT-cache, 24 aserti o kriterii di acepto.

## La transiro

`qa.fj.walk` komencas per la longesi, la k+1 pezi G e la rango. En la
inversa direcino ol ricevas la vorto vice la rango. La pezi devas esar de
la sama vektoro, de `qa.fw.start` o de la verifikita CRT-serio.
La privata proceduro ne rekalkulas nek autentikigas ta tabelo.

Kande la lasta etiketo apertas, la faktoro G esas 1 por omna restanta
grandeso. La vorto ipsa determinas la poziciono di la transiro. La
proceduro transdonas la restantaji, la nombro di posibla vorti N e la
interna rango q od la restanta etiketi a `qa.ft.walk`. Por retro-rangar,
ol adicionas la unesma rango dil sufixa intervalo minus 1 a la unesma
rango dil prefixa intervalo. Se la transiro esas ye la lasta poziciono,
nula sufixa voko esas necesa.

Post la aperto, on komencas kun t egala a la sumo di resti. Por etiketo j
kun m restanta simboli, la nombro di vorti komencanta per plu mikra
etiketo esas N(t−m)/(t−1), se j ne esas la unesma aktiva etiketo. Por la
unesma, ta nombro esas nul, anke kande t=1. La identeso sequas de la
elekto di m−1 libera loki inter la t−1 nefinala loki. Por serchar plu
mikra etiketo, on remplasas N per ta nombro e t per t−m. Altrakaze on
sustrahas la nombro de N e de q, o adicionas ol a la retro-rango. La
bazo di la rangi e di la Logo-etiketi esas 1.

## Exakteso di la aritmetiko

La privata arrayi uzas B=10^12. Por 0<a≤b≤5778, la operaco X·a/b
trafas la cifri de la maxim granda til la minim granda. Kun resto r e
cifro x la numeratoro esas z=rB+xa. La quociento povas superirar B−1,
do on transportas 1 a la ja kalkulita parto, se necese tra tota kateno
di cifri B−1. La proceduro refuzas nenula fina resto.

Por a+b≤9000, z<9·10^15<2^53. Por a+b>9000 la du produktaji restas
aparta. Singla esas <5778·10^12<2^53. La quocienti di la du termi
esas <10^12. La maxima eroro di rondigo al la proximulo en binary64
esas 2^(−14), minora kam 1/5778, la minimala nenula disto de entjero.
La entjera parto do restas korekta. La du resti kune esas <2b.
La privata arrayi ne redefinas la publika BI-proceduri.

## Lokala exekuti

UCBLogo 6.2.5 de `a0215433f07384e4c42fe247525867f11e6f32f7`, konfiguro
manuala kun libtinfo, GCC -O2 -std=gnu17. La lokala exekutilo diferas de
la konstruo per autoconf en CI. Lua SHA256 esas
`df6b0008dee1d8fc3d23970ff72804be06d3526b7512db766fa83927183d2005`.
Node v24.24.0 e Python 3.12.16. VA 2 GiB por singla Native-provo.
La tempi esas mezuri di separita provi. Oli ne donas la muro-tempo
di un integrita exekuto.

| Provo | Mezuro | Rezulto |
|---|---:|---|
| tailmicro | 5.234 s | 985 pari de trairi, 516 fracioni e 9 refuzi, 2495/2495 |
| tailreal | 8.026 s | 256–287 e 4149–4244, 1440 e 1333 bloki en host, 4/4 kompari en Logo |
| joinfirst | 11.514 s | Eroro en la test-programo ye FW_2138. Ekiro 0 sen fina marko ne suficas |
| join | 10.790 s | 2138 kontroli inkluzive 18 refuzi, plus 7 transporti til 560 cifri en bazo B, 2145/2145 |
| qprobe | 25.915 s | 6 garantita nuli per la originala bi.mag.qdigit |
| qfast | 7.828 s | 101 kompari kun la originalo e BigInt, 2 reala dividi kun BigInt, 1 refuzo di nul-denominatoro |
| refqr | 164.945 s | 7/7 selekti per nr.choose.rank kun privata BI-kopio, inkluzive 4 kazi di refuzo dil unesma valoro e la reala rango |

La korekto di FW_2138 donas la mankanta argumento 4 por la longo di
[2 2]. La atendita rezulto restas []. La sola redakturo en
`logo_weave_join_v1.logo` pos la testo korektas la nomo dil fonta
proceduro en komento. La testita Git-objekto havis
`3cb510fe7fc7a69ae6fb5e72b3c6f696692691b9`.

La komenca stati por la du reala sufixi en tailreal venis de la host.
La oraklo sumas singla legala infanto per la distribuo di la unesma
fermo. `countResidual` kontrolas la komenca nombri. La privata host-kopio
di la lexikografiala kontrolilo uzas la sama sufixa distribuo nur por la
trairo. La originala dosiero dil ASK-kontrolilo restas baitope identa.
La host komparis 4244 etiketi e la retro-rango kun la faktorigita algoritmo
e kontrolis quar mala eniri. Videz `adapter.log`. Ol ne fabrikas logu di ASK.

## Du dividi en la referenco

En la reala selekto N havas 6765 decimal-cifri. La denominatoro havas
d=1692 cifri en bazo 10000. Por la du dividi di la 177-loka selekto
la unesma d−1 cifri di singla numeratoro formas nombro <10000^(d−1)≤N.
Do la 3382 komenca quociento-cifri esas nuli, e la resto esas la
lektita prefixo. La binara sercho por singla tala nul multiplikas
13-foye per pozitiva cifro, pose unfoye per nul. La 13 pozitiva provi
sola postulas 3382·13·1692=74390472 cifera multiplikadi. La tempo di
la ses provi ne esas mezuro di la durado di la du tota dividi.

`qa.fq.divmod` transdonas la resto e la nelektita cifri a la originala
`bi.mag.divmod.walk`. La provo refqr substitucas exakte un voko en
`bi.divmod.floor` en efemera kopio, kontrolas la inversa substituco,
e uzas la originala `test/normative_reference.logo`. La diagnostiko donas
la fluo e N. La atendita rango esas kalkulita aparte per BigInt. Nula
modifiko di la BI-overlay dil originala ASK-pordego. Ca provo ne kvalifikas
kom la originala ASK-exekuto.

## Kontrolar la registrita rezultaji

La dosiero `lokala.zip` havas 24 elementi, inkluzive la manifesto di 23
dosieri. SHA256 `53ab65a6d2288f45694fac258dd570eef9e72e94be920dee70bc215b2982c699`.
En vakua labor-kopio kun la subdosieruyi qa e test, la sequanta komandi
kontrolas la logi sen ripetar la Native-exekuti.

```sh
set -eu
d=qa/evidence/weave-join-20261212
p=qa/evidence/weave-prefix-20261212
(cd "$d" && sha256sum -c manifest.sha256)
echo "4c0116696dcd71ee40d36adf2670917af9f0ca2f7d04ea71cece47f7579c56c4  $p/wf.zip" | sha256sum -c -
unzip -q "$p/wf.zip" -d wf
(cd wf && sha256sum -c manifest.sha256)
mkdir arkivo proof refqr
unzip -q "$d/lokala.zip" -d arkivo
(cd arkivo && sha256sum -c manifest.sha256)
for i in tailmicro tailreal join joinfirst qprobe qfast; do cp -r "arkivo/$i" .; done
for i in tailmicro tailreal proof qprobe qfast refqr; do
  cp "$p/bi-optimized.logo" wf/diagnostic.log "$i/"
done
node qa/logo_weave_factor_walk_gate_v1.js preti proof
node qa/logo_weave_open_tail_gate_v1.js kontrolo tailmicro mikra
node qa/logo_weave_open_tail_gate_v1.js kontrolo tailreal reala
python3 qa/logo_weave_join_gate_v1.py kontrolo proof join
node qa/logo_weave_qdigit_probe_v1.js kontrolo qprobe
node qa/logo_weave_leading_zero_gate_v1.js kontrolo qfast
node qa/logo_weave_reference_probe_v1.js preti refqr
cmp refqr/walk.logo "$d/refqr/walk.logo"
cp "$d/refqr/walk.json" "$d/refqr/walk.log" refqr/
node qa/logo_weave_reference_probe_v1.js kontrolo refqr
node qa/logo_weave_host_count_adapter_v1.js wf/diagnostic.log nova
```

Por nova motivizita provo, generante la programo per `preti`, uzez
`qa/logo_weave_factor_walk_meter_v1.py` kun UCBLogo e la koncernata
dosieruyo por la 180-sekunda kontroli. Por refqr la komando esis
`timeout -k 5s 600s nice -n 8 python3 qa/logo_weave_factor_prefix_meter_v3.py "$LOGO_BIN" refqr`.
La verbo `kontrolo` postulas la exakta programo, logu e mezuri.

## Limo di 5778 dii

La vektoro havas 46 longesi de 123 e un de 120. Pos la 47 aperturi
restas 5731 simboli. La oraklo nombris la 47 legala bloki per re-kalkulo
pos singla selekto. La aparta DP kontrolis la totalo e sis infanti,
inkluzive la regiono dil aritmetikala transiro. Por singla bloko la
test-programo demandas la desrango di lua du extrema rangi e la
retro-rango dil un-etiketa prefixo. Ol kontrolas anke la interna rango
e la grandeso dil bloko.

La unesma exekuto atingis la kurta QA-limito 180 s, kodo 124, RSS
34860 KiB. La du dominala kontroli (5778 valida, 5779 refuzita) e la
kompleta markoj di bloki 1–29 konkordis. Ca exekuto ne pasis. La
kontinuo testis nur la bloki 30–47 en 43.804 s, kodo 0, RSS 28028 KiB.
La du logi kune kontenas exakte la 47 atendita markoj en ordino,
sen duoplo. La du programi konstruktas la sama enira stato.
La rekreo kontrolas la SHA256 dil du generita programi sen inkluzar
duplicata megabaito di entjeri en la arkivo.

```sh
set -eu
d=qa/evidence/weave-join-20261212
mkdir ceiling
cp qa/evidence/weave-prefix-20261212/bi-optimized.logo ceiling/
cp "$d/ceiling/walk.json" "$d/ceiling/walk.log" ceiling/
node --max-old-space-size=920 qa/logo_weave_ceiling_gate_v1.js preti ceiling
node qa/logo_weave_ceiling_resume_v1.js preti resto
cp "$d/resto/walk.json" "$d/resto/walk.log" resto/
node qa/logo_weave_ceiling_resume_v1.js kontrolo resto
```

La reala prefixo di 255 pozicioni e la plena sufixo di 3989 esas
separita provi. Ca kolektajo ne donas la stando di ta exekuti.
Nomi, materialigo di cutlets, la fina quinopo e Stadio 2 restas apertita.
