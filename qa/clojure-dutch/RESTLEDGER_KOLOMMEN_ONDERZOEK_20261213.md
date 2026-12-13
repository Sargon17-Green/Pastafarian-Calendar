# Ranggrenzen voor de deelrij en een afzonderlijk kolommodel

PC-BRANCH-CLOJURE-DUTCH · Clojure+Nederlands · 13 december 2026 · Fase 2 OPEN/NOT_ACCEPTED

De [vorige methode](RESTLEDGER_DEELRIJ_ONDERZOEK_20261213.md) weigert bij twee legale tussenrangen op de lokale grens van 100000 rijcellen. Het nieuwe [kolommodel](restledger_kolommen.py) heeft voor alle rangen van de drie vaste profielen een aantoonbare bovengrens. Voor P2122 zijn dat 99168 rijcellen. De bestaande eerste ACTIVE-boeking bij P2122 bedraagt 186693N. **De algemene poort van 100000N blijft dus dicht.** De twee grootheden hebben verschillende definities.

## Bewijsketen en reikwijdte

De werktak stond op ed61c9af25df5fdc3fa5b98666935f979864d52c met ouder 38beb681b3bd9c09f9f962bb41d80e1ca47a369f. De tien wijzigingen sinds de begrensde zevengevallenproef op e6cbefed912e93877db151129c2bbc8dfa052d83 raakten alleen qa/clojure-dutch. De oude deelrijbron en JSON komen overeen met blobs c45778da4441b39b13bba98f7a10389e446d85bc en df8846f0f1971940b34b68757205bc072c8c81e1. Beide rij-ID's en de actuele stuurvelden kwamen overeen.

- [Begrensde zevengevallenproef](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845088074) en [regressie](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845087381) op e6cbefed, beide poging 1. De Native-log noemt 168 tests en 272910 beweringen. Regressiearchief 16555728431 is opnieuw gecontroleerd op SHA-256 en CRC 12/12.
- [P520-v3](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978584282) op 39783ed59f396bb77b370bfea537a7b314b34bd1 en [weigeringen](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988335933) op ab594b00e02b15c76c9d91efa15f499604cde82b, beide poging 1. De taaklogboeken bevatten de verwachte bron-SHA's, artefactnummers en ZIP-hashes. Ook de bijbehorende naamcontroles op deze twee SHA's zijn geslaagd.
- Zeven plus drie plus één oorspronkelijke archieven opnieuw opgehaald. De [bewijscontrole](restledger_bewijscontrole.py) over de elf ZIP's en RESTLEDGER_RIJMODEL_20261212.json gaf byte voor byte de [eerder vastgelegde uitkomst](RESTLEDGER_BEWIJSCONTROLE_20261212.json). De drie afzonderlijke invoerarchieven 15427597263, 16382161237 en 16498357742 zijn gecontroleerd op ZIP-hash, CRC 3/3, 25/25 en 3/3, interne invoer- en orakelhash, project, positie, zoekbudget en rang.
- Alleen lokaal Python-onderzoek. Geen nieuwe CI- of Native-proef, geen vijfveldenaanroep en geen productiewijziging. Besluit A, [opt-incontract](RESTLEDGER_OPT_IN_EN_RIJMODEL_20261212.md) en [fasecriteria A–F](GENERIC_E2E_STAGE2_ACCEPTANCE_CRITERIA_2026-12-11.md) blijven intact.

## Waarom de vorige methode tekortschiet

Neem m maanden van lengte kᵢ, N dagen, doelpositie P, j geopende maanden en h reeds gebruikte actieve dagen na de openingen. De prefixlengte is j+h. Schrijf dⱼ = Σᵢ₌₁..ⱼ (kᵢ−1). De genormaliseerde rij heet Gⱼ(h) = Fⱼ(dⱼ−h). Noem de eerder bewaarde kopbreedte van rij j gelijk aan rⱼ. Een herstelvraag heeft h ≥ rⱼ en h ≤ dⱼ₋₁. Teruggaan naar een ouder verlaagt j en verhoogt h hoogstens met één. Daardoor blijft j+h ≤ P. De oude cache verwijdert alleen cellen onder een monotoon stijgende h, dus dezelfde cel wordt nooit tweemaal hersteld.

    opbouw D = Σ(j=1..m−1) (dⱼ+1)
    maximaal herstel H = Σ(j=2..m−1) max(0, min(dⱼ₋₁, P−j) − rⱼ + 1)

