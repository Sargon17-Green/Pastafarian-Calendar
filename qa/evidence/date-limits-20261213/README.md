# Limiti dil yaro e kontrolo di kvin kampi

PC-BRANCH-LOGO-IDO. QA izolita ye la bazo
`42010945cad6b3375d1dfc43031a32217f3d1c29`. Stadio 2 restas apertita.
Ca dokumento distingas la aparta testi de la integra kalkulo.
Videz anke [la subpordego di ASK(4,32)](../ask-24-20261213/README.md)
e [la nomi e koteleti](../date-five-20261213/README.md).

## Lokala Native kun la kanonala aritmetiko

`src/exact_integer.logo` ye `f2c1a8aa5822423402cd5825255891183f0fc83c`.
Dek fonti serurita per Git-haketuri. Sen privata BI, fiksita CRT,
normativa kodo, SAUCE o ASK. UCBLogo 6.2.5, fonto
`a0215433f07384e4c42fe247525867f11e6f32f7`, manuala lokala konfiguro.
Limiti 600 s e 2 GiB VA po procezo. La du programi generas
sintezala eniri. Li ne sertifikas ke la selektili generis ta yari.

| Provo | Kontrolita eniro | Rezulto |
|---|---|---|
| dl | 252 dii e 3 monati, kun dato tra zero | 252/252 |
| dl | 252 dii e 47 monati, granda negativa yaro e negativa dii | 252/252 |
| dl | 5778 dii e 47 monati, granda pozitiva yaro e pozitiva dii | 5778/5778 |
| dl | 251, 5779, 5780 e 5781 dii | 4 refuzi |
| ds | 252, 253, 5777 e 5778 dii | 4 strukturi di non kampi |
| ds | 251, 5779, 5780 e 5781 dii | 4 refuzi |

La unesma provo kontrolis 6282 quinopi, inkluzive la preciza
katalogo-teksto e la interna dii di la koteleto e monato. Ol anke
inversigis la du unesma o la du lasta etiketi sen chanjar lia nombri.
Amba perturbadi devigas refuzo. Muro 13,727 s, CPU 13,690 s,
RSS 17564 KiB, ekir-kodo 0.

La refuzo da `qa.dk.records` livris vakua registri por nevalida
yaro. Por izolar la specala gardo di `qa.dd.make`, la duesma provo
livris omna sis registri e la tuta teksado, anke por la nevalida yari.
La monato-geometrio sola posibligas 47 × 123 = 5781, dum la yaro
esas limitita per 5778. La ok kazui pasis. Muro 1,148 s, CPU
1,142 s, RSS 11264 KiB, ekir-kodo 0. La QA-kandidato gardas 5778
ante la voko di la monato-geometrio.

La kruda programi, logi e mezuri esas en `lokala.zip`, 59846 baiti,
SHA-256 `6ea780e199dded6f426bc925b554f80c53350102777c45b7be2f14c2b3d39882`.
CRC 9/9 e interna manifesto 8/8. La komuna Python-lansilo ricevas
la generatoro kom argumento. La du regenerita programi konkordis
baitope kun la exekutita programi.

## Relektado sen nova Native-exekuto

De la radiko dil brancho kun Python 3.11+ en Linux.

```sh
set -eu
p=qa/evidence/date-limits-20261213
(cd "$p" && sha256sum -c manifest.sha256)
unzip -tq "$p/lokala.zip"
unzip -q "$p/lokala.zip" -d limiti
(cd limiti && sha256sum -c manifest.sha256)
python3 qa/logo_date_limits_v1.py kontrolar limiti/dl
python3 qa/logo_date_span_v1.py kontrolar limiti/ds
```

## Historio di la integra pordego

[49110286467](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110286467/job/151068222834)
ye `199d05e3c8a25f2a7552ac556f0150481e92e491` falis ante la kalkulo.
La komparo per `qa/*.logo` inkluzis la nova arkivita kopio di la
programo di ASK. La sola dosiero en la Git-difero di la kontrolo esis
`qa/evidence/ask-24-20261213/driver.logo`. La posta manifesto esis
vakua. Artifakto 16674403524, 146 baiti, CRC 1/1, SHA-256
`b493cbbf7cdd7a74a536d75a6472ca87f0efe39eb86211bc3766627459f24e26`.
Nula Native-rezulto. La korekto chanjis nur la laborfluo, seruris
tota qa/ ye la parento kun la arkivo, kontrolis la arkivita programo
e registris la SHA ante la fonto-komparo.

## Acepto di la QA-subpordego di yaro 5000

[49110387658](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110387658/job/151068542746)
ye `42010945cad6b3375d1dfc43031a32217f3d1c29`, provo 1, omna 11
pasi sucesis. `integra.zip` esas la originala artifakto 16675666211,
76505 baiti, SHA-256
`4d7910055cfbca35a7c411e0854c96617b18c2f7a4f287b010fa3df3ed2b9e05`.
CRC 17/17 e manifesto 16/16. La preiranta ASK-manifesto, la programo
e la dosiero di la oraklo konkordas baitope kun la lokala kontrolo.

UCBLogo 6.2.5, ekir-kodo 0. Muro 1311,57 s, CPU 1311,48 s,
RSS 142708 KiB. Un procezo, limiti 2400 s e 2 GiB VA. La kalkulo
komencis per la persistita tabelo di pordegi e la kalkulo-dio.
`qa.gy.anchor` selektis rango 15/43. Nula eniro di la konocata
rango o vorto di teksado aden la kandidato. Pos la sep ASK-selekti,
la nova listo di 4244 etiketi e la retro-rango konkordis kun la
aceptita ASK. Un CRT-uzo, 4244 retro-klefi, nula manko.

