# Stadio 50 — DISCOVERY 46: kondiĉa signita konkorda ekvilibro

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto; programo 55 stadioj.
Baza akceptita HEAD: 64ea2c4ef2aeb23565a85d7cf0625a144211911a; LAST_COMPLETED_STAGE=49.
Rajtigo: Issue #36 komento 7085562104; daŭra rajtigo por transiroj ene de la ekzistanta programo.
Antaŭa etapo: Stage49 / DISCOVERY45, kondiĉa signita malkonkorda ekvilibro.

## Celo kaj preciza difino

DISCOVERY46 kompletigas la paron de kondiĉaj signitaj ekvilibroj. DISCOVERY45 mezuras la direkton inter malkonkordaj paroj. DISCOVERY46 mezuras la diferencon inter la du specoj de konkordaj paroj, kondiĉe je konkordeco.

Estu:
- J = la komuna True/True-indikila paro-kalkulo dividita per la tuta nombro de ordigitaj indikilaj paroj;
- Q = la komuna False/False-indikila paro-kalkulo dividita per la sama totala nombro;
- S = J/(J+Q), la jam ekzistanta Stage43 ConditionalConcordantCoverage kiam ĝi estas difinita.

La nova mezuro estas C=(J-Q)/(J+Q)=2S-1. Ĝi ne estas empiria probablo. Ĝi estas signita ekvilibro de True/True kontraŭ False/False ene de la konkordantaj paroj. La komuna denominatoro de J kaj Q nuligas sin en la kvociento.

La rezulto estas:
- NoConcordantPairs se J+Q=0; neniam anstataŭigu ĉi tiun nedifinitecon per nulo.
- Alie Fraction(numerator, denominator), kun denominator>0, -denominator<=numerator<=denominator, gcd(abs(numerator),denominator)=1; nulo estas kanonike 0/1.

La malplen-fonta konvencio restas ekzakte tiu de la antaŭaj etapoj: por ĉiu malplena propra aro, ĝia indikila listo estas unu virtuala True.
Konsekvencoj:
- ambaŭ flankoj malplenaj: unu True/True paro, do +1/1;
- precize unu flanko malplena: nur malkonkordaj paroj, do NoConcordantPairs;
- du ne-malplenaj disaj flankoj: nur False/False paroj, do -1/1;
- du egalaj ne-malplenaj flankoj: nur True/True paroj, do +1/1.

Por L>0 kaj R>0, kun I intersekcaj fenestroj, la rekta kardinaleca identeco estas:
TT=I*I
FF=(L-I)*(R-I)
C=(TT-FF)/(TT+FF), kiam TT+FF>0.

Specifaj ekzemploj:
- (L,R,I)=(5,3,2): TT=4, FF=3, C=1/7.
- (7,5,3): TT=9, FF=8, C=1/17.
- (5,5,2): TT=4, FF=9, C=-5/13.
- (3,7,3) kaj (7,3,3): C=1/1.
Interŝanĝo de maldekstraj kaj dekstraj flankoj konservas C; kontraste al Stage45, la nova mezuro estas simetria sub tiu interŝanĝo.

## Produkta API

Nova modulo:
src/pastafari/discovery_46_signed_concordant_balance.gleam

Nova testdosiero:
test/discovery_46_test.gleam

Publika tipo:
ConcordantBalanceScore {
  NoConcordantPairs
  Fraction(numerator: Int, denominator: Int)
}

Publika tipo:
SignedConcordantBalance(
  previous: discovery_45_signed_discordant_balance.SignedDiscordantBalance,
  score: ConcordantBalanceScore,
)

Publika funkcio:
dispatch_discovery_46(
  context: bootstrap.MonsterContext,
  requested_bowl_ids: List(Int),
  left_bands: List(discovery_27_sum_bands.SumBand),
  right_bands: List(discovery_27_sum_bands.SumBand),
) -> Result(SignedConcordantBalance, discovery_19_interval_value.Discovery19Error).

Voku Stage49 precize unufoje, ankaŭ ĉe malplenaj enigoj. Repropagu ĉiun antaŭan Error senŝanĝe kaj konservu la kompletan previous-valoron sen ŝanĝo.

El la heredita ĉeno prenu la Stage43 joint-coverage frakcion J=jn/jd kaj joint-deficit frakcion Q=qn/qd. Uzu ekzaktajn entjerojn:
raw_n = jn*qd - qn*jd
raw_d = jn*qd + qn*jd

Postulu la heredajn kardinalecajn kaj frakciajn invariantojn:
- 0<=I<=min(L,R), L+R-I<=T, combined_windows=L+R-I;
- J kaj Q estas pozitivaj-denominatoraj reduktitaj frakcioj en [0,1];
- la Stage43 score S estas reduktita kaj kongruas kun J/(J+Q) per krucmultipliko;
- la rekta TT/FF-kardinaleca identeco kongruas kun J/Q kaj kun la nova rezulto;
- kiam S estas difinita, validas C=2S-1 per krucmultipliko.

