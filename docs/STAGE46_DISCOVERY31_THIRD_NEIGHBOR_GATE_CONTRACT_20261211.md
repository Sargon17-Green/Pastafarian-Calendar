# Stage46 — Discovery31: interaksiyon sa ikatlong kapitbahay ng mga gumagalaw na Year-5000 gate

Petsa: 2026-12-11  
Katayuan: bukas na pananaliksik lamang; walang production patch, activation, pagtanggap o pagbabago sa main.

## Layunin

Sinuri ng Stage44 ang mga target offset na -1, 0, +1 sa paligid ng apat na gumagalaw na gate. Pinalawak ng Stage45 ang saklaw sa ikalawang kapitbahay: -3, -2, +2, +3. Susuriin ng Stage46 ang susunod na magkabilang banda: -5, -4, +4, +5.

Layunin nitong alamin kung may paglihis o interaksiyong lumilitaw sa ikatlong kapitbahay ngunit hindi nakikita sa mga naunang banda. Limitado ang konklusyon sa mga eksaktong araw na sinuri; hindi ito pahayag tungkol sa lahat ng araw na mas malayo sa mga gate.

Hindi babaguhin ang implementation o normative oracle. Ang inaasahang resulta ay kukunin lamang sa hiwalay na normative path na nasa oracle/NormativeScroll.ps1.

## Nakatakdang ninuno

Ang eksaktong selyadong Stage45 predecessor ay commit 3228badbd362788f85d1da0fa86548aaae4c4ba0. Ang DEVELOPMENT_STAGE.md blob nito ay ffced91511a6797d08323121786d1b64e80af6c4; SHA256 ng bytes ay 436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b. Tinanggap na ng may-ari ang Stage45 noong 2026-12-11.

Dapat maging ninuno ng kasalukuyang Stage46 checkout ang eksaktong Stage45 commit. Dapat maibalik ng Stage46 metadata projection ang eksaktong selyadong Stage45 metadata bytes. Hindi maaaring baguhin ang LAST_COMPLETED_STAGE=45. Nananatiling hindi binabago ang mga source at oracle file.

## Eksaktong saklaw ng mga file

Ang diff mula sa nakapirming Stage45 commit hanggang sa Stage46 checkout ay dapat maglaman lamang ng pitong landas na ito:

- `.github/workflows/canonical-names-lock.yml`
- `DEVELOPMENT_STAGE.md`
- `docs/STAGE46_DISCOVERY31_THIRD_NEIGHBOR_GATE_CONTRACT_20261211.md`
- `src/StageMetadataState.ps1`
- `tests/Stage46.Tests.ps1`
- `tests/StrictUtf8StageMetadata.Tests.ps1`
- `tests/VerifyStage46Evidence.ps1`

Ang `tests/StrictUtf8StageMetadata.Tests.ps1` ay regression guard ng Stage01 para tanggapin lamang ang eksaktong Stage46 research-only metadata habang pinananatili ang mga nakapirming kondisyon ng Stage45. Pagsusulit lamang ito; hindi nito binabago ang production source o ang normative oracle.
## Eksaktong matrix

Itakda ang F = Get-NormFoundationDay at Y = Get-NormYear5000(F), na may O = OpenGateDay at C = CloseGateDay. Gamitin ang anim na calculation day:

- O-1, O, O+1
- C-1, C, C+1

Para sa bawat calculation day d, muling kunin nang hiwalay ang kasalukuyang taon, nakaraang taon at susunod na taon. Ang apat na ordered gate ay:

1. previous.OpenGateDay
2. previous.CloseGateDay
3. current.CloseGateDay
4. next.CloseGateDay

Sa bawat gate g, eksaktong target offset ang -5, -4, +4, +5. Bawat calculation day ay may 16 natatanging target; kabuuan: 96 source context at 96 independent oracle context.

Sa bawat target, ihambing ang Invoke-CalendarDateSpaghetti(d,t) at Invoke-NormSauce(d,t). Para sa bawat seal 1..10:

- Ihambing ang First at Step ng answer stream.
- Tiyaking First ay nasa [1,M] at Step ay -1 o +1.
- Tiyaking legacyOrderMemoryWriteCount ay 58 at patch12InvocationCount ay 1.
- Patakbuhin ang Get-Patch13AcceptedRank at Get-Patch14WideAcceptedRank laban sa magkahiwalay na expected arithmetic na kinuwenta mula sa normative stream.

