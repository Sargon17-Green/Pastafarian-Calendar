# Stadio 50 — DISCOVERY 46: akcepta pruvo por pordegoj A kaj B

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto; programo 55 stadioj.
Baza akceptita SHA: 64ea2c4ef2aeb23565a85d7cf0625a144211911a; LAST_COMPLETED_STAGE=49.
Rajtigo: Issue #36 komento 7085562104; daŭra rajtigo por transiroj ene de la ekzistanta programo.
Kontrakto: STAGE50_DISCOVERY46_CONTRACT.md; blob 466e9d2d2707de9299e23af048587ee1a3fe9995.
Kontrakta/metadata HEAD por Gate A: 34bdbbce136d1eb13de75cc1ba1a7c344028cef4; DEVELOPMENT_STAGE blob deac555435b1d4cc0c2a8b2af996304319fb7cf4.

## Gate A — akceptita

Gate A enhavis nur la kontrakton kaj DEVELOPMENT_STAGE.md-ŝanĝojn; neniu produkta aŭ testa kodo estis ŝanĝita.

Native [46308238985](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46308238985), job 141488445345: completed/success sur preciza HEAD 34bdbbce136d1eb13de75cc1ba1a7c344028cef4; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 562 passed, no failures. La read-only formatter, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46308239045](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46308239045), job 141488445461: completed/success sur la sama SHA; checkout kaj Canonical Names Lock-paŝo sukcesis.
Artifact [15328483199](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46308238985/artifacts/15328483199): 579 bytes; ZIP SHA-256 77ef0c974648fd60611a1af611821fee2f6b66e2f4761b4be9fd5c096b255b6e, egala al GitHub digest. verification.log SHA-256 58bfe8ac23993a58d769c26311cd8d46273bf1d9d4726e180ed8a7f2b6bd8ddb; ĝi konfirmas la precizan HEAD, Gleam/OTP kaj 562/562.
Gate A estas akceptita sur tiu preciza SHA. La nura kompilila averto estas la antaŭekzista neuzata importo en discovery_13_next_bowl.gleam; ĝi ne kaŭzis malsukceson.

## Gate B — akceptita

La unua produkta/testa commit estis 7edc8c33dbb6edf10b1af47a43de0b0331ed244a kaj enhavis nur:
- src/pastafari/discovery_46_signed_concordant_balance.gleam
- test/discovery_46_test.gleam

La unua Native [46315067296](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315067296), job 141509988080: completed/failure ĉe gleam format --check; testoj kaj kompilado ne komenciĝis. La log montris nur precizajn formatter-diferencojn en la du novaj dosieroj. Names Lock [46315067355](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315067355), job 141509988536: completed/success sur la sama SHA.
Malsukces-run artifact [15331202239](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315067296/artifacts/15331202239): 1170 bytes; ZIP SHA-256 07c4da1fbc610590ecfa7b79d50b6ab4672a2937b39f2be80b31ad72f35a2d9b, egala al GitHub digest; verification.log SHA-256 43b51edbb4ead00f6e6b4101abd4f04f33cdfce37b42702baa9f9a2d197b93c5.

La sola posta ŝanĝo estis formatter-only commit 002e0ecd26c4bb4d8c1490d0d284dcc91e9455af. La fonto kaj testoj estis komparitaj post normaligo de blankspacoj kaj finaj parametro-komoj; neniu semantika, algoritma aŭ fixture-enhava ŝanĝo.
- Produkta blob: 906085c67b1413e9073b81124f8abcd6efd27d47.
- Testa blob: 392dcc848ed7febe0abcb683524e2a3a3f511f95.
- Precize 12 novaj unikaj publikaj testoj: both_empty, left_empty, right_empty, disjoint_nonempty, equal_nonempty, left_subset, right_subset, partial_overlap, asymmetric_and_balanced_overlap, repeated_ids_duplicate_bands, wide_inverted_and_error_priority, deterministic_matrix.

La produkta modulo vokas Stage49 precize unufoje, repropagas antaŭajn erarojn senŝanĝe kaj konservas la kompletan previous-valoron. Ĝi validigas la hereditajn kardinalecojn kaj reduktitajn frakciojn J/Q/X, la rilaton S=J/(J+Q), la rektan TT/FF-kardinalecan identecon kaj C=2S-1 per krucmultipliko. Ĝi uzas ekzaktajn entjerojn kaj lokan gcd; ne enumeras fenestrojn, ne vokas Stage21, ne mutacias staton kaj ne aldonas dependecojn. La nedifiniteco NoConcordantPairs restas aparta de nulo.

La sendependa test-orakolo nur en testoj rekte enumeras Stage21-fenestrojn, kontrolas membrecon kontraŭ la originalaj bandoj, konstruas la indikilajn listojn laŭ la malplena-fonta konvencio kaj eksplicite nombras TT, FF, TF kaj FT per nestitaj bukloj. La minimuma denominatoro estas serĉata per rekta divisibility-kontrolo; la orakolo ne uzas produktan gcd aŭ la produktan kardinalecan formulon. La testoj kontrolas previous, Stage43 S, hereditajn kardinalecojn, simetrion, redukton kaj C=2S-1.