Voor deze drie profielen is de grens scherp. Open maand 2 meteen. Gebruik in rij j vanaf 2 steeds het laagste toegestane actieve symbool tot h=rⱼ₊₁ en open dan de volgende maand. Blijf in rij m−1 actief tot P. De gecontroleerde koppen stijgen en er zijn genoeg actieve dagen. De laatste rij bezoekt het gehele ontbrekende interval. Teruggaand bezoekt iedere rij zelf het begin tot de volgende kop. De twee ouders per ontbrekende kindcel vullen de rest tot de lage rand of de positiegrens. Deze redenering bepaalt de vraag boven de cap zonder ooit de geweigerde cellen te berekenen.

De rang van dit pad is één plus de som van de overgeslagen actieve massa's bij de openingen. De referentie berekent die massa's met een gewone rijopbouw in een eigen werkgebied. Alle andere keuzes zijn de lexicografisch eerste. Bij één resterende ongeopende maand geeft de som van binomialen het eindblok rechtstreeks. Het script toetst ook dat beide uiteinden van het getuigeninterval strikt binnen het bereik liggen.

| Profiel | D | H | Maximale vraag D+H | Uitvoering van de oude methode op de getuige |
|---|---:|---:|---:|---|
| P520 | 55974 | 10777 | 66751 | 66751, juiste prefix, blok en restrang |
| P2122 | 97394 | 65442 | 162836 | Geweigerd na 100000, vóór rij 24, h=156, positie 180 |
| P3332 | 69943 | 62205 | 132148 | Geweigerd na 100000, vóór rij 23, h=1059, positie 1082 |

Ook een andere vaste plaatsing van opgeslagen cellen alleen volstaat bij P2122 niet voor deze ouderrecursie. Voor elk van de 23 rijen j=22..44 bestaat een apart pad dat de eerste j maanden direct opent en vervolgens actief blijft. Elk pad vraagt in zijn rij h=0..2078 op, want d₂₂=2228 en P−44=2078. Tel in deze rechthoek alleen de verticale ouders met dezelfde h. Zelfs als alle 12735 plaatsen als vaste waarden beschikbaar zijn, blijven er minstens 35082 ontbrekende cellen verdeeld over ten hoogste 14814 gaten. Een gat van lengte g kost over de afzonderlijke aanvragen samen minstens g(g+1)/2 herstelcellen. De som is minimaal bij zo gelijk mogelijke gaten, namelijk 9360 van lengte 2 en 5454 van lengte 3. Minstens één aanvraag vergt dus ten minste ⌈60804/23⌉ = 2644 herstelcellen, boven de beschikbare 2606. Dit argument veronderstelt een verse opbouw per aanvraag en de oude expliciete ouderafhankelijkheid.

## Directe berekening vanaf vaste kolommen

Gebruik de bestaande rij-identiteit in de andere richting. Hier is k de lengte van de eerstvolgende ongeopende maand.

    Cⱼ(x) = binomiaal(dⱼ−x+k−2, k−2)
    Gⱼ(x+1) = Gⱼ(x) − Cⱼ(x) Gⱼ₊₁(x)
    Gₘ(x) = 1

Bewaar de hele eerste rij. Bewaar in de overige rijen alleen kolommen s die een veelvoud van b zijn met s ≤ min(dⱼ,P−j). De kleinste stap b van 1 t/m 7 die past wordt uitsluitend uit de geometrie bepaald. Het totale werkgebied bevat 3(N+1) plaatsen. Bouw aflopend in j. De tijdelijke waarden staan onderaan, de vaste waarden bovenaan. De nieuwe rij leest op elke h eerst het kind en schrijft de cel precies één keer naar haar tijdelijke of vaste plaats. Voor iedere rij moet dⱼ+1 plus alle tot en met die rij vastgelegde plaatsen passen. Na opbouw komen de tijdelijke plaatsen vrij voor ten hoogste m·b losse binomiaalcoëfficiënten per interval.

Voor een ontbrekende Gⱼ(h) neem s=b⌊h/b⌋. Kies uit h−1,…,s iedere dalende deelverzameling x₁>…>xₗ met ℓ ≤ m−j. De bijdrage is

    (−1)^ℓ · Gⱼ₊ₗ(s) · ∏(i=1..ℓ) Cⱼ₊ᵢ₋₁(xᵢ).

