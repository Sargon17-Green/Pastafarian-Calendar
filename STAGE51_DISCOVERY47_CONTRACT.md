# Stadio 51 — DISCOVERY 47: signita konkordeco de ĉiuj indikilaj paroj

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto; programo 55 stadioj.
Baza akceptita HEAD: 72652b824531a485a3ebfac2b8cefb97e9dd0b71; LAST_COMPLETED_STAGE=50.
Rajtigo: Issue #36 komento 7085562104, daŭra rajtigo ene de la ekzistanta programo.

## Akceptita bazo
Stage50 A–D kaj acceptance record akceptitaj laŭ STAGE50_DISCOVERY46_EVIDENCE.md. Fina reconciliation: Native 46317003960/job141516078116 completed/success, 574 passed, no failures, Gleam 1.18.1 / OTP28 / ERTS16.4.0.8; Names 46317003964/job141516078029 completed/success, sama checkout SHA. Artifact 15332114272 elŝutita kaj rekontrolita: ZIP SHA256 348bef5467d0b9bfeb1c4953ca48f1d24f0c254fb77150c8d4b35e0313f1b580, CRC OK; verification.log SHA256 718c4feec909a0bc03dc01daf5f090ae8273ca92d4fd6508f6f45c5c98c5debd, preciza HEAD kaj 574/574. Viva branĉo identical 0/0. Neniu rerulo de akceptita SHA.

## Celo kaj matematika kontrakto
Stage50 traktis la signitan ekvilibron interne de konkordaj paroj, Stage49 interne de malkonkordaj paroj. DISCOVERY47 mezuras la nekondiĉan signitan diferencon inter konkordeco kaj malkonkordeco: A=(TT+FF-TF-FT)/(TT+FF+TF+FT)=J+Q-X=1-2X=(2CL-1)(2CR-1). Tio estas nova diagnoza reprezento, ne statistika korelacio, ne empiria probablo kaj ne difekto/EXPECTED_RED.

Enigoj: bootstrap.MonsterContext, ordigita List(Int) de eksplicitaj bovlo-ID-oj, du originalaj List(discovery_27_sum_bands.SumBand). Pozitivaj gapoj de Stage21; indeksaj fenestroj (a,b), 0<=a<b<=k. L,R estas kardinalecoj de la elektitaj fenestraroj, I ilia intersekco, T=k(k+1)/2. Ripetitaj ID-oj/fenestroj restas apartaj laŭ indekso; inversaj bandoj estas malplenaj. CL=I/L, CR=I/R; vakua kovro 1 ĉe malplena fonto. La indikila listo de ĉiu malplena fonto estas unu virtuala True, do la Kartezia produto neniam estas malplena. A estas ĉiam difinita, eĉ se la heredita kondiĉa C aŭ B estas nedifinita. Ne konvertu ilian nedifinitecon al nulo.

Rezulto reduktita p/q kun q>0, -q<=p<=q, gcd(abs(p),q)=1, kanonika nulo 0/1. Por L,R>0: A=(2I-L)*(2I-R)/(L*R). Ambaŭ malplenaj +1/1; precize unu malplena -1/1; disaj ne-malplenaj +1/1; egalaj ne-malplenaj +1/1. A=+1 iff ambaŭ kovroj estas 0 aŭ ambaŭ 1; A=-1 iff precize unu fonto malplena; A=0 iff CL aŭ CR=1/2. Interŝanĝo konservas A. Tio ne estas Jaccard/Dice: disaj aroj donas +1 pro FF, ne pro simileco.
Ekzemploj (L,R,I): (5,3,2) -> -1/15; (7,5,3) -> -1/35; (5,5,2) -> 1/25; (3,7,3) kaj (7,3,3) -> -1/7; (4,3,2) -> 0/1.

## Produkta API
Nova modulo src/pastafari/discovery_47_signed_pair_agreement.gleam; test/discovery_47_test.gleam.
Publika tipo SignedPairAgreement(previous: discovery_46_signed_concordant_balance.SignedConcordantBalance, agreement_numerator: Int, agreement_denominator: Int).
Publika dispatch_discovery_47(context: bootstrap.MonsterContext, requested_bowl_ids: List(Int), left_bands: List(discovery_27_sum_bands.SumBand), right_bands: List(discovery_27_sum_bands.SumBand)) -> Result(SignedPairAgreement, discovery_19_interval_value.Discovery19Error).
Voku Stage50 precize unufoje kun identaj argumentoj eĉ ĉe malplenaj enigoj; repropagu Error senŝanĝe, konservu previous sen modifo. Legu hereditajn L,R,I,T,CL,CR,J,Q,X. Validigu kardinalecojn 0<=I<=min(L,R), L+R-I<=T, combined_windows=L+R-I; pozitivajn denominatorojn, reduktitecon kaj intervalon [0,1] de CL,CR,J,Q,X; vakuan konvencion, J=CL*CR, Q=(1-CL)*(1-CR), X=1-J-Q. Kun X=x/y formu raw_n=y-2*x kaj raw_d=y. Reduktu per loka Eŭklida gcd(abs(raw_n),raw_d). Kontrolu per krucomultipliko la rektan kardinalecan formulon kun vakuaj kazoj, A=J+Q-X, A=(2CL-1)(2CR-1), simetriajn limojn kaj kanonikan nulon. Malkongruo -> InvalidStream. Neniu Stage21-voko, fenestra enumerado, mutacio, nova dependeco, translingva fixture aŭ plena datkonverto en produkto. Konstanta nombro da entjeraj operacioj plus logaritma gcd-paŝokosto, ne konstanta bitkosto.

