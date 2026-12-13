# Stage52 — PRODUKTA GREGORIA-PATAFARIA DATKONVERTILO (GLEAM-NUR)

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto
Baza akceptita HEAD: c298e4e03c84ad102c9ddcad3cf8e32d4e87a2fe
LAST_COMPLETED_STAGE antaŭ ĉi tiu stadio: 51
Posedanta direkto: 2026-12-01 — “התקדם”, post la eksplicita peto pri produktpretiga, duflanka datkonvertilo en Gleam.
Ĉi tiu kontrakto malfermas nur Stage52. Ĝi ne retroaktive ŝanĝas Stage51, kies amplekso restas DISCOVERY47_ONLY_NO_STAGE52.

## Celo

Aldoni al la ekzistanta Gleam-projekto realan produktan bibliotekon por konverti inter prolepsa Gregoria dato kaj la Patafaria dato. La produkto devas konservi la normigan du-enigan semantikon F(c,t): la kalkultago c kaj la cela tago t estas apartaj, ordigitaj argumentoj. Ne anstataŭigu c per t krom en la eksplicita mem-datuma oportunfunkcio.

La produktaj algoritmoj, API, validigo kaj testoj estu skribitaj en Gleam. Neniu Python, JavaScript, TypeScript, C++, Kotlin, shell aŭ alia lingvo rajtas efektivigi parton de la konverta algoritmo, normaligi ĝiajn rezultojn aŭ provizi testajn fiksaĵojn. La ekzistanta CI-agordo rajtas nur instali la jam uzatajn Gleam/Erlang-ilojn kaj lanĉi la Gleam-kontrolon; ĝi ne estas parto de la konvertilo.

## Kanona tagakso

1. Gregoria kalendaro: prolepsa Gregoria kalendaro kun astronomia jarnumerado, inkluzive de jaro 0 kaj negativaj jaroj.
2. Superjaro: jaro dividata per 4, krom jarcentoj ne dividataj per 400.
3. La historia Gregoria ilo `to_engine_day` nombras tagojn ekde 0001-01-01 kiel 0; tiu ilo restas senŝanĝa. La Rulaĵo nombras 0001-01-01 kiel 1. La enigoj al F(c,t) uzas la Rulan tagakson, ne la nulbazan ilon.
4. Decido 22 (2026-12-13): `to_scroll_day(date) = to_engine_day(date) + 1` post valida konverto; `from_scroll_day(n) = from_engine_day(n - 1)`. La publika konvertilo tradukas ambaŭ civilajn argumentojn aparte kaj la inversan eliron. Internaj ankroj restas F = −15055671 kaj la transdono = −278522. Astronomiaj Gregoriaj datoj: −41221-12-22 kaj −0762-06-07; nulbazaj tagoj respektive −15055672 kaj −278523. La diferenco restas 14777149 tagoj. La historia nombra helpilo `project_day_number(engine_day) = engine_day + 1721425` kaj ĝiaj malnovaj nulbazaj ankroj ne ŝanĝiĝas; ĝi ne difinas la enigojn de F. La nulbazaj ankroj 1970-01-01 = 719162 kaj 2000-01-01 = 730119 restas validaj.
5. Ne konfuzu la Rulan tagakson kun `core.day_count`, alia kalkula kvanto. La antaŭa teksto de ĉi tiu kontrakto restas en Git ĉe 6b1bb61be57d8325d5a4fe5b713683e5473ec16b.
6. Ĉiuj dividoj por negativaj jaroj devas uzi matematikan floor-division, ne truncation al nulo.

## Publika API-kontrakto

Produkta modulo `pastafari/gregorian`:
- `GregorianDate(year: Int, month: Int, day: Int)`.
- Validigo de monato 1..12 kaj ĝusta nombro da tagoj laŭ la prolepsa Gregoria regulo.
- `to_engine_day(date) -> Result(Int, GregorianDateError)`.
- `from_engine_day(day) -> GregorianDate`.
- `to_scroll_day(date) -> Result(Int, GregorianDateError)` kaj `from_scroll_day(day) -> GregorianDate` estas la eksplicitaj pontoj de decido 22.
- La nulbazaj funkcioj estu inversoj por la tuta subtenata domajno de Gleam Int; neniu glitkoma aritmetiko.