Dit volgt door de identiteit per kolom uit te werken. Iedere gekozen tweede term verhoogt de rij met één en keert het teken om. Bij rij m eindigt de vertakking. Het eindanker bestaat omdat s+ℓ ≤ h en d stijgt. De lege verzameling draagt Gⱼ(s) bij. Het script somt positieve en negatieve bijdragen afzonderlijk en eist een strikt positief verschil. Er zijn hoogstens 2^(b−1) termen. Er worden geen tussenliggende G-rijen gevormd. Eén direct berekende ontbrekende waarde telt als één herstelcel. Iedere term, losse factor, vermenigvuldiging en exacte deling is daarnaast zichtbaar in de metingen.

Tijdens selectie is het huidige bloktotaal al bekend. Per overgang wordt hoogstens Gⱼ(h+1) opgevraagd. Bij een opening worden de actieve massa's afgetrokken, bij een actieve keuze wordt de nieuwe basis exact uit het gekozen blok en de geraadpleegde waarde afgeleid. De actieve verhoudingen worden eerst met het algoritme van Euclides vereenvoudigd. De exacte deling gaat vóór de vermenigvuldiging. Hierdoor ontstaat geen overbreed product van een groot blok met een nog niet gereduceerde teller.

## Grens vóór uitvoering

D+P−1 is altijd voldoende voor de rijcellen van dit model zodra de plaatsing past. Voor de drie profielen geldt een scherpere grens. De eerste overgang gebruikt de bewaarde eerste rij. In de rijen 2..m−1 blijven hoogstens q=P−2 mogelijke opvragen over. Bij ACTIVE stijgt de gevraagde h met één. NEW kan in deze rijreeks hoogstens m−3 herhalingen veroorzaken. Een ontbrekende opvraag bij nul actieve dagen mag voor deze bovengrens fictief worden meegeteld. Een reeks van q opvragen bevat dus minstens ⌊max(0,q−m+3)/b⌋ veelvouden van b. De bovengrens stijgt monotoon in q. Direct openen tot rij m−1, gevolgd door uitsluitend de laagste legale actieve keuzes, realiseert de grens, omdat b>1 en P−m+1 ≤ dₘ₋₁.

    scherp totaal = D + P − 2 − ⌊(P−m+1)/b⌋

| Profiel | b | Vaste waarden | Plaatsen opbouw / selectie / grens | Canonieke cellen | Getuige oude maximum | Nieuw maximum | Weigering bij één minder |
|---|---:|---:|---|---:|---:|---:|---|
| P520 | 2 | 7637 | 7755 / 7703 / 10710 | 56042 | 56233 | 56248 | 56247, positie 519 |
| P2122 | 6 | 12125 | 12394 / 12395 / 12735 | 97608 | 99161 | 99168 | 99167, positie 2122 |
| P3332 | 7 | 10048 | 10250 / 10335 / 11103 | 70060 | 72798 | 72803 | 72802, positie 3332 |

Alle drie exacte grenzen zijn gehaald. Met één minder stopt een nieuwe instantie vóór de getroffen cel en geeft geen resultaat terug. Bij P520 is de laatste positie zelf een bewaard anker. De 832 cellen marge bij P2122 gelden voor iedere rang van precies dit geordende profiel op positie 2122.

Voor een permutatie van dezelfde lengtes geldt D=(m−1)+Σᵢ(m−i)(kᵢ−1). De gewichten dalen strikt. Omwisseling van een verkeerd geordend buurpaar geeft dus de extrema bij oplopende en aflopende lengtes. De intervallen zijn 52687..60529, 78607..106237 en 59293..87147. De aflopende P2122-permutatie wordt al vóór toewijzing van het werkgebied geweigerd. Dit is een synthetische geometrie. Er is geen kalenderdatum aan toegeschreven.

## Rekengrenzen en metingen

De voorcontrole gebruikt de bestaande numerieke plafonds uit [alternatieve_prefix.clj](../../src/pastafari/alternatieve_prefix.clj) en [p2122_admission.clj](../../src/pastafari/p2122_admission.clj), op de basis respectievelijk blobs 67d453a73fb6156f77d4d331269b7757d4b7e04e en dd5f4bc6702a0dcae058f75952a20919f45ceb0b. Het P2122-certificaat raakt alle drie de maxima voor scalaire stappen, bitwerk en gegevensvolume exact. De synthetische rangen gebruiken dezelfde numerieke grenzen uitsluitend voor de modelproef. Zij voldoen niet aan de vastgepinde rang-SHA van de productie-ingang.