Native 52 + 164 = 216 kontroli, inkluzive 151 referenca dii.
`DD_SUMO 4244 151 216`, `DD_DATO_PASIS`, `DF_INTEGRA_PASIS`.
La sendependa rekonstrukto, repetita de la elpakita artifakto,
konfirmis omna 4244 dati e 4243 transiri. La SHA-256 di la
serialigo di la dati esas
`1ff21fe7ce9bfb072f7ebc9967967d35a0de2b4d5a4737d07abf6272d6ec4126`.
La normativa parto kontrolas la selekto de dato sur strukturo
kun aparte kontrolita kampi. La normala rekursiva konstruado
de la tuta strukturo ne esis exekutita por singla dio.

## Provo sen fixigita koeficienti

`qa.dg.start` kalkulas la komencala vektoro per unu tabelo.
La lasta strato uzas la identeso
`sum(C(t+m−2,m−2),t=0..u) = C(u+m−1,m−1)`.
Por la cetera strati, la sumo uzas la sequanta strato ye
`u+m−1`, strikte super la aktuala indico. La kalkulo do povas
surskribar pozicioni en kreskanta ordino. `qa.dg.choose` uzas
la vera ASK(4,32), D21, la desrango e la retro-rango di v3.
La eniro di ca aparta testo inkluzas la ses pelvi e la ordino
de la aceptita ankro. Ol ne rekalkulas la SAUCE-proceduro.

`generala.zip` havas 15872 baiti, SHA-256
`04d80d0179f5f4922e4700969eb14a557bf022b15725816002da0cf015d70fc5`.
CRC 16/16, manifesto 15/15 e 22 fonto-seruri. La unesma
provo dg0 haltis pro mankanta `monster.stage02.normalize` malgre
ekir-kodo 0. Nula testo pasis en dg0. La korektita programo
inkluzis `src/stage02_boundary.logo`.

Lokala dg kun kanonala BI, sen CRT e sen la fixigita G. Kin
vektori, de qui quar havas 252 dii. La mikra vektoro [4 4]
testas nur la teksado. La Python-kontrolo kalkulis la fluo e la
rango. JavaScript BigInt kalkulis la nombro di kontinui per
enmeto, por omna 4768 legala bloki en 1016 pozicioni.
La kin kalkuli e ok refuzi pasis. Muro 9,896 s, CPU 9,890 s,
RSS 11392 KiB, ekir-kodo 0.

Por la 45 reala longesi, la provo `di` mezuris 4096 elementi di la lasta
strato e 512/3975 di la prelasta. La kin marki konkordis kun
aparta binomiala sumi. Muro 8,159 s, CPU 8,104 s, RSS 31372 KiB,
ekir-kodo 0. La limiti di `dg` e `di` esis 600 s e 2 GiB VA.

La Python-modelo riproduktis omna 46 koeficienti e nur pose
komparis li kun `wf/corners.json`. La 44 strati pos la komencala
strato havas 93299 elementi. Kun la nuna `qa.fx.mul`, la modelo
nombras 752983634 produkti di bazo-1000000 ciferi, exkluzante
la rekta kazui di faktoro 1. La maxim kustoza strato segun ta
mezuro esas 23, kun 32265874 produkti. La 512-elementa prefixo
reprezentas nur 154031 produkti. Ne extrapolez tempo de ta prefixo.
Nula plena Native-rezulto por la 45 monati sen fixigita G.

## Reprodukto di la diferenciali

En neta dosieruyo dil brancho, kun Python 3.11+ e Node.js.
La arkivo di la ankro devas esar extraktita anke por la oraklo
di la integra dato.

```sh
set -eu
p=qa/evidence/date-limits-20261213
(cd "$p" && sha256sum -c manifest.sha256)
unzip -q "$p/integra.zip" -d d7
(cd d7 && sha256sum -c manifest.sha256)
unzip -p qa/evidence/date-five-20261213/lokala.zip yr.zip > yr.zip
unzip -q yr.zip -d yr
(cd yr && sha256sum -c manifest.sha256)
python3 qa/logo_date_oracle_v1.py integra d7/native.log qa/evidence/ask-24-20261213/native.log > kontrolita.log
diff d7/host.log kontrolita.log
unzip -q "$p/generala.zip"
sha256sum -c manifest.sha256
sha256sum -c dg/fonti.sha256
unzip -q qa/evidence/weave-prefix-20261212/wf.zip -d wf
python3 qa/logo_date_general_gate_v1.py kontrolar > dg/relektita.json
diff dg/verify.json dg/relektita.json
node qa/logo_date_general_check_v1.js dg/relektita.json
python3 qa/logo_date_general_meter_v1.py kontrolar
python3 qa/logo_date_general_cost_v1.py > dg/modelo.log
diff dg/cost.log dg/modelo.log
```

## Restanta laboro en Stadio 2

Optimigar la nefixigita preparo. Mezurar la mezala strato kun
la vera operand-longesi e kontrolar kontre exakta binomiala sumi.
Konservar la omna 46 valori, la fluo, la rango e la plena vorto.
La aktuala 216-aserta QA-pordego uzas la serurita ankro-koeficienti
e privata aritmetiko. La generala produktala voyo devas donar
la quinopo de la du dii, kun la pordegi, la sercho di yaro e la
necesa strukturo, sen dependi de QA-artifakti. Postulez sendependa
diferencialo, Native e regresi ye la exakta fonto-SHA ante plena
acepto di Stadio 2. Nula promocio, kunfando o publikigo per ca QA.