Produkta modulo `pastafari/calendar`:
- `PastafarianDate` enhavu jarnumeron, kanonan kotlet-indekson, tagon en kotleto, kanonan monato-indekson kaj tagon en monato. La eligo ankaŭ liveru la precizajn Esperanto-nomojn per `source_language_catalog`; la nombraj indeksoj, ne la montrata teksto, estas la stabilaj identigiloj.
- `to_pastafarian(calculation_date, target_date) -> Result(PastafarianDate, ConversionError)`.
- `to_pastafarian_self(date)` estu eksplicita oportunfunkcio por c=t.
- `to_gregorian(calculation_date, pastafarian_date) -> Result(GregorianDate, ConversionError)`.
- La inversa konverto uzu la saman c, trovu la jaron laŭ ĝia jarnumero, rekreu ĝian strukturon, kalkulu la kandidatan tagon el kotleto+tagnumero, kaj kontrolu ke monato+tagnumero kongruas kun la sama tago. Nekongrua aŭ nevalida kombino devas redoni tipitan eraron, neniam silentan proksimumigon.
- Ĉiu konverto estu pura kaj determinisma; neniu horloĝo, tutmonda mutebla stato, kaŝmemoro trans malsamaj c aŭ falo al test/reference.

## Produkta arkitekturo kaj fontaj limoj

- La produktada kalendara modulo devas esti efektivigita en `src/pastafari/` kaj importi nur produktajn modulojn kaj Gleam-standardajn modulojn.
- Uzu la jam ekzistantajn produktajn kalkulojn por la saŭco/rang-elekto (Stage12/Stage14/Stage18). Se necesas mallarĝa publika helpfunkcio por reuzi jam kalkulitan ses-bovlan staton, aldonu ĝin al la konvena ekzistanta produktmodulo kaj pruvu ekvivalenton kontraŭ ĝia nuna dispatch; ne kopiu la tutan saŭcan efektivigon en la kalendaron.
- La kompleta jaro-konstruo devas konservi la algoritmon de `test/reference/calendar.gleam`: ankro jaro 5000, antaŭaj/postaj jaroj, gate-gap limoj, kotlet-partigoj, unikaj kotletnomoj, monataj longoj, monata teksado kaj unikaj monataj nomoj.
- `test/reference/calendar.gleam` kaj `test/reference/core.gleam` estas nur testaj orakoloj. Neniu dosiero sub `src/` rajtas importi `reference/*` aŭ `test/*`.
- La produkto ne rajtas dependi de alia realiga branĉo, alia lingvo, generita fremdlingva tabelo aŭ ekstera servo.

## Sendependa testkontrakto

Ĉiuj novaj testoj estu Gleam-testoj. La ekzistanta `test/reference/calendar.gleam` estu uzata nur de testoj kiel aparta, ne-produkta referenco por F(c,t), kaj komparu ĉiujn kvin semantikajn kampojn plus la du kanonajn nomojn.