Se raw_d=0, postulu jn=0, qn=0, Stage43 NoConcordantPairs kaj precize unu malplenan flankon ((L==0)!=(R==0)); tiam revenu NoConcordantPairs.
Se raw_d>0, Stage43 devas esti Fraction(sn,sd); reduktu raw_n/raw_d per loka Eŭklida gcd(abs(raw_n),raw_d), validigu la signitan limon, denominatoron, reduktitecon, kanonikan nulon kaj C=2S-1.
Ĉiu malkongruo de heredaj datumoj aŭ kardinalecoj -> InvalidStream.

Neniu fenestra enumerado, Stage21-voko, stato-mutacio, nova dependeco, translingva fixture aŭ plena datkonverto en produkta kodo. La nombro de entjeraj operacioj estas konstanta krom la logaritma nombro de gcd-paŝoj; tio ne asertas konstantan bitkoston.

## Sendependa test-orakolo

Nur en testoj:
1. Ricevu Stage21-gapojn kaj memstare enumeru ĉiujn indeksajn fenestrojn (a,b), 0<=a<b<=k; sumu la originalajn gapojn.
2. Kontrolu membrecon rekte kontraŭ la ORIGINALAJ maldekstraj kaj dekstraj bandoj.
3. Konstruu la du indikilajn listojn laŭ la antaŭa malplena-fonta konvencio: se la propra aro estas malplena, uzu [True]; alie, por ĉiu elektita fenestro registru ĝian rektan membrecon en la alia aro.
4. Per eksplicita nestita buklo super la plena Kartezia produto de la du indikilaj listoj, aparte nombru True/True kaj False/False. Ne uzu la produktan kardinalecan formulon kiel orakolon.
5. signed_sum=TT-FF kaj concordant_total=TT+FF. Se concordant_total=0, atendu NoConcordantPairs. Alie trovu la plej malgrandan pozitivan denominatoron q por kiu (signed_sum*q) mod concordant_total=0; p=signed_sum*q/concordant_total. Ne uzu produkta gcd aŭ produktan formulon por la redukto.
6. Kontrolu previous, la Stage43 S, ĉiujn hereditajn kardinalecojn, la simetrion sub interŝanĝo, la signitan limon kaj la reduktitan rezulton.

Precize 12 unikaj publikaj discovery_46_*_test:
1. both_empty: +1/1 pro la virtuala True/True paro.
2. left_empty: NoConcordantPairs.
3. right_empty: NoConcordantPairs.
4. disjoint_nonempty: -1/1.
5. equal_nonempty: +1/1.
6. left_subset: +1/1.
7. right_subset: +1/1.
8. partial_overlap (5,3,2): +1/7.
9. asymmetric_and_balanced_overlap: (7,5,3)->+1/17 kaj (5,5,2)->-5/13.
10. repeated_ids_duplicate_bands: konservu indeksan oblecon kaj originalan membrecon.
11. wide_inverted_and_error_priority: limoj ĝis 10^70, inversaj bandoj, InvalidBowlId kaj InvalidContext kun la sama erarprioritato kiel Stage49.
12. deterministic_matrix: k<=12, rekta fenestra kaj nestita-par-orakolo, interŝanĝa simetrio, redukto, previous kaj C=2S-1.

## Matematika antaŭkontrolo — NE Native

Ekzakta entjera antaŭkontrolo kovris k=0..12, T=k(k+1)/2, L,R=0..T kaj ĉiujn laŭeblajn I inter max(0,L+R-T) kaj min(L,R). La orakolo konstruis la indikilajn listojn kaj eksplicite enumeris ĉiun ordigitan paron; la kandidato estis kontrolita per la sendependa TT/FF-kardinaleca identeco kaj minimum-denominatora serĉo.
Rezulto: 202735/202735 statoj, 0 malkongruoj; 728 NoConcordantPairs; 92585 negativaj, 109044 pozitivaj kaj 378 nulaj difinitaj rezultoj; maksimuma reduktita denominatoro 5777.
Tio estas abstrakta kardinaleca matematiko, ne realaj bandoj, ne Gleam, ne Native, ne differential kaj ne CI.

## Pordegoj

A — nur ĉi tiu kontrakto kaj DEVELOPMENT_STAGE.md; sama-SHA Native 562/562, read-only format/source-integrity kaj HEAD-kontroloj, Gleam 1.18.1 / OTP 28, Canonical Names Lock, kontrolitaj run/job/log/artifact/head_sha/digest kaj verification.log.
B — nur post akcepto de A: unu nova produkta modulo kaj 12 unikaj testoj; 574/574 estas antaŭdiro, ne mezurita rezulto; propra sama-SHA Native+Names.
C — nur post akcepto de B: dokumenta fermo kaj propra sama-SHA Native 574/574 + Names.
D — nur post akcepto de C: fina metadata-markilo kaj propra sama-SHA Native 574/574 + Names; poste acceptance record kun propra exact-SHA CI antaŭ akcepto de Stage50.

Ĝis D: LAST_COMPLETED_STAGE=49. queued/in_progress ne estas PASS nek blokado; neniu duobla dispatch. Neniu Stage51, main, merge, publikigo, politika ŝanĝo aŭ plena datkonverto.