Native [46315236563](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315236563), job 141510531677: completed/success sur preciza HEAD 002e0ecd26c4bb4d8c1490d0d284dcc91e9455af; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 574 passed, no failures. La read-only gleam format --check, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46315236530](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315236530), job 141510531427: completed/success sur la sama SHA; checkout kaj Canonical Names Lock-paŝo sukcesis.
Artifact [15331139871](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315236563/artifacts/15331139871): 582 bytes; ZIP SHA-256 6730b51c4ab9ae7e6752689fa84406605a6f79c0959ee638ce4a2c7558049372, egala al GitHub digest; verification.log SHA-256 733a5144b2d04ddedd55d204a6ca0e5c414e217355c9d3425da223ed2e43037b. La log enhavas la precizan HEAD, Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8 kaj 574/574.

Gate B estas akceptita sur la preciza SHA 002e0ecd26c4bb4d8c1490d0d284dcc91e9455af. La antaŭekzista neuzata-importa averto restas neblokanta.

## Gate C — dokumenta kandidato, CI atendata

Ĉi tiu commit aldonas nur ĉi tiun pruv-dokumenton kaj ĝisdatigas DEVELOPMENT_STAGE.md. Por akcepto necesas propra sama-SHA Native 574/574, read-only format/source-integrity kaj HEAD-kontroloj, Names Lock success, kaj kontrolitaj run/job/log/artifact/digest.

## Gate D — ne komencita

Nur post akcepto de C: fina metadata-markilo kaj propra sama-SHA Native 574/574 + Names + artifact; poste acceptance record kun propra exact-SHA CI. LAST_COMPLETED_STAGE=49 ĝis D kaj la acceptance record. Neniu Stage51, main, merge, publikigo aŭ plena datkonverto.


## Gate C — akceptita

Native [46315764318](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315764318), job 141512160800: completed/success sur preciza HEAD 9f9849a2c8d780b638891a1be0deccd64d5409f1; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 574 passed, no failures. Read-only format, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46315764396](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315764396), job 141512160848: completed/success sur la sama SHA.
Artifact [15332255217](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46315764318/artifacts/15332255217): 582 bytes; ZIP SHA-256 2b39623856b9f5a037580eccd635c623dd7a3c0aeb03d1e7de98925d90c0009b, egala al GitHub digest; CRC OK. verification.log SHA-256 62433fdb6e8fe34db16fe37cd9faeb5335919b8ca8f7ea077566997343c91e35. Gate C akceptita.

## Gate D — akceptita

La fina metadata-markilo estas en preciza HEAD 961e2a5163c3034a961ba03094899fe1bce53f1f; neniu produkta aŭ testa kodo ŝanĝiĝis.
Native [46316065796](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316065796), job 141513096279: completed/success; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 574 passed, no failures. Read-only format, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46316065717](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316065717), job 141513096073: completed/success sur la sama SHA.
Artifact [15331318702](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316065796/artifacts/15331318702): 582 bytes; ZIP SHA-256 a7994fb7e6f97fc26128724f46345a7cb240c52528224729f3c3f356b7e38e6b, egala al GitHub digest; CRC OK. verification.log SHA-256 439b42cac4a05ca55138d20d462a25aec89e8edb0d90f1692c886a17d5977cb6. Gate D akceptita.

## Acceptance record — kandidato, propra CI atendata

Ĉi tiu commit registras la akceptitajn A–D kaj la kompletan saman-SHA-raporton. La acceptance record mem ankoraŭ bezonas sian propran Native 574/574, read-only format/source-integrity/HEAD kaj Names Lock sur unu preciza SHA. LAST_COMPLETED_STAGE=49 ĝis tiu kontrolo sukcesos.


## Acceptance record — akceptita

La acceptance-record commit 9b7c9c50678e8eee81427c483dc529d53901e066 ricevis sian propran saman-SHA CI:
Native [46316570040](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316570040), job 141514693757: completed/success, 574 passed, no failures; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; preciza HEAD kontrolita, read-only format/source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46316570031](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316570031), job 141514693832: completed/success sur la sama SHA.
Artifact [15332660188](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46316570040/artifacts/15332660188): 582 bytes; ZIP SHA-256 66533ae5ad3e8678904b74e1e26e910563d0549e5b9acb2c2bc957168886ff95, egala al GitHub digest; CRC OK. verification.log SHA-256 c1b84d9ec7a374110d1c4298fb52976c2ad21153459cabd45eb3aeb08c647852.
La acceptance record estas akceptita. Ĉiuj pordegoj A, B, C, D kaj la acceptance record estas akceptitaj per precizaj SHA-oj kaj propraj Native/Names rezultoj.

## Fina stato de Stage50

DISCOVERY46 estas akceptita kiel Stage50. LAST_COMPLETED_STAGE=50. Neniu Stage51, plena datkonverto, main, merge aŭ publikigo estis farita en ĉi tiu Stage50-scope. Ĉi tiu fina reconciliation-commit konservas la kompletan saman-SHA pruvĉenon; ĝia propra Native/Names CI estas la lasta metadata-kontrolo.