Short rank families: 1, floor(M/2)+1, M-1, M.  
Wide rank families: M+1, floor(M²/2)+1, M²-1, M².

Dapat magkaroon ng kahit isang rejecting at kahit isang non-rejecting case sa bawat domain. Walang pahayag na napatunayang statistical uniformity.

## Mixed interaction

Para sa apat na magkatabing pares ng calculation day (0,1), (1,2), (3,4), (4,5), sa bawat gate, sa bawat magkatabing pares sa ordered offset list [-5,-4,+4,+5], at sa bawat seal 1..10, ihambing ang mixed First finite difference modulo M at ang parity ng Step sign.

## Nakapirming bilang ng assertion

- Structural guards: 67.
- Endpoint: 6 calculation day × 4 gate × 4 offset × 10 seal = 960.
- Bawat endpoint: 6 stream/domain assertions + 4 short family × 4 assertions + 4 wide family × 6 assertions = 46.
- Endpoint assertions: 960 × 46 = 44,160.
- Mixed rectangle: 4 day-pair × 4 gate × 3 offset-edge × 10 seal = 480; dalawang assertion bawat isa = 960.
- Kabuuan: 44,160 + 960 + 67 = 45,187; inaasahang failure: zero.
- Short rank cases: 3,840; wide rank cases: 3,840.

Gamitin ang System.Numerics.BigInteger sa day arithmetic, offset at rank arithmetic.

## Pagpapatakbo at ebidensya

- Windows PowerShell 5.1 sa Windows.
- Eksaktong checkout SHA, malinis na tracked worktree at eksaktong allowlist ng Stage46 files.
- Naka-pin na Stage45 predecessor regression sa eksaktong commit 3228badbd362788f85d1da0fa86548aaae4c4ba0; ang isolated mode ay dapat markahang NOT_RUN_QA_ISOLATED para sa Stage44 same-run dependency, hindi SUCCESS.
- Dapat pumasa ang kasalukuyang Windows native baseline at ang naka-pin na Stage45 predecessor recheck bago patakbuhin ang Stage46 matrix.
- Panatilihin ang transcript at metadata na naglalaman ng project ID, eksaktong SHA, predecessor SHA/blob/digest, run ID, runtime, matrix counts, assertion counts, at mga marker na NOT_ACTIVATED / NOT_CLAIMED.
- I-verify ang completed run, job, log, exact SHA at artifact bago magpasiya sa resulta.

## Interpretasyon

Ang 45,187/45,187 assertions na may eksaktong bilang ng matrix at zero failure ay magpapatunay lamang ng Stage46 bounded research PASS. Hindi nito ina-activate ang Stage46, hindi nito ina-update ang LAST_COMPLETED_STAGE, at hindi ito pagtanggap sa production change. Walang pagbabago sa main, merge o release.

Kapag may mismatch, panatilihin ang unang tuple (calculation-day index, gate index, offset index, seal at rank family), ihambing ang actual at independent normative value, at ihiwalay ang sanhi. Huwag tawaging EXPECTED_RED ang mismatch at huwag baguhin ang production source nang walang napatunayang depekto at kaukulang gate.


## 2026-12-11 — G2: pasya A at eksaktong kontrata sa paglilipat

Pinahintulutan ng may-ari ang evidence-only na landas tungo sa pagselyo ng Stage46, nang walang pagbabago sa numerikal na production code. G1 ay PASS_RESEARCH_ONLY ayon sa pakete STAGE46_G1_HATOL_20261211.zip (6682 byte, SHA256 00b9eeb92745548797475f8a19939100097c57d170bf7fc6a4607c766d81b048). Muling sinuri ang live run 48749603605 attempt 1, 19 SUCCESS/4 SKIPPED/0 FAILURE, apat na mahalagang job SUCCESS at dalawang API artifact digest. Hindi muling binuksan ang ZIP sa G2; ang CRC ay mula sa G1. Hindi ituturing na PASS ang isolated Stage44 dependency NOT_RUN_QA_ISOLATED.

### Nakapirming G3 candidate (hindi pa inilapat)

