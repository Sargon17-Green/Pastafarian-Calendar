# Opt-in voor restledger-v3 en onderzoek naar gedeelde tellingen

PC-BRANCH-CLOJURE-DUTCH · 12 december 2026 · Clojure+Nederlands

**Fase 2 blijft open.** De afzonderlijke P520-kandidaat weigert bij 100000N vóór de eerste actieve groep. Het nieuwe rijmodel reproduceert de drie canonieke binnenprefixen. Ongewijzigde ACTIVE-kosten sluiten voor P2122 en P3332 ook 5000000N uit bij dezelfde groepsvolgorde. Geen integratie, tariefwijziging, dispatcherwijziging of faseacceptatie.

## Vastgestelde uitgangssituatie

De werktak stond op [07ae9aed](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/07ae9aed4f3d2f31636ff2410557f4a27f33764e), één commit na c1f50f27c400f10f716b254df75c2aac40cf27ea. De acht commits sinds de geteste e6cbefed912e93877db151129c2bbc8dfa052d83 veranderden uitsluitend bestanden onder qa/clojure-dutch. De eerdere [Native-campagne](P520_RESTLEDGER_V3_NATIVE_EVIDENCE_20261212.md) blijft op de aparte [kandidaat 39783ed5](https://github.com/Sargon17-Green/Pastafarian-Calendar/tree/39783ed59f396bb77b370bfea537a7b314b34bd1/qa/clojure-dutch/restledger-v3). De drie eerder geslaagde proeven zijn niet opnieuw gestart.

- [DISCOVERY24-v1](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845088074) leverde zeven afzonderlijke gevallen. De zeven oude archieven zijn opnieuw gecontroleerd op identiteit, manifest, vijf velden, versienummer, route, cap en boeking. Alleen de begrensde zeven paren zijn bewezen.
- [Regressie op dezelfde oude SHA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845087381), taak 150195168694, rapporteert 168 tests en 272910 beweringen, 0 fouten en 0 uitzonderingen. Het log vermeldt 0 bewezen en 7 geweigerd bij 100000N. Verify 150195169111 is geslaagd. Artefact 16555728431 heeft SHA-256 c72090f6a875ab4c1508bc55395dd2c87a796554516a8bd3b391c7c723627d28, CRC 12/12. Overgeslagen taken leveren geen bewijs.
- [V3 op 39783ed5](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978584282) en Names Lock 48978584290 zijn voltooid. De drie ZIP's zijn opnieuw gekoppeld aan de logboeken en SHA. De berekende P520-prefix, het worteltotaal, het laatste bloktotaal en de restrang van het nieuwe rijmodel komen overeen met het eerdere exacte resultaat. De vijf velden blijven historisch bewijs.
- [Besluit A](P520_RESTLEDGER_V3_OWNER_DECISION_20261212.md) betreft uitsluitend NEW=1 bij bewezen afleiding. De [algemene aanvaardingscriteria](GENERIC_E2E_STAGE2_ACCEPTANCE_CRITERIA_2026-12-11.md) blijven van kracht.

## Meetbaar contract voor een eventuele afzonderlijke ingang

1. Uitsluitend expliciete aanroep. De huidige QA-functie `kies-prefixdatum-restledger-v3-opt-in` neemt lijn, berekeningsdag, doeldag, zoekbudget en prefixbudget. Een toekomstige buitenste functie bouwt zelf de poortlijn met 128N. Zij neemt alleen twee gehele dagen en een geheel prefixbudget van 1 t/m 5000000N aan. Controleer de typen en band vóór de dure datumselectie. Het bestaande QA-pad controleert het budget pas na de structuurberekening. Geen vrij profiel, rang, tellercontext of contractkeuze. Geen oude aliassen uit de QA-kopie exporteren.
2. Alleen het geordende paar (−15055654, −15055654) bij 128N. Jaar 5000, open −15056174, sluit −15052605, 33 maanden, 3569 dagen, positie 520. Bewijs de werkelijke selectie van profiel, totaal en rang. De interne stroom moet exact hetzelfde profiel, dezelfde positie en rang dragen. Verifieer profiel en rang tegen de onafhankelijke invoer in artefact 15427597263, inclusief rang-SHA a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4. Geen resultaat uit een archief retourneren.
3. Bij elke stap geldt 1 ≤ restrang ≤ bloktotaal. Eerste verplichte symbool gratis. Betaal ACTIVE vooraf met 1+U·R voor U ongeopende maanden en R resterende dagen vóór de stap. Trek uitsluitend volledig overgeslagen blokken van rang en totaal af. Alleen als precies één laatste nieuw symbool overblijft en het resterende blok positief en groot genoeg is, geldt NEW=1 vóór de afleiding. Geen terugbetaling of tweede suffix-DP voor NEW. Een tekort stopt vóór de getroffen groep, zonder deelprefix, naamwerk, datum of terugvalroute.
4. Vereis bij succes exact vijf gehele velden [5000, 7, 17, 27, 18], precies 520 symbolen met SHA-256 65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b, maand-ID 10 en de 18e keer dat symbool. Controleer ook 519 ACTIVE, 32 NEW, 3455694N geboekt, contract `:canonical-p520-restledger-v3`, `:bounded-prefix-only`, `:month-weaving-computed? false` en afwezigheid van `:month-weaving`. Geen volledige framebuffer. De test van 39783ed5 controleert de vlag, maar niet expliciet de afwezigheid van de sleutel.
5. Behoud 90 s voor de hele datumoproep, 256 MiB heapdelta, 5000000 DP-schrijfacties, 550000000000 scalaire bewerkingen, 65000000000000000000000 bitwerk, 1000000000 bits nuttige gegevens en 85722 bits per woord. Frame maximaal 176120 bytes, delen maximaal 4096 bytes. Cgroup 768 MiB, swap 0, CPU 200%, 128 taken, JVM 512 MiB en service 300 s. Verschillen tussen modellen en uitvoering apart rapporteren.
6. Houd de bestaande ingangen en hun boekingen ongewijzigd. Met name `kies-bewezen-datum` en de generieke proef bij 128N/100000N, de begrensde selectie bij 5000000N en de zeven DISCOVERY24-v1-paren. Daar blijft P520 op v2 met 5218257N, P2122 op v1 met 13056276N en P3332 op v1 met 8579804N. De QA-naamruimten horen niet op het standaardklassenpad.

### Bewijs dat nog nodig is vóór integratie

| Poort | Nu beschikbaar | Bij een echte integratiekandidaat |
|---|---|---|
| Identiteit | Afzonderlijke SHA's voor de oude routes, de kandidaat en de negatieve proeven | Eén nieuw, specifiek gemotiveerd testpunt met bronpinnen, Names Lock, volledige suite en aparte routetests |
| Normaal resultaat | P520 exact en grens min één op 39783ed5 | Nieuwe echte ingang ook bij 5000000N toetsen, met onafhankelijke vijf velden, prefix, blok, rang, kosten en afwezige weefsleutel |
| Weigeringen | Kleine woorden, twee foutinjecties en de nieuwe 20 proeven hieronder | Alle lagen samen, ook net onder en op 114177N, te hoog budget vóór structuurwerk, weigering zonder deeluitvoer en onderbroken berekening |
| Oude routes | Historische 7/7 en volledige regressie op e6cbefed | Nieuwe regressie inclusief de zeven afzonderlijke routes en oude foutcodes. De gewone testloper alleen dekt deze niet |
| Fase 2 | Algemene proef 0/7 | Alle poorten A–F, waaronder 7/7 verse algemene aanroepen met onafhankelijke referentie en correcte boeking. Alleen daarna afzonderlijk acceptatierecord |

## Nieuwe Native-proef van de weigeringen

Nieuwe technische reden is de eerste ACTIVE-grens bij 100000N en de ontbrekende negatieve controles bij de adapter. Op [ab594b00e02b15c76c9d91efa15f499604cde82b](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/ab594b00e02b15c76c9d91efa15f499604cde82b) zijn alleen een afzonderlijke workflow en [de regressieproef](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/ab594b00e02b15c76c9d91efa15f499604cde82b/qa/clojure-dutch/restledger-poorten/pastafari/restledger_poorten.clj) toegevoegd. Ouder 39783ed59f396bb77b370bfea537a7b314b34bd1. Kandidaatblobs datum 4468f311bf0b7c9442ac67f43fe04a338e6b3886 en prefix 4aef0f8e15e13cc7d51813b7b40dc87ebf7033d0 bleven gelijk.

[Run 48988335933](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988335933/job/150676885826), poging 1, en [Names Lock 48988335864](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988335864/job/150676885997), poging 1, zijn beide voltooid met succes. Clojure 1.11.1. [Artefact 16622537355](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988335933/artifacts/16622537355), 19676 bytes, SHA-256 6e0afb12ababad7508977f8614538493d28c0ab0ab8eedad0df002fe223140da, CRC 11/11, manifest 10/10, identiteit en vijf bronhashes gecontroleerd. Exit 0.

- Vier dag- en zoekbudgetmutaties stoppen vóór de structuurberekening. Vijftien kaderproeven dekken profiel met gelijke som, positie, rang, drie afwijkende kaders, een voorloopnul, vijf ongeldige budgetten en drie kunstmatig één eenheid te krappe certificaatgrenzen. Alleen de afwijkende rang in het kader vereist hier decodering. Geen DP-schrijfacties in de prefixkern.
- Eén geïnstrumenteerde echte datumoproep met 100000N. Het werkelijke profiel en de rang zijn gecontroleerd. Twee worteltellingen en één kader gingen aan de weigering vooraf. Bij prefixlengte 1, positie 2, geeft de adapter `:bounded-prefix-budget-unproven` met 0 geboekt en 114177N vereist. Alle zes tellers voor actieve selectie, suffixwerk, restafleiding en de drie soorten maandnaamwerk zijn nul. Geen datumvelden. Dit is een geslaagde weigering.
- 806596301 ns, heapdelta 28916328 bytes, 0 DP-schrijfacties volgens de prefixmeter, 10614 scalaire bewerkingen, 232174251 bitwerk, bovengrens 987726308 bits, maximaal woord 17565 bits. Cgroup-piek 124760064 bytes, swap 0 en geen OOM. Proceswandtijd 3,13 s, RSS 141024 KiB. Geen impliciete claim dat de eerdere worteltellingen gratis rekenwerk waren.

## Rekenkundige grens bij dezelfde boeking

Voor maand j vanaf 2 is de openingspositie pⱼ ten minste j. Het weglaten van de oude NEW-telling bespaart exact (m−j)(N−pⱼ+1) bij die opening. Een ontbrekende opening bespaart niets. Bij gelijkblijvende actieve groepen levert sommeren de volgende bovengrens op.

    besparing ≤ Σ(j=2..m) (m−j)(N−j+1) = (m−1)(m−2)(3N−m)/6

| Profiel | Oud | Minimale kosten op basis van oud | Werkelijke prefix met v3-formule | Eerste ACTIVE bij 100000N | Uitkomst bij 5000000N |
|---|---:|---:|---:|---:|---|
| P520 | 5218257 | 3453489 | 3455694 | 114177 | past rekenkundig, marge 1544306 |
| P2122 | 13056276 | 9055642 | 9062099 | 186693 | weigering op 43, vereist 5028942 |
| P3332 | 8579804 | 5704464 | 5709134 | 147961 | weigering op 73, vereist 5002309 |

Bij deze drie profielen heeft de eerste maand na het verplichte eerste symbool nog actieve dagen. Daardoor kost de eerstvolgende groep al 1+(m−1)(N−1), onafhankelijk van de rang. De bedragen voor P2122 en P3332 zijn een reconstructie uit de nieuwe onafhankelijke prefixberekening. Er is geen v3-datumroute voor deze geometrieën uitgevoerd. De ondergrens geldt bij dezelfde groepsvolgorde en het genoemde oude totaal. Zij sluit andere selectiemethoden niet uit.

## Gedeelde rijen als afzonderlijk rekenorakel

Voor een profiel met lengtes kᵢ ≥ 2 zijn j maanden geopend, a actieve dagen over en cᵢ dagen over per nog actieve maand. Sᵢ is de som van deze aantallen tot en met i. Het product B van C(Sᵢ−1,cᵢ−1) telt de actieve woorden met oplopende laatste voorkomens. Voeg telkens de laatste maand toe met vast laatste symbool. De overige cᵢ−1 posities kunnen vrij worden gekozen. Het aantal aanvullingen is B maal Fⱼ(a). Bij m geopende maanden is Fₘ(a)=1. Voor j kleiner dan m en k=kⱼ₊₁ geldt

    Fⱼ(−1) = 0
    Fⱼ(a) = Fⱼ(a−1) + C(a+k−2,k−2) · Fⱼ₊₁(a+k−1)

Een eerste actief symbool laat samen B mogelijkheden voor de actieve volgorde. De andere mogelijkheid opent de volgende maand. Die krijgt nog k−1 actieve dagen en haar laatste symbool staat achter alle eerdere actieve maanden. Dit geeft de tweede term. Het worteltotaal is F₁(k₁−1). Bij actieve selectie is de gezamenlijke massa B·Fⱼ(a−1). Door van rechts naar links telkens met Sᵢ₋₁/(Sᵢ−1) te schalen blijven precies de blokken links van i over. De laatste positie van maand i ligt vast. Van de andere Sᵢ−1 plaatsen zijn er Sᵢ₋₁ voor eerdere maanden. Vereenvoudig de breuk vóór de exacte deling. De nieuwe maand is het laatste lexicografische blok.

De index h = Σ(i≤j)(kᵢ−1) − a blijft gelijk bij openen en stijgt bij actief gebruik. Het model bouwt de rijen achterwaarts, bewaart per rij een rand van toenemende breedte en gebruikt daarbuiten dezelfde tijdelijke opslag. Een eerste proef met gelijke randbreedten strandde bij P2122. De nieuwe verdeling gebruikt uitsluitend de geometrie, met maximaal 3(N+1) plaatsen voor de rijen samen. Elk berekend DP-element wordt één keer opgeslagen. Buiten de bewaarde rand volgt een expliciete weigering. De voorafgaande grens van 100000 rijschrijfacties is uitsluitend een extra modelcontrole.

| Geval | DP-rijschrijfacties | Opslagplaatsen | Kleinste randmarge | Maand en dag | Eerste weigering bij rang 1 |
|---|---:|---:|---:|---|---:|
| P520 | 55974 | 10696 | 12 | 10 en 18 | 15 |
| P2122 | 97394 | 12714 | 7 | 33 en 68 | 10 |
| P3332 | 69943 | 11083 | 8 | 17 en 110 | 11 |

Alle drie worteltotalen en prefixdigests zijn exact gelijk aan de historische onafhankelijke orakels. De beide uiteinden van elk gekozen ranginterval, de twee naburige rangen van de gekozen rang, beide direct aangrenzende blokken en de laatste rang zijn gecontroleerd. Rang 1 toont een werkelijke dekkingsgrens. De lokale proeven gebruiken geen volledige canonieke weving. Bij de kleine abstracte profielen zijn volledige woorden juist de referentie. 63 profielen, 3044 legale woorden, 13960 unieke prefixen, 29163 rang-, prefix-, blok- en restrangcontroles, 12 afzonderlijke weigeringen. Geen nieuwe volledige vijfveldenberekening met dit model.

De fysieke rijschrijfacties tellen niet alle bewerkingen, opslaginitialisatie of selectie. Ze vervangen geen enkele boeking. De Python-proef is geen Clojure-resourcebewijs en geen snelheidsvergelijking. Lokaal Python 3.12.16, 75 s CPU zacht, 80 s hard, adresruimte 256 MiB, buitenste timeout 85+5 s. Exit 0, stderr leeg, 5,176874 s en piek-RSS 30816 KiB.

## Reproductie en vervolg

Gebruik de originele archieven onder hun numerieke ID met extensie .zip. Het rijmodel leest 15427597263, 16382161237 en 16498357742. De bewijscontrole leest de elf ZIP's in de vastgezette lijst. De JSON-uitvoer vermeldt de run-ID's, bron-SHA's, hashes, maten en aantallen. Alleen tijd en piek-RSS van een nieuwe modelproef kunnen variëren.

```bash
set -euo pipefail
map=qa/clojure-dutch
timeout -k 5 85 python3 "$map/restledger_rijmodel.py" . > rijcontrole.json
python3 "$map/restledger_bewijscontrole.py" . rijcontrole.json > bewijscontrole.json
cmp bewijscontrole.json "$map/RESTLEDGER_BEWIJSCONTROLE_20261212.json"
```

- [Rijmodel](restledger_rijmodel.py) en [ruwe modeluitvoer](RESTLEDGER_RIJMODEL_20261212.json)
- [Archiefcontrole](restledger_bewijscontrole.py) en [ruwe controle-uitvoer](RESTLEDGER_BEWIJSCONTROLE_20261212.json)

### Kan volledige terugrekening de ontbrekende randen opvangen?

Voor de opening op positie pⱼ₊₁ resteren aⱼ = Σ(i≤j) kᵢ − pⱼ₊₁ + 1 actieve dagen. Het verschil Fⱼ(a)−Fⱼ(a−1), exact gedeeld door C(a+k−2,k−2), geeft Fⱼ₊₁(a+k−1). De lage indices 0 t/m k−2 moeten daarbij bewaard blijven. Volledige reconstructie van het nog bereikbare hoge deel vraagt aⱼ+1 extra schrijfacties per opening, behalve bij de laatste maand waarvoor de volgende rij constant 1 is.

De vastgelegde openingsposities geven voor j van 1 t/m m−2 respectievelijk 52200, 92334 en 65760 extra schrijfacties. Samen met de opbouw zijn dat 108174, 189728 en 135703 voor P520, P2122 en P3332. Dit is een berekening vooraf. Er is geen uitvoering boven de modelgrens van 100000 gestart. De grens voor groepsboeking blijft onafhankelijk daarvan gelden.

De volgende onderzoeksvraag is of gedeeltelijke reconstructie aantoonbaar binnen het resterende fysieke rijbudget past. Meet per profiel de benodigde ontbrekende intervallen, bewijs de lage rand en de exacte deelbaarheid, toets op rang 1, laatste rang en overgangsrangen en weiger vóór overschrijding. Geen stilzwijgende terugval of lagere ACTIVE-boeking. Pas bij een werkelijk nieuw boekingsvoorstel is een inhoudelijk besluit nodig. Fase 2 blijft OPEN/NOT_ACCEPTED.