Devigaj familioj de testoj:
1. Nulbazaj Gregoriaj ankroj 0001-01-01, 1970-01-01, 2000-01-01 kaj la historia nombra rilato; aparte, la Rulaj ankroj 0001-01-01, −41221-12-22, −0762-06-07 kaj iliaj inversoj laŭ decido 22.
2. Superjaroj 4/100/400, inkluzive de jarcentaj kaj negativaj/astronomiaj jaroj.
3. Nevalidaj monatoj/tagoj, 29 februaro en superjaro kaj ne-superjaro, monataj finoj kaj jarfinoj.
4. Sendependa Gleam-orakolo por la Gregoria tagakso, bazita sur simpla jaro-post-jara akumulado; komparu ĉiujn 146097 tagojn de plena 400-jara ciklo.
5. Round-trip GregorianDate -> engine_day -> GregorianDate tra la sama plena ciklo kaj elektitaj negativaj jaroj.
6. F(c,t) differential kontraŭ la test-referenco por c=t, c≠t, fiksa c kun ŝanĝiĝanta t, fiksa t kun ŝanĝiĝanta c, negativaj tagoj kaj tagoj ambaŭflanke de jara limo.
7. Komparo de la kvin nombraj/semantikaj kampoj kaj la ĝustaj kanonaj Esperanto-nomoj; neniu nur-hash aŭ nur-indeksa komparo.
8. Inversa round-trip: Gregorian -> Pastafarian -> Gregorian kun la sama c, inkluzive de unua/lasta tago de kotleto kaj monato.
9. Inversa malakcepto de nekongruaj kotleto/monato paroj, eksteraj indeksoj kaj tagnumeroj.
10. Ripeta kaj interplektita konvertado por pruvi foreston de stato trans c.
11. Statika kontrolo, ke produktaj fontoj ne importas `reference/*`, `test/*` aŭ fremdlingvajn modulojn.

Minimumo: 24 novaj unikaj Gleam-testoj, krom la ekzistanta 586-test-bazo. La efektiva Native-kalkulo devas esti mezurita; 610 estas nur la minimuma atendata kalkulo se ĉiuj 24 testoj estas registritaj kiel apartaj testoj, ne antaŭe asertita rezulto.

## Pordegoj

A — ĉi tiu kontrakto kaj `DEVELOPMENT_STAGE.md` nur; exact-SHA Native 586/586, read-only format/source-integrity/HEAD, Gleam 1.18.1 + OTP28 + ERTS16.4.0.8, Canonical Names Lock kaj kontrolitaj run/job/log/artifact/head_sha/digest.
B — nur post A: produkta Gregorian modulo, produkta Calendar modulo, mallarĝaj produktaj helpfunkcioj se bezonataj, kaj minimume 24 unikaj Gleam-testoj; exact-SHA Native, Names Lock, artifact kaj ĉiuj testaj/formataj/statikaj pordegoj.
C — nur post B: README/API-uzekzemploj kaj Stage52-evidenta dokumento; propra exact-SHA Native + Names + artifact.
D — nur post C: fina metadata-markilo; propra exact-SHA Native + Names + artifact. Poste aparta acceptance-record commit kun propra exact-SHA Native + Names + artifact antaŭ ol marki Stage52 akceptita.
Ĉe ĉiu pordego: queued/in_progress ne estas PASS nek blokado; neniu duobla dispatch; konservu ĉiun malsukcesan provon kaj ĝian SHA; ne rerulu akceptitan SHA sen nova pravigo.

## Eksplicitaj ekskludoj

- Neniu Stage53 en ĉi tiu kontrakto.
- Neniu ŝanĝo al main, protected branch, merge, PR-merge, release aŭ ekstera publikigo.
- Neniu plena 10,000-jara aŭ plur-konvertila soak: la aparta Issue #27/#29 haltigo de nova larĝa native-soak-dispatch restas valida.
- Neniu aserto pri tuta produktpretigo antaŭ Stage52 Gate D kaj acceptance record.
- Neniu malfortigo de antaŭaj akceptaj pordegoj aŭ retroaktiva ŝanĝo de Stage51.

## Nuna stato

STAGE52_STATE=GATE_A_CONTRACT_COMMITTED_CI_PENDING
LAST_COMPLETED_STAGE=51
NEXT=VERIFY_GATE_A_EXACT_SHA_NATIVE_586_AND_NAMES

## Aldono pri decido 22

La izolitaj provoj de la pontoj ne estas plena akcepto de B. La 621 antaŭaj testoj restas devigaj; unu nova ankra testo kaj plia kontrolo de la 400-jara ciklo estas aldonitaj. La 8 API-konvertoj kun limo de 50 s po voko, 4 GiB, sendependa orakolo kaj ĉiuj pordegoj restas devigaj. Ne ripetu la konatan modernan tempolimon sen nova pruvo pri la kaŭzo. La produkta branĉo restas netuŝita ĝis pruvita antaŭenigo.