Eksaktong base ng metadata: a67dd37554b423932683ff07581dc608faa75c50, blob 8bfc0e6e60cb83131a017b704d4df0c9a8efe33e, 964 natatanging key; panatilihin ang UTF-8 na walang BOM, LF, lahat ng dating blank line, order at final LF. Iisang paglitaw lamang ng bawat lumang linya ang maaaring palitan. Dalawang pagbabago lamang:
- STAGE46_PLANNING_STATUS=CONTRACT_OPEN → STAGE46_PLANNING_STATUS=EVIDENCE_ONLY_CANDIDATE
- STAGE46_RUNTIME_VERIFICATION=NOT_RUN → STAGE46_RUNTIME_VERIFICATION=RESEARCH_PREFLIGHT_VERIFIED

Idagdag sa pinakadulo sa eksaktong pagkakasunod:
```text
STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY
STAGE46_G3_CANDIDATE_REGRESSION=PENDING_NEW_SHA
STAGE46_RESEARCH_SHA=a67dd37554b423932683ff07581dc608faa75c50
STAGE46_RESEARCH_RUN=48749603605
STAGE46_RESEARCH_ATTEMPT=1
STAGE46_RESEARCH_JOB=149864414640
STAGE46_RESEARCH_ARTIFACT=16503617524
STAGE46_RESEARCH_ARTIFACT_SHA256=2c84c94c991bf75b3507da1e1beab04d8e21fdd4a3a3ffbbcfbea5e51ee150bb
STAGE46_RESEARCH_STAGE45_JOB=149861927977
STAGE46_RESEARCH_STAGE45_ARTIFACT=16503301369
STAGE46_RESEARCH_STAGE45_ARTIFACT_SHA256=4a0f690d0b3b51fb31171a31632e179dc22b6d6361756913dd73a9c207d6b646
STAGE46_RESEARCH_STAGE44_DEPENDENCY=NOT_RUN_QA_ISOLATED
STAGE46_RESEARCH_ASSERTIONS_PASSED=45187
STAGE46_RESEARCH_ASSERTIONS_FAILED=0
STAGE46_RESEARCH_SHORT_REJECTING_CASES=480
STAGE46_RESEARCH_WIDE_REJECTING_CASES=480
STAGE46_RESEARCH_RESULT=BOUNDED_ORACLE_PASS_NOT_ACCEPTED
```
Inaasahang 981 natatanging key; nakaimbak at nabasang muli na proposed Git blob 65a12493f66cbd8f354c7fc32fc74908bf876fdf, HINDI tracked metadata. Ang projection na nag-aalis ng buong Stage46 suffix at nagbabalik ng CURRENT_STAGE=45 at CURRENT_DISCOVERY=30 ay byte-identical sa selyadong Stage45 blob ffced91511a6797d08323121786d1b64e80af6c4. LAST_COMPLETED_STAGE=45; ACTIVATION=NOT_ACTIVATED; NATIVE_ACCEPTANCE=NOT_CLAIMED; SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN. Ang G2 static exact-text checker ay tumanggap ng 1 eksaktong candidate at tumanggi sa 12 mutasyon (maagang LAST, activation, acceptance, seal, binagong ninuno, digest, duplicate, dagdag na key, kulang na key, maling isolated dependency, maagang G3 PASS, BOM). Hindi ito PowerShell execution o patunay ng production classifier; kailangang ipatupad ang guard sa G3.

### Eksaktong saklaw

Mula sa selyadong Stage45 commit 3228badbd362788f85d1da0fa86548aaae4c4ba0, ang pitong nakalistang landas sa itaas lamang ang maaaring magbago; walang dagdag na file. Mula sa research SHA a67dd37554b423932683ff07581dc608faa75c50, ang G2 ay pagbabago lamang sa kontratang ito; ang G3/G4 ay maaaring baguhin ang metadata, classifier at compatibility projection, Stage46/strict UTF-8 tests, evidence verifier at canonical workflow sa parehong allowlist. Huwag baguhin ang numerikal na source, normative oracle, anumang hindi Stage46 na metadata field o dating gate. Huwag paluwagin ang existing RESEARCH_PREFLIGHT route. Tanggapin lamang ang eksaktong candidate profile (kabilang ang byte-exact projection, mga nakapirming key at halaga); gumamit ng hiwalay na route EVIDENCE_ONLY_CANDIDATE. Ang mga lumang regression ay tatanggap lamang ng wastong projection, hindi arbitraryong Stage46. Kailangang pumasa ang positive at adversarial lifecycle tests sa tunay na PowerShell.

