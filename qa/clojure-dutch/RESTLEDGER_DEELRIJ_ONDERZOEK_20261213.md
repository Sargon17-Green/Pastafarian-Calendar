# Gedeeltelijke rijreconstructie met exacte deling

PC-BRANCH-CLOJURE-DUTCH · 13 december 2026 · Fase 2 OPEN/NOT_ACCEPTED.

## Uitgangspunt en afbakening

Uitgevoerd vanaf de geverifieerde werktak 38beb681b3bd9c09f9f962bb41d80e1ca47a369f. Beide project-ID's in het rekenblad en het vervolglogboek kwamen overeen; de actuele NEXT betrof ontbrekende rijintervallen. De [vorige rijproef](RESTLEDGER_OPT_IN_EN_RIJMODEL_20261212.md) en de eerdere Native-bewijzen blijven ongewijzigd. De afzonderlijke negatieve run 48988335933 is opnieuw als completed/success, poging 1, op ab594b00e02b15c76c9d91efa15f499604cde82b bevestigd. Geen herhaling van die Native-run. Geen productieaanroep, nieuwe kalenderberekening, tariefwijziging of automatische integratie.

## Constructie en invariant

Schrijf d_j = som(k_i−1, i=1..j), h = d_j−a, en G_j(h)=F_j(d_j−h). De eerder bewezen rijrecursie levert voor 0 ≤ h ≤ d_(j−1):

    G_j(h) = [G_(j−1)(h) − G_(j−1)(h+1)] / C(d_(j−1)−h+k_j−2, k_j−2)

G_(j−1)(d_(j−1)+1)=0 is uitsluitend de grenswaarde F_(j−1)(−1). De deler is strikt positief. Het verschil moet positief en de deling exact zijn. Voor h > d_(j−1) ontbreekt de voorgaande rij: die waarden (a=0..k_j−2) zijn niet via deze identiteit afleidbaar en worden daarom bij de oorspronkelijke opbouw bewaard. Bewaar ook de volledige eerste rij. Verdeel de overige plaatsen geometrisch over de bovenranden, zonder rangkennis; alle plaatsen van het oorspronkelijke werkgebied en de blijvende randen samen blijven binnen 3(N+1).

Vraag alleen een werkelijk benodigde cel op; bereken ontbrekende ouderwaarden recursief en tel elke nieuw herstelde cel afzonderlijk. De afhankelijkheden gaan naar een lagere rij, dus eindigen bij een bewaarde waarde of de grens. Bij ACTIVE neemt h met één toe, bij NEW blijft h gelijk. Verwijder daarom alleen afgeleide waarden met index kleiner dan de actuele h. Zij kunnen door geen latere aanvraag worden gebruikt, want de afhankelijkheden verhogen h hoogstens verder. De opslag- en schrijfgrenzen worden vóór het schrijven van iedere herstelcel getoetst. De opbouw telt eveneens elke DP-cel; 100000 is een extra lokale modelgrens, geen vervanging van de bestaande 100000N-groepsboekingspoort. De gehele aanvraag geeft bij weigering geen resultaat terug. De grensproeven gebruiken een verse opbouw.

## Uitgevoerd bewijs

De drie originele archieven 15427597263, 16382161237, 16498357742 zijn opgehaald en opnieuw gecontroleerd op ZIP-SHA-256, CRC (3/3, 25/25, 3/3), invoerhash, orakelhash, project-ID, positie, zoekbudget, ranghash en onafhankelijk worteltotaal. Het model vergelijkt de prefixdigests en eindmaand/dag met de historische orakels, en blok- en restranghash met de vorige rijproef.

| Profiel | Opbouw | Herstel canoniek | Totaal canoniek | Totaal rang 1 | Piekplaatsen / grens |
|---|---:|---:|---:|---:|---:|
| P520 | 55974 | 0 | 55974 | 55978 | 10695 / 10710 |
| P2122 | 97394 | 1250 | 98644 | 97414 | 12713 / 12735 |
| P3332 | 69943 | 0 | 69943 | 69980 | 11083 / 11103 |