- Elke rijwaarde, opbouwterm en elk blok is hoogstens het worteltotaal T. Voor x ≥ s geldt Cⱼ(x) ≤ Cⱼ(s) en Cⱼ(s)Gⱼ₊₁(s) ≤ Gⱼ(s). De absolute bijdrage van een deelverzameling, inclusief de oplopende deelproducten, is dus hoogstens Gⱼ(s). Voor j ≥ 2 is de som van alle absolute bijdragen hoogstens 2^(b−1)G₂(0) ≤ T. De laatste ongelijkheid volgt uit de expliciet gecontroleerde C₁(0) ≥ 2^(b−1). Rij 1 gebruikt geen expansie. De tellers voor de binomialen vóór deling zijn hoogstens 5778·2^5778, ruim binnen het kleinste W van 22470.
- Elk resultaat en elke operand wordt op woordbreedte gecontroleerd. De logische bewerkingen mod en div tellen beide bij de gedeelde deling met rest. Ook de ggd-stappen zijn geboekt. Voor mul, mod en div telt het product van de operandbreedtes, anders de hoogste operandbreedte plus één. De actuele numerieke rekenstappen worden geteld. Voor besturing reserveert het script afzonderlijk een conservatief aantal stappen van 64 bits. De controles van de individuele primitieve gebeuren na berekening, de plan- en celcontrole vooraf.
- Per bouwcel volstaan zes rekenstappen. Per overgang zijn er hoogstens 2^(b−1) termen van elk b+1 stappen, hoogstens b² verschillende factoren van maximaal 121×4 stappen en maximaal m actieve verhoudingen. Twee opeenvolgende reststappen halveren ten minste één keer de grootste waarde, dus 27 stappen volstaan voor positieve 13-bits invoer. Per actieve verhouding zijn 48 rekenstappen ruim genoeg. De overige 512 dekken onder meer de eventuele nieuwe binomiaal. De voorcontrole reserveert bovendien 256 besturingsstappen per element van de in het script gespecificeerde lusgrens. Dit is een analytisch model van de kern, zonder Python-interpreter, ZIP-controle of orakel. Eén numerieke bewerking kost maximaal W² bitwerk.
- Het werkgebied heeft één vaste omvang. Naast de rijen zijn er per aanvraag de vier reeksen profiel, geometrie, basisadressen en actieve aantallen, de prefix en een vast aantal losse variabelen. De expansie gebruikt maskers zonder recursiestapel. De piek van vier woorden per primitieve omvat bij deling twee operanden, quotiënt en rest. Dit is geen telling van de gehele Python-stapel of een JVM-heapmeting. De JSON vermeldt afzonderlijk de grens voor de gereserveerde plaatsen, werkelijk tegelijk bezette factorplaatsen, operatiepiek in bits, woordbreedtes en lokale procespiek.

| Profiel | Exacte delingen canoniek | Rekenkern canoniek | Bitwerk canoniek | Grootste woord / W | Bovengrens stappen incl. besturing | Bovengrens bitwerk incl. besturing |
|---|---:|---:|---:|---|---:|---:|
| P520 | 91506 | 520232 | 165156949459 | 17565 / 85722 | 237601556 | 17897469626976464 |
| P2122 | 292319 | 1600639 | 374211548439 | 22470 / 22470 | 3543159916 | 22066111977880368 |
| P3332 | 302737 | 1642653 | 232349391964 | 18946 / 88866 | 7077218714 | 706091693922164584 |

## Toetsing en reproduceerbaarheid

