# Logo + Ido — retro-rango di la 255 unesma etiketi

PC-BRANCH-LOGO-IDO. La pordego di la inversa direcino en
`1edaea1382fc21f8f34b775c63744bd45834b776` pasis en izolita lokala
UCBLogo. La originala CI-runo 48990949880 restas falinta. La 24 aserti
di ASK(4,32) e Stadio 2 restas neaceptita.

## Pruvi

La nova Native-programo lektis la vektoro, la 46 G-pezi e FP_V, la
prefixo efektive produktita per Logo en GitHub. Ol ne recevis q, la
komenca rango, la atendita intervalo o la sufixo. Nur la inversa
direcino uzis la nova interna kalkulo kun du pari di arrayi. La
[renovo di la binomiali](koeficienti.md) esis separita experimento.

| Parto | Rezulto | Muro-tempo | Maxima RSS |
|---|---|---:|---:|
| CI, prefixo e komenco di retro-rango | FP_V, FP_Q, FP_N kompleta. Limo pos inversa marko 96, kodo 124 | 2400.00 s | nekonocata por Logo |
| Lokala sufixo, pozicioni 256–4244 | desrango e inversa rango, kodo 0 | 2074.657 s | 31212 KiB |
| Lokala nova retro-rango, pozicioni 1–255 | 15 progres-marki, FI_V, FI_LO, FI_N, FI_FIN, kodo 0 | 1860.805 s | 68016 KiB |

La lasta exekuto uzis 1855.200 s di CPU. VA 2 GiB, limo 2400 s.
UCBLogo 6.2.5, fonto `a0215433f07384e4c42fe247525867f11e6f32f7`,
lokala konfiguro per GCC e libtinfo, exekutilo SHA256
`df6b0008dee1d8fc3d23970ff72804be06d3526b7512db766fa83927183d2005`.
La GitHub-konstruo uzis autoconf.

`inversa.zip` havas 101612 baiti, SHA256
`ab397befc4828422fd3ede8b7a6f3cc4ac80ae1b2298d0e377184401f9ca2f0c`.
CRC 5/5, manifesto 4/4. La oraklo verifikis 9521 legala bloki di la
prefixo e la inversa intervalo. La aparta DP kontrolis la komenca
nombro e la nombro di permuturi pos la 255ma selekto.

## Kion pruvas la kunligo

FI_V egalas FP_V. FI_N egalas FP_N e la nombro di sufixi kalkulita
direte per produkto di binomiali. La retro-rango de la Logo-sufixo en
FT_2 egalas FP_Q. La identeso FI_LO + FT_2.rango − 1 redonas exakte la
diagnostikala rango kun 6764 decimal-cifri. La tri exekuti kune donas
la 4244 etiketi en la korekta ordino e la inversa rango. La du kompari
di legala bloki en host kovris 9521 + 175993 = 185514 bloki.

La kontrolilo en Python lektas la quar ZIP-arkivi sen exekutar ilia
kontenajo. Ol rekalkulas anke la selekto per la 177 membri dil fluo,
la nombro di singla etiketo e la ordino di la unesma e lasta apari.
Ol refuzis sis chanjita kunligi. Videz `ligilo.log`.
La tempo di la tri separita procezi ne mezuras la tempo di un integra
exekuto. La prova sufixo komencis de stato kalkulita en host, konfirmita
pose per FP_Q e FP_N. Nula host-stato rajtas remplasar la dinamika
transiro en la definitiva testo.

## Reproduktado sen nova Native-exekuto

Uzez vakua labor-kopio kun qa e test, Python 3.12 e Node 24.

```sh
set -eu
d=qa/evidence/weave-inverse-20261212
h=qa/evidence/weave-portions-20261212
p=qa/evidence/weave-prefix-20261212
(cd "$d" && sha256sum -c manifest.sha256)
(cd "$h" && sha256sum -c manifest.sha256)
python3 qa/logo_weave_portions_check_v1.py > kunligo.log
cmp kunligo.log "$d/ligilo.log"
unzip -q "$p/wf.zip" -d wf
unzip -q "$h/fp.zip" -d fp
unzip -q "$h/sufixo.zip" -d ft
unzip -q "$d/inversa.zip" -d fi
for i in wf fp ft fi; do (cd "$i" && sha256sum -c manifest.sha256); done
cp -r ft/tailfull .
cp -r fi/inverse .
cp "$p/bi-optimized.logo" inverse/
node --max-old-space-size=960 qa/logo_weave_inverse_255_gate_v1.js kontrolo inverse > inversa.log
cmp inversa.log inverse/verify.log
```

## Sequanta teknikal laboro

La sufixo sola bezonis 86.4% dil integra limito. La inversa prefixo
sola bezonis 77.5%. Nova senchanja integra provo ne havas
suficanta motivo. Konservez la 24 aserti e la seruri di BI e CRT.

1. En izolita QA, kombinez la du array-pari kun la renovigata
   binomiali. Mezurez aparte la kosto di la produkto por nova etiketo,
   la aktualigo di G e la sercho inter apertita etiketi.
2. Kontrolez sur la reala stati la omiso di la unesma sustraho en
   `qa.fj.lower` nur se nula sequanta lektado dependas de ol. En
   `qa.fj.walk` la aktuala N esas konservata aparte e la kalkulo por
   nova etiketo uzas la **duesma** G. La koeficiento B dil unesma
   etiketo devas ankore renovesar. Ne aplikar ca hipotezo a
   `qa.fw.walk`, qua lektas la unesma aktualigita G.
3. Reduktez la kosto di la sufixo en amba direcioni. Ante nova integra
   provo postulez exakta kontrolo di la du intervali, la negativa kazi
   e la limiti, sen enirar la vorto, la transira poziciono o la rango
   di la oraklo en la desrangilo. La privata divido-provo ne chanjas
   la kondicioni por la originala pordego.

La nomi, materialigo di cutlets e fina quinopo di Appendix A restas
apertita. Nula transiro a Stadio 3.