### G3 — bagong eksaktong candidate SHA

Suriin ang branch lease at allowlist bago ang guarded commit. Iisang automatic push run sa bagong SHA; walang manual o duplicate dispatch. Kailangan: canonical verify, Windows PowerShell 5.1 baseline, Stage23 finalizer dalawang ulit na may eksaktong magkaparehong digest, Stage44 sealed regression at Stage45 sealed predecessor regression sa parehong run na may independently verified exact SHA/job/artifact binding. Ang isolated skip ay hindi SUCCESS. Ipatupad ang Stage46 candidate matrix sa bagong SHA, 45187/0, 96+96 contexts, 960 endpoints, 480 rectangles, 67 guards, 3840+3840 rank cases at 480+480 rejecting. Panatilihin ang hiwalay na adjudicator na susuri sa run/attempt, job conclusions, artifact bytes, SHA256, CRC, transcript, metadata, source/ancestor locks at mga negatibong kaso. I-save ang G3 receipt bago ang G4. Bigo o kulang na resulta: huwag ilapat ang selyo.

### G4 — fail-closed na selyo at pinal na readback

G3 result at future seal result ay hindi pa kilala; walang likhang ID o digest. Ang eksaktong schema ng receipt sa bawat phase ay PROJECT_ID, PHASE (G3 o G4), HEAD_SHA, RUN_ID, RUN_ATTEMPT, VERIFY_JOB, BASELINE_JOB, STAGE44_JOB, STAGE45_JOB, STAGE46_JOB, STAGE44_ARTIFACT, STAGE44_ARTIFACT_SHA256, STAGE45_ARTIFACT, STAGE45_ARTIFACT_SHA256, STAGE46_ARTIFACT, STAGE46_ARTIFACT_SHA256, FINALIZER_ARTIFACT, FINALIZER_SHA256, FINALIZER_IDEMPOTENCY, ASSERTIONS_PASSED, ASSERTIONS_FAILED, STAGE44_RECHECK, STAGE45_RECHECK, RESULT. Dapat eksaktong hanay ng key, walang duplicate/extra/missing; lahat ng ID/digest ay mula sa aktuwal na canonical API at mga bytes; run attempt 1, 45187/0, parehong predecessor recheck SUCCESS, finalizer PASS_TWICE_UNCHANGED_SHA256. Ang receipt ay i-lock sa eksaktong bytes at Git blob/SHA256 bago baguhin ang metadata. Ang G4 SHA/run/job/artifact ay bagong natatangi kumpara sa G3.

Pagkatapos lamang ng G3 adjudication, gawin ang seal-pending profile: PLANNING_STATUS=IMPLEMENTED_PREFLIGHT_VERIFIED, RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED, G3_CANDIDATE_REGRESSION=PASS, ACTIVATION=EVIDENCE_ONLY_CONFIRMED, NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED, SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA; LAST_COMPLETED_STAGE ay mananatiling 45. Idagdag ang STAGE46_G3_RECEIPT_SHA256 mula sa beripikadong receipt at ang eksaktong G3 run/SHA/job/artifact/digest fields mula rito. Huwag baguhin ang nakapirming research fields. Patakbuhin ang eksaktong G4 seal regression at independiyenteng adjudication sa bagong SHA; kung pumasa, pinal na profile: LAST_COMPLETED_STAGE=46, SEAL_COMMIT_NATIVE_RECHECK=PASS, idagdag STAGE46_G4_RECEIPT_SHA256 at G4 run/SHA/job/artifact/digest fields. Ang mga field ng bawat receipt at ang lahat ng eksaktong halaga ay dapat ma-freeze mula sa natapos na evidence bago ang susunod na commit; walang maluwag na profile. Gawin ang final no-force update, readback, exact seven-path comparison at canonical exact-seal recheck. Hindi final accepted ang Stage46 hangga't hindi pumapasa ang lahat ng kinakailangang gate sa pinal na SHA. Walang Stage47, main, merge o release.

G2: SAKLAW_AT_CANDIDATE_PROPOSAL_FROZEN. Hindi inilapat ang candidate bytes, hindi binago ang classifier o production code sa G2, walang bagong Native run o Stage46 acceptance.