27 canonieke en randaanvragen (9 per profiel) voltooid: oorspronkelijke rang, eerste en laatste rang, beide uiteinden van het gekozen prefixinterval, oorspronkelijke rang ±1 en beide aangrenzende blokken. De uiterste woorden zijn bovendien tegen een afzonderlijke directe keuze van het laagste of hoogste geldige symbool getoetst. Geen volledige canonieke maandweving berekend. Bij kleine profielen is een volledige opsomming juist het onafhankelijke referentie-orakel: 63 profielen, 3044 woorden, 29163 prefix-/blok-/rangcontroles, 6527 herstelcellen over afzonderlijke aanvragen. Drie ongeldige exacte delingen geweigerd. Klein grenspaar (2,2,2), rang 1: 6 geslaagd, 5 geweigerd.

P2122 met verse opbouw: exact 98644 geslaagd; 98643 geweigerd vóór herstelcel (rij 44, h=211), bij prefixselectiepositie 255. 97394 opbouw + 1249 herstel = 98643; geen teruggegeven prefix, cache leeggemaakt. Dit is een echte grensproef van het model, geen verklaring over de groepsboekingsgrens of Clojure.

## Reproduceerbaarheid en beperkingen

- [Uitgevoerd script](restledger_deelrij.py), Git-blob c45778da4441b39b13bba98f7a10389e446d85bc, SHA-256 883bd082d3fcf67acfaab290e8d03a91ecddc3dcf6e4c9caf509dadaa3f77449.
- [Onbewerkte JSON-uitvoer](RESTLEDGER_DEELRIJ_20261213.json), Git-blob df8846f0f1971940b34b68757205bc072c8c81e1, SHA-256 c2f60d2142d9561f72e32267d6634bb1338d1eeccef6b05f8e8962fc276f082e. Beide blobs zijn tegen de werkelijke lokale bytes geverifieerd.
- Python 3.13.5; `timeout -k 5 85 python3 -S restledger_deelrij.py .`; CPU zacht/hard 75/80 s, adresruimte 256 MiB; exit 0, stderr 0 bytes, 5,305462 s, piek-RSS 44672 KiB. Eerste poging met normale site-initialisatie kreeg MemoryError omdat de lokale Python-installatie al circa 416752 KiB virtuele ruimte bij de start innam; -S voorkomt het onnodig laden van sitepakketten zonder de 256 MiB-limiet te verruimen. De uiteindelijke proef gebruikt alleen de standaardbibliotheek. De scriptmeter telt DP-cellen en waardeplaatsen, niet alle tijdelijke gehele getallen, referenties of scalaire/bitbewerkingen; RSS is lokaal en geen Clojure-heapmeting.

De groepsboekingen blijven bij NEW=1 en ongewijzigde ACTIVE respectievelijk 3455694N, 9062099N en 5709134N. Bij 100000N weigeren de eerste ACTIVE-groepen al op 114177N, 186693N en 147961N. Het geslaagde rijmodel bewijst geen nieuwe boeking of volledige algemene datumselectie. Ook de Clojure-analytische grenzen (scalaire bewerkingen, bitwerk, gegevensvolume, woordbreedte), cgroup, heap en watchdog blijven bindend en zijn niet door deze Python-proef bewezen. Beperkte route 7/7 historisch; generieke E2E 0/7; fase 2 OPEN/NOT_ACCEPTED.

## Vervolg

Onderzoek de ongunstigste tussenrangen en geometrieën, in het bijzonder de slechts 1356 resterende rijschrijfacties voor P2122. Zoek doelgericht naar tegenvoorbeelden en een vooraf toetsbare bovengrens; meet ook exacte delingen, tijdelijke woorden en analytisch werk. Behoud alle bestaande routes, tarieven, limieten en weigeringen. Indien een nieuwe selectiemethode onder dezelfde contractgrenzen technisch mogelijk blijkt, ontwerp en toets uitsluitend een geïsoleerd model met onafhankelijke orakels. Een inhoudelijk ander boekingscontract vergt afzonderlijk eigenaarsbesluit. Geen stilzwijgende integratie, herhaling van reeds aanvaarde proeven, faseovergang, main, merge of publicatie.
