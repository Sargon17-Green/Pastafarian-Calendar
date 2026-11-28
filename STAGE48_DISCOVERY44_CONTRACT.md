# Stadio 48 — DISCOVERY 44: kondiĉa malkonkorda direkta kovro

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto; programo 55 stadioj.
Baza akceptita HEAD: af36063d8879e96727b6abd87a0aeaba877856ba; LAST_COMPLETED_STAGE=47.
Rajtigo: Issue #36 komento 7085562104, daŭra rajtigo ene de ekzistanta branĉprogramo.

## Celo kaj kontrakto
Stage46 X=CL*(1-CR)+(1-CL)*CR; Stage47 S=J/(J+Q) kondiĉas sur konkordaj paroj. Stage48 aldonas D=CL*(1-CR)/X, kondiĉan maldekstran direkton inter malkonkordaj paroj, ne empirian probablon. Por L,R>0 kaj X>0, D=(R-I)/(L+R-2*I). Se X=0, rezulto NoDiscordantPairs, ne 0/0 nek arbitra frakcio. Tio okazas ĉe ambaŭ malplenaj, disaj ne-malplenaj, aŭ egalaj ne-malplenaj aroj. Precize unu malplena: maldekstra malplena 1/1, dekstra malplena 0/1 (vakua kovro 1). Alie reduktita frakcio p/q, q>0, 0<=p<=q. Subaro (3,7,3): 1/1; (7,3,3): 0/1; (5,3,2): 1/4; (7,5,3): 1/3. Interŝanĝo de flankoj konservas difinitecon kaj D+D_swap=1 kiam difinita. Ne postulu simetrion de D; identeco D*X=CL*(1-CR) nur kiam difinita.

## Produkta API
Nova modulo src/pastafari/discovery_44_conditional_discordant_direction.gleam; test/discovery_44_test.gleam.
Publika tipo DiscordantDirectionScore kun NoDiscordantPairs kaj Fraction(numerator: Int, denominator: Int).
Publika tipo ConditionalDiscordantDirection(previous: discovery_43_conditional_concordant_coverage.ConditionalConcordantCoverage, score: DiscordantDirectionScore).
dispatch_discovery_44(context: bootstrap.MonsterContext, requested_bowl_ids: List(Int), left_bands: List(discovery_27_sum_bands.SumBand), right_bands: List(discovery_27_sum_bands.SumBand)) -> Result(ConditionalDiscordantDirection, discovery_19_interval_value.Discovery19Error).
Voku Stage47 precize unufoje, ankaŭ ĉe malplenaj enigoj; repropagu Error senŝanĝe kaj konservu previous. Kontrolu heredajn kardinalecojn, CL,CR,J,Q,X,S, redukton, vakuan konvencion kaj J+Q+X=1 per krucmultipliko. Kun CL=a/b, CR=c/d, kalkulu n=a*(d-c), m=(b-a)*c, q=n+m. Kontrolu X=q/(b*d). Se q=0, kontrolu la precizajn nul-kazojn antaŭ NoDiscordantPairs; alie reduktu n/q per loka Eŭklida gcd, kontrolu rektan kardinalecan formulon kaj unu-malplenajn kazojn. Malkongruo -> InvalidStream. Neniu fenestra enumerado, Stage21-voko, mutacio, nova dependeco, translingva fixture aŭ plena datkonverto en produkto. Konstanta nombro da entjeraj operacioj plus logaritma gcd-paŝokosto, ne konstanta bitkosto.

## Sendependa test-orakolo
Nur en testoj: ricevu Stage21-gapojn, enumeru indeksajn fenestrojn (a,b), 0<=a<b<=k, sumu rekte kaj kontrolu membrecon kontraŭ ORIGINALAJ bandoj. Konstruu buleajn listojn de membreco en la alia aro; ĉe malplena fonto unu virtuala True. Enumeru ordigitajn parojn, retenu nur malsamajn buleojn, nombri True/False. Se neniu retenita paro, NoDiscordantPairs. Alie minimuma pozitiva denominatoro z kun (true_false*z) mod retained=0 kaj numeratoro=true_false*z/retained. Neniu produkta gcd, nombrilo aŭ D-formulo kiel orakolo. Kontrolu previous kaj heredajn nombrojn, erarprioritaton, apartajn indeksajn ripetojn.

Precize 12 unikaj publikaj discovery_44_*_test:
1. both_empty NoDiscordantPairs.
2. left_empty 1/1.
3. right_empty 0/1.
4. disjoint_nonempty NoDiscordantPairs.
5. equal_nonempty NoDiscordantPairs.
6. left_subset (3,7,3) 1/1.
7. right_subset (7,3,3) 0/1.
8. partial_overlap (5,3,2) 1/4.
9. asymmetric_overlap (7,5,3) 1/3.
10. repeated_ids_duplicate_bands: indeksa obleco, originala membreco.
11. wide_inverted_and_error_priority: limoj ĝis 10^70, inversaj bandoj, InvalidBowlId/InvalidContext, sama prioritato kiel Stage47.
12. deterministic matrix k<=12: rekta fenestra par-orakolo, interŝanĝa komplemento, difiniteco, redukto, previous, D*X=CL*(1-CR).

## Matematika antaŭkontrolo — NE Native
JavaScript ekzaktaj sekuraj entjeroj: k=0..12, T=k(k+1)/2, L,R=0..T, I=max(0,L+R-T)..min(L,R). Kandidato n=a*(d-c), q=n+(b-a)*c, gcd-redukto. Sendependa orakolo nombris dekstrajn verajn/malverajn indikilojn per indeksita buklo, poste por ĉiu maldekstra indikilo aldonis la nombron de malsamaj dekstraj indikiloj kaj aparte True/False; minimum-denominatora serĉo. 202735/202735, 0 malkongruoj; 9386 nedifinitaj, 9373 nulaj, 9373 unuaj, maksimuma reduktita denominatoro 77. Abstraktaj kardinalecoj, ne realaj bandaj enigoj, ne Gleam, ne differential, ne CI.

## Pordegoj
A: nur ĉi tiu kontrakto kaj DEVELOPMENT_STAGE.md; sama-SHA Native 538/538, read-only format/source integrity, Gleam1.18.1/OTP28, Names Lock, job/log/artifact/head_sha/digest kaj verification.log.
B nur post A: unu nova produkta modulo kaj 12 testoj; 550/550 antaŭdirita, ne mezurita; propra sama-SHA Native+Names.
C nur post B: dokumenta fermo kun propra sama-SHA Native550/550+Names.
D nur post C: fina metadata-markilo kun propra sama-SHA Native550/550+Names antaŭ LAST_COMPLETED_STAGE=48; acceptance record kun propra exact-SHA CI.
Ĝis D LAST_COMPLETED_STAGE=47. queued/in_progress ne PASS nek bloko. Neniu duobla dispatch, Stage49, main, merge, publikigo, politika ŝanĝo aŭ plena datkonverto.