- 63 abstracte profielen met 3044 volledig opgesomde woorden. Over de passende stapgroottes 1, 2, 3, 5 en 7 samen 143952 controles van prefix, blok en restrang. Daarnaast 9008 afzonderlijke celvergelijkingen met een gewone opbouw en negen verwachte weigeringen. Kleine lengtes onder 4 dienen uitsluitend als abstracte proef.
- Twaalf grote selecties geslaagd. Per profiel zijn de canonieke rang, de ongunstige rang van de oude methode, de scherpe nieuwe grens en een extra pad met lange producten getoetst. De drie canonieke worteltotalen, prefixdigests en maand/dag komen overeen met de historische invoer en orakels. Blok- en restranghashes komen overeen met het vorige rijmodel. De getuigen gebruiken een afzonderlijke lexicografische constructie en gewone rijsommen of een gesloten binomiaal. Deze rijsommen delen de telidentiteit met het model. De kleine volledige opsomming en historische prefixorakels zijn onafhankelijk hiervan. Er is geen volledige canonieke maandweving gemaakt.
- In de extra proef wordt de eerste rij gekozen die de doelpositie met uitsluitend actieve vervolgstappen bereikt. Bij P3332 vereist dat 38 geopende maanden, zodat er nog drie over zijn. Een aanvankelijke voorwaarde dat er minstens b−1 ongeopend moesten blijven is vóór die proef verwijderd. De kleine proef en P2122 zijn aan de definitieve scriptbytes gekoppeld en leverden dezelfde inhoudelijke meetwaarden. Alle vier definitieve processen eindigden met code 0 en lege standaardfoutuitvoer.
- Python 3.12.16 met alleen de standaardbibliotheek, adresruimte 256 MiB, CPU zacht/hard 75/80 s, externe limiet 85+5 s per proces. Tijden klein, P520, P2122, P3332 respectievelijk 7,499906 / 8,568683 / 27,217082 / 31,131594 s. Piek-RSS 12672 / 32448 / 40280 / 32460 KiB. Deze tijden omvatten alle deelproeven per proces.
- [Script](restledger_kolommen.py) blob 1d8d4a8c4492be88d2d0f5adb0a0caf1b7bc7d29, SHA-256 a3f66e67abcdb600b9cecf462fc5426f6e701a10f6d9d67d2144cd102796e4ca. [Vier onbewerkte JSON-objecten in één lijst](RESTLEDGER_KOLOMMEN_20261213.json) blob 8aeac6de278abf9e49374cd7dcd3226b8e87339e, SHA-256 4f612cbdfa41bd8864233434e7f2c0a395b181d6a9c303b995f2727ef0146a82.

Voer onderstaande opdrachten uit vanuit de repositorywortel met de drie originele ZIP's als numeriek artefactnummer met extensie .zip in de huidige map. De vergelijking laat uitsluitend de variabele tijd en piek-RSS buiten beschouwing.

```bash
set -euo pipefail
map=qa/clojure-dutch
tijdelijk=$(mktemp -d)
for geval in klein 520 2122 3332
do
  timeout -k 5 85 python3 -S "$map/restledger_kolommen.py" . "$geval" > "$tijdelijk/$geval.json"
done
python3 -S - "$map/RESTLEDGER_KOLOMMEN_20261213.json" "$tijdelijk" <<'PY'
import json, sys
from pathlib import Path
oud = json.loads(Path(sys.argv[1]).read_text())
nieuw = [json.loads((Path(sys.argv[2])/f"{k}.json").read_text()) for k in ("klein",520,2122,3332)]
for reeks in (oud, nieuw):
    for x in reeks:
        del x["wandtijd_s"], x["piek_rss_kib"]
if oud != nieuw:
    raise SystemExit("Afwijkende meetwaarden")
print("Alle inhoudelijke meetwaarden gelijk")
PY
```

## Boekingsgrens en vervolg

De afzonderlijke nacontrole over de canonieke prefixen reproduceert de oude bedragen 5218257N, 13056276N en 8579804N. Onder de formule met bewezen NEW=1 blijven 3455694N, 9062099N en 5709134N over. Bij 100000N moet elke route met deze ACTIVE-groepen al vóór positie 2 weigeren, ongeacht de rang. Bij 5000000N vallen P2122 en P3332 uit op posities 43 en 73. Het Python-model is een rekenorakel en brengt geen van deze bedragen in productie in rekening. De lokale grens van 100000 rijcellen is aanvullend. De aantallen termen, tijdelijke coëfficiënten, controles, opslaginitialisaties en rijcellen mogen niet stilzwijgend als één nieuwe prijslijst worden gebruikt.

Volgende technische stap is een afzonderlijke Clojure-proef van de kolomidentiteit met echte meters, beperkte prefixuitvoer, dezelfde getuigen, exacte en één-lagere modelgrenzen en de aflopende P2122-weigering vóór opbouw. Houd de rekenproef gescheiden van een adapter die het bestaande groepsbudget vooraf controleert. Toets in die adapter dat een tekort vóór de eerste ACTIVE-groep geen selectie, naamwerk of datum oplevert. Een ander boekingscontract vergt een inhoudelijk eigenaarsbesluit. Behoud 128N, 100000N, 5000000N en alle fysieke en analytische grenzen. Geen herhaling van de oude Native-campagnes, geen integratie, wijziging van de dispatcher, merge of publicatie. Beperkte route historisch 7/7, algemene E2E historisch 0/7. Fase 2 blijft open.
