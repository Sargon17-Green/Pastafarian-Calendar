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
