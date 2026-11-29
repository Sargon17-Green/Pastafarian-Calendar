# Stadio 49 — DISCOVERY 45: kondiĉa signita malkonkorda ekvilibro

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto; programo 55 stadioj.
Baza akceptita HEAD: c100171e0d6c0fb3e5f032f72ec40a785cca3aca; LAST_COMPLETED_STAGE=48.
Rajtigo: Issue #36 komento 7085562104, daŭra rajtigo ene de la ekzistanta programo.

## Celo kaj kontrakto
La nova signita mezuro B=(CL*(1-CR)-(1-CL)*CR)/X, kie X=CL*(1-CR)+(1-CL)*CR, distingas la direkton kaj forton de malkonkordo kondiĉe je malkonkordaj paroj. Ne empiria probablo. B=2D-1 kiam D de Stage48 estas difinita; se X=0, NoDiscordantPairs, ne arbitra nulo. Reduktita signita Fraction(p,q), q>0, -q<=p<=q, gcd(abs(p),q)=1; nulo 0/1. Por L,R>0 kaj X>0, B=(R-L)/(L+R-2I). Ambaŭ malplenaj, disaj ne-malplenaj aŭ egalaj ne-malplenaj: nedifinita. Nur maldekstra malplena: +1/1; nur dekstra malplena: -1/1. Subaroj (3,7,3): +1/1; (7,3,3): -1/1; (5,3,2): -1/2; (7,5,3): -1/3; (5,5,2): 0/1. Interŝanĝo konservas difinitecon kaj inversigas signon. Ne konfuzu kun nekondiĉa CL-CR.

## Produkta API
Nova modulo src/pastafari/discovery_45_signed_discordant_balance.gleam kaj test/discovery_45_test.gleam.
Publika tipo DiscordantBalanceScore kun NoDiscordantPairs kaj Fraction(numerator: Int, denominator: Int).
Publika tipo SignedDiscordantBalance(previous: discovery_44_conditional_discordant_direction.ConditionalDiscordantDirection, score: DiscordantBalanceScore).
dispatch_discovery_45(context: bootstrap.MonsterContext, requested_bowl_ids: List(Int), left_bands: List(discovery_27_sum_bands.SumBand), right_bands: List(discovery_27_sum_bands.SumBand)) -> Result(SignedDiscordantBalance, discovery_19_interval_value.Discovery19Error).
Voku Stage48 precize unufoje, eĉ ĉe malplenaj enigoj; repropagu Error senŝanĝe; konservu previous. Kontrolu heredajn kardinalecojn, vakuan konvencion, reduktitajn CL,CR,J,Q,X,S,D kaj J+Q+X=1. Kun CL=a/b, CR=c/d, kalkulu u=a*(d-c), v=(b-a)*c, raw_n=u-v, raw_d=u+v; kontrolu X=raw_d/(b*d). Se raw_d=0, kontrolu la precizajn nul-kazojn kaj D=NoDiscordantPairs. Alie kontrolu D=u/raw_d, reduktu raw_n/raw_d per loka Eŭklida gcd(abs(raw_n),raw_d), kontrolu B=2D-1, kardinalecan formulon, limojn kaj unu-malplenajn kazojn per krucmultipliko. Malkongruo -> InvalidStream. Neniu fenestra enumerado, Stage21-voko, mutacio, nova dependeco, translingva fixture aŭ plena datkonverto en produkto. Konstanta nombro da entjeraj operacioj plus logaritma gcd-paŝokosto, ne konstanta bitkosto.

## Sendependa test-orakolo
Nur en testoj: ricevu Stage21-gapojn; enumeru indeksajn fenestrojn (a,b), 0<=a<b<=k, sumu rekte, kontrolu membrecon kontraŭ ORIGINALAJ bandoj. Konstruu du buleajn listojn de membreco en la alia aro; ĉe malplena fonto unu virtuala True. Enumeru ordigitajn parojn, retenu nur malsamajn buleojn; aldonu +1 por True/False kaj -1 por False/True. Se neniu retenita paro, NoDiscordantPairs. Alie minimuma pozitiva denominatoro z kun (signed_sum*z) mod retained=0; numeratoro=signed_sum*z/retained. Ne uzu produktan gcd, D-formulon aŭ produktan nombrilon kiel orakolon. Kontrolu previous, heredajn nombrojn, erarprioritaton kaj apartajn indeksajn ripetojn.

Precize 12 unikaj publikaj discovery_45_*_test:
1. both_empty NoDiscordantPairs.
2. left_empty +1/1.
3. right_empty -1/1.
4. disjoint_nonempty NoDiscordantPairs.
5. equal_nonempty NoDiscordantPairs.
6. left_subset +1/1.
7. right_subset -1/1.
8. partial_overlap (5,3,2) -1/2.
9. asymmetric_and_balanced_overlap (7,5,3) -1/3 kaj (5,5,2) 0/1.
10. repeated_ids_duplicate_bands: indeksa obleco, originala membreco.
11. wide_inverted_and_error_priority: limoj ĝis 10^70, inversaj bandoj, InvalidBowlId/InvalidContext, sama prioritato kiel Stage48.
12. deterministic matrix k<=12: rekta fenestra par-orakolo, interŝanĝa signoinversigo, difiniteco, redukto, previous, B=2D-1 nur kiam difinita.

## Matematika antaŭkontrolo — NE Native
JavaScript ekzaktaj sekuraj entjeroj: k=0..12, T=k(k+1)/2, L,R=0..T, I=max(0,L+R-T)..min(L,R). Kandidato (u-v)/(u+v), signita gcd-redukto. Sendependa orakolo konstruis buleajn listojn, nombris dekstrajn verajn/malverajn indikilojn kaj por ĉiu maldekstra indikilo akumulis signitan sumon kaj nombron de retenitaj paroj; minimuma denominatora serĉo. 202735/202735, 0 malkongruoj; 9386 nedifinitaj, 94467 negativaj, 94467 pozitivaj, 4415 nulaj, maksimuma denominatoro 77. Abstraktaj kardinalecoj, ne realaj bandaj enigoj, ne Gleam, ne Native, ne differential, ne CI.

## Pordegoj
A: nur ĉi tiu kontrakto kaj DEVELOPMENT_STAGE.md; sama-SHA Native550/550, read-only format/source integrity, Gleam1.18.1/OTP28, Names Lock, job/log/artifact/head_sha/digest kaj verification.log.
B nur post A: unu nova produkta modulo kaj 12 testoj; 562/562 antaŭdirita, ne mezurita; propra sama-SHA Native+Names.
C nur post B: dokumenta fermo kun propra sama-SHA Native562/562+Names.
D nur post C: fina metadata-markilo kun propra sama-SHA Native562/562+Names antaŭ LAST_COMPLETED_STAGE=49; acceptance record kun propra exact-SHA CI.
Ĝis D LAST_COMPLETED_STAGE=48. queued/in_progress ne PASS nek bloko. Neniu duobla dispatch, Stage50, main, merge, publikigo, politika ŝanĝo aŭ plena datkonverto.