## Sendependa orakolo kaj precize 12 testoj
Nur en nova testdosiero: ricevu Stage21-gapojn, enumeru ĉiujn indeksajn fenestrojn (a,b) kun k<=12, sumu rekte kaj kontrolu membrecon kontraŭ ORIGINALAJ validaj bandoj. Konstruu la indikilajn listojn; ĉe malplena propra aro uzu [True]. Eksplicite vizitu ĉiun ordigitan paron kaj aldonu +1 se la du buleoj egalas, alie -1. Dividu signed_sum per la nombro de ĉiuj vizititaj paroj. Serĉu la plej malgrandan pozitivan q kun (signed_sum*q) mod total=0; p=signed_sum*q/total. Neniu produkta gcd, produkta nombrilo aŭ A-formulo kiel orakolo. Kontrolu previous per aparta Stage50-voko en testo, heredajn kardinalecojn per rekte enumeritaj membrecoj, simetrion, redukton kaj la identecojn.
1. both_empty +1/1.
2. left_empty -1/1.
3. right_empty -1/1.
4. disjoint_nonempty +1/1.
5. equal_nonempty +1/1.
6. left_subset (3,7,3) -1/7.
7. right_subset (7,3,3) -1/7.
8. partial_overlap (5,3,2) -1/15.
9. asymmetric_balanced_zero: (7,5,3) -1/35, (5,5,2) 1/25, (4,3,2) 0/1 (abstraktaj kardinalecaj ankroj; konkretaj bandoj devas esti konfirmitaj de rekta orakolo).
10. repeated_ids_duplicate_bands: konservu indeksan oblecon kaj originalan membrecon.
11. wide_inverted_and_error_priority: limoj ĝis 10^70, inversaj bandoj, InvalidBowlId kaj InvalidContext kun sama prioritato kiel Stage50.
12. deterministic_matrix: k<=12, rektaj fenestroj, ĉiuj ordigitaj indikilaj paroj, redukto, interŝanĝo kaj previous.

## Matematika antaŭkontrolo — NE Native
JS entjera antaŭkontrolo: ĉiuj k=0..12, T=k(k+1)/2, L,R=0..T kaj max(0,L+R-T)<=I<=min(L,R). Eksplicite konstruitaj buleaj listoj kaj 223057549 ordigitaj paroj; signed_sum per egaleco, minimum-denominatora serĉo kontraŭ kardinaleca produkto kun Eŭklida redukto. 202735/202735 statoj, 0 malkongruoj; 63424 negativaj, 130243 pozitivaj, 9068 nulaj, maksimuma reduktita denominatoro 5929. Ĉiuj entjeraj interrezultoj ene de JS sekura entjera gamo. Abstrakta matematiko, ne realaj bandoj, ne Gleam, ne Native, ne cross-language differential, ne CI.

## Pordegoj
A — nur ĉi tiu kontrakto kaj DEVELOPMENT_STAGE.md; propra sama-SHA Native 574/574, read-only format/source-integrity kaj HEAD-kontroloj, Gleam1.18.1/OTP28, Canonical Names Lock, run/job/log/artifact/head_sha/digest kaj verification.log.
B — nur post A: unu nova produkta modulo kaj 12 unikaj testoj; 586/586 estas antaŭdiro, ne mezurita rezulto; propra sama-SHA Native+Names kaj artifact.
C — nur post B: dokumenta fermo, propra sama-SHA Native 586/586 + Names + artifact.
D — nur post C: fina metadata-markilo, propra sama-SHA Native 586/586 + Names + artifact; poste acceptance record kun propra exact-SHA CI antaŭ akcepto.
LAST_COMPLETED_STAGE=50 ĝis ĉiuj pordegoj. queued/in_progress ne PASS nek blokado; neniu duobla dispatch. Neniu Stage52, main, merge, publikigo, politika ŝanĝo aŭ plena datkonverto.
