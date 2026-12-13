# Kvin kampi por la yaro 5000

PC-BRANCH-LOGO-IDO. Stadio 2. Izolita QA ye bazo
`e86561d935af1316cb5fd082fd316387a322ff0c`. La du lokala testi sube
esas aparta. Li ne pruvas la integra konstruado en un procezo.
La kontrato restas `QA_STAGE2_APPENDIX_A_FIVE_FIELD_DATE_CONTRACT_20261209.md`.

## Origino dil eniri

La pordegi venas de [46505369536](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46505369536),
tasko 142154064312, provo 1, Git `1e50d24edf7cf70d5841461fc19ceb08d2dbbc8a`,
artifakto 15420888908. La ZIP en `lokala.zip` havas SHA-256
`db3f58cca2ee88b272147ec6778b3ca7b48cefde94811e1d0439930e2d64bc3c`.
CRC e manifesto 7/7 pasis. La kandidato rekonstruktas la 24 pordegi
de la signizita interspaci. La oraklo lektas la separita akumulita
distanci. Kovro de −6158 til +6356 cirkum la kalkulo-dio inkluzas ±5778.

Korekto di anciena rezumo en la kalkultabelo. La du originala raporti
en `yr/native.log` kontenas `[43 [1 [15]] …]`. La unesma 1 en la BI
esas signo. La rango esas **15**, la nombro di kandidati esas 43.
La savajo di la apuda trairo konfirmas la sama rekordo. Videz
[47574806408](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47574806408),
tasko 145845586271, provo 1, Git `3d0ff95058482095ed83cf2cabfa58b91a92ddd7`,
artifakto 15957162206, SHA-256
`594a22f141984ed8b70535c3533b1eb55ca2d34c472ca717c7f0401c047b14b9`.
CRC e manifesto 27/27 pasis. La du logi konfirmas 8 e 33 kontroli.

La lokala UCBLogo 6.2.5 uzas `a0215433f07384e4c42fe247525867f11e6f32f7`,
manuala konfiguro e la privata BI-kopio de la ASK-provo kun exakta
divido. La konfiguro diferas de autoconf en GitHub. Videz la fonti
en `../weave-ask-budget-20261213/lokala.zip`. Nula chanjo di src o test.

## Nomi e koteleti

La anciena `qa.nd.ask.select` havas explicita kondiciono N ≤ M.
La kazo di kin nomi ja kontrolita ne atingis la larja voyo.
Por la 47-monata katalogo, P(47,24) ≤ 2^127−1 < P(47,25).
`qa.dk.select` uzas la existanta dispecigo D21, kun sigili 22 e 33
por la respektiva katalogi di 17 e 47 nomi. La kandidato kontrolas
la inversa rango. La sendependa Python-oraklo uzas la radiki en
inversa ordino, sen la bloki di la Logo-kandidato. Ol derivas la
flui de la ses pelvi e lia ordino pos la komparo kun `nr.sauce`.

`dk` pasis 77/77, ekir-kodo 0, muro 62,899 s, CPU 62,685 s,
RSS 13960 KiB, limiti 1200 s e 2 GiB VA. La vera ASK(2,20) donis
sis koteleti. Per ASK(2,21) la nepre atingenda prefixo esas 4, rango
9 inter 15, partiso `[1 2 1 2 1 1]`. La nomo-indici per ASK(5,22)
esas `[15 17 10 14 8 13]`. Omna sis registri konkordas kun
`nr.materialize.cutlets`. La kandidato serchas indico → dio nur en
la tabelo. ASK(3,30) donis 45 monati. La kontroli di ASK(5,33)
inkluzis 24, 25 e 45 nomi. La kazo di 45 bezonas la larja voyo.

## Dati

`dd` uzis la supre kontrolita nomi e registri, la longesi de
`wf/diagnostic.log` e la vorto de la integra trairo v3, artifakto
16672014705. Por ta aparta testo la vorto esas eniro.
La etiketi en Logo komencas ye 1. La SHA-256 di la listo de etiketi
komencanta ye 0, separita per komati, esas
`b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f`.

La proceduro di la kandidato kontas apari en un trairo. La oraklo
rekonstruktas la longesi per dinamika programado sur fenestro di
sumo e ASK(3,31). Ol kolektas la pozicioni aparte por singla monato
e derivas la nomi de la frozita katalogo. La kontrolo di la referenco
uzas la senchanja fino di `nr.calendar.date` de la selekto di koteleti
til la quinopa ekiro, kun la jam konstruktita strukturo. Ol ne
reexekutas la rekursiva `nr.build.structure` por singla dio.

La Native-provo pasis 164/164 inkluzive 151 diferencali. Muro
10,125 s, CPU 10,100 s, RSS 15384 KiB, ekir-kodo 0, limiti 600 s e
2 GiB VA. La 151 diferanta dii esas la unesma, meza e lasta aparo
por singla monato e koteleto, inkluzive amba yaro-limiti. La
sendependa kontrolo pasis 4244/4244 dii e 4243/4243 transiri. La
unesma dato esas `[5000, Akad, 1, kamelo, 1]`. La lasta esas
`[5000, rivero, 218, joyo, 105]`. La 16 unuopa perturbadi en kopii
esis omna refuzita.

## Relektado di lokala pruvi

De la radiko dil brancho en neta labor-dosieruyo kun Python 3.11+.

```sh
set -eu
p=qa/evidence/date-five-20261213
(cd "$p" && sha256sum -c manifest.sha256)
unzip -tq "$p/lokala.zip"
unzip -q "$p/lokala.zip" -d lokala
(cd lokala && sha256sum -c manifest.sha256)
unzip -q lokala/yr.zip -d yr
(cd yr && sha256sum -c manifest.sha256)
python3 qa/logo_date_oracle_v1.py lokala lokala > lokala.log
diff lokala/lokala-verifiko.log lokala.log
python3 qa/logo_date_oracle_v1.py refuzi lokala > refuzi.log
diff lokala/refuzi.log refuzi.log
```

`fonti.sha256` seruras la 49 Logo-dosieri e du Python-kontrolili.
La quar generita dependi apartenas a la QA-medio di ASK.
`prov5/preti.log` kontrolas 14 proceduri. `prov5/fmt.log` kontrolas
ke la fluo, N, rango e retro-rango restas quar aparta elementi
malgre la aplanigo per `sentence`. Ta testi ne exekutis la integra
kandidato.

## Kondicioni por la integra provo

Nur pos la verifikita 24 aserti e la independanta kontrolo di ASK(4,32).
Un sola Native-procezo, 2400 s e 2 GiB VA. `qa.df.assemble` ricevas
la tabelo e la kalkulo-dio. Ol rekalkulas `qa.gy.anchor`, la kontexto
e la sep ASK-selekti en la ordino 20, 21, 22, 30, 31, 32, 33.
La kontrolilo lektas la oraklo-dosiero nur pos la kalkulo.
Komparez omna non kampi, la teksado e retro-rango, la 151 referenca
dati, omna 4244 quinopi e la transiri. Postulez 52 + 164 = 216
kontroli, ekir-kodo 0, `DD_DATO_PASIS`, `DF_INTEGRA_PASIS`, la
fonto-haketuri, kruda logi, resursi, SHA-256, ZIP-CRC e manifesto.
La du lokala testi ne sumizesas por aceptar la integra provo o Stadio 2.
