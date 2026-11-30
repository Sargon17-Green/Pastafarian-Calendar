# Stadio 51 — DISCOVERY 47: signita konkordeco de ĉiuj indikilaj paroj — evidenco

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto
Programo: 55 stadioj
Baza akceptita HEAD de Stage50: 72652b824531a485a3ebfac2b8cefb97e9dd0b71
Kontrakto: STAGE51_DISCOVERY47_CONTRACT.md
Kontrakta SHA: 7e9f4ce9209921d91637cba581e00cd83a86737b
LAST_COMPLETED_STAGE restas 50 ĝis akcepto de ĉiuj Gate A–D kaj la fina acceptance-record CI.

## Gate A — akceptita

Preciza Gate A SHA: 7e9f4ce9209921d91637cba581e00cd83a86737b.
- Native run 46492221413, job 142107544585: completed/success, 574/574, neniuj malsukcesoj; Gleam 1.18.1 / OTP 28 / ERTS 16.4.0.8; read-only format/source-integrity kaj HEAD-kontroloj.
- Canonical Names Lock run 46492221600, job 142107544859: completed/success sur la sama SHA.
- Artifact 15412597663, 582 bytes; ZIP SHA256 b54e7352997400005f506cb2900fe832130206ed55c04fd3dad0905272d4d2f5, kongrua kun la registrita GitHub digest; CRC OK.
- verification.log SHA256 1a7a1d8194e711b5210ef36c431d639a781c671636774cc2098f5992e335d888.
Gate A estis akceptita antaŭ la nuna laboro; neniu rerulo de tiu akceptita SHA.

## Gate B — akceptita sur la fina formatter-patch SHA

### Produkta ŝanĝo kaj testoj
- Produkta commit: 4a1899d5d9cba3d8e2e74b4a6ead62cd88307c27, parent 7e9f4ce9209921d91637cba581e00cd83a86737b.
- La commit aldonis nur src/pastafari/discovery_47_signed_pair_agreement.gleam (145 linioj) kaj test/discovery_47_test.gleam (361 linioj).
- En la testdosiero estas precize 12 unikaj publikaj testfunkcioj: both_empty, left_empty, right_empty, disjoint_nonempty, equal_nonempty, left_subset, right_subset, partial_overlap, asymmetric_and_balanced_overlap, repeated_ids_duplicate_bands, wide_inverted_and_error_priority, deterministic_matrix.
- Post la preciza formatter-riparo, la finalaj blob SHA-oj estas: source c531b97be4a244f0b3acf5eebec0f86a47578b0d; test a37dba2fcd316b5cadba828b436bf874bbe8f3f9.
- Formatter-patch commit 86492b5ae60879c50d86d7d263eb50c3454d37e8, parent 4a1899d5d9cba3d8e2e74b4a6ead62cd88307c27. La diferenco al la produkto/test-commit estas nur la tri precizaj kanonikaj formatter-hunkoj (spacoj/linifaldoj/komoj); neniu semantika ŝanĝo. La patch tuŝis nur la du Stage51-dosierojn.

### Native
- Run: 46505705476; event push; branch Gleam+Esperanto; run_attempt 1; completed/success.
- Job: 142155246589, “Gleam 1.18.1 / OTP 28 / Stage01”; completed/success.
- La run head_sha, la viva branch HEAD kaj la komenca/fina HEAD en verification.log ĉiuj egalas al 86492b5ae60879c50d86d7d263eb50c3454d37e8.
- Medio: Ubuntu 24.04.5, Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8.
- gleam format --check src test sukcesis read-only; poste gleam test raportis 586 passed, no failures.
- La workflow poste sukcesis pri git diff --exit-code, git diff --cached --exit-code, neniu nekonata source/test-dosiero per git ls-files, kaj fina HEAD-kongruo.
- Ununura nebloka averto: neuzata import gleam/list en src/pastafari/discovery_13_next_bowl.gleam; ĝi estas ekster la novaj Stage51-dosieroj kaj ne kaŭzis malsukceson.

### Canonical Names Lock
- Run 46505705418; job 142155246836; completed/success sur la sama SHA 86492b5ae60879c50d86d7d263eb50c3454d37e8.
- La job-log montras kontrolon de CANONICAL_NAMES_LOCK.sha256 kontraŭ la realaj HEAD blobs; la job sukcesis.

### Artifact kaj log
- Artifact 15421081250, nomo gleam-stage01-native-head, 583 bytes.
- Elŝutita ZIP SHA256: 3acbfd6a01a0b484a8dda237e85e55fbe11f91c0b185f9629716fccd8217f0fc; ĝi kongruas precize kun la digest publikigita de GitHub.
- ZIP-integrity: unzip -t raportis “No errors detected in compressed data”.
- Interna verification.log: 7,122 bytes; SHA256 c25b50bc1fb4265aba3c081a82efd73b31c3a9d0ef5b9f376568bd106e776488.
- La interna log enhavas la HEAD, Gleam/OTP-version kaj “586 passed, no failures”.

Gate B estas akceptita: sama-SHA Native 586/586, Names Lock success, kaj artifact elŝutita kun digest/CRC/log kontrolitaj.

## Gate C — akceptita

Dokumenta fermo commit: 08385d476f3451ecd1efbc6f4796c210572aaba9, parent 86492b5ae60879c50d86d7d263eb50c3454d37e8. La commit ŝanĝis nur DEVELOPMENT_STAGE.md kaj ĉi tiun evidenc-dosieron.
- Native run 46514289974, job 142185594070: completed/success, preciza SHA 08385d476f3451ecd1efbc6f4796c210572aaba9; 586 passed, no failures; Gleam 1.18.1 / OTP 28 / ERTS 16.4.0.8.
- Read-only format, tracked/staged diff, no untracked source/test kaj HEAD-kontroloj sukcesis.
- Names Lock run 46514290236, job 142185595704: completed/success sur la sama SHA.
- Artifact 15424925460, 582 bytes; ZIP SHA256 e87a47f3b70c2010acb6001531c48e90bac33819ce9b068f4710104daba956f0, kongrua kun GitHub digest; CRC OK. verification.log SHA256 3c94330253dd98220e5c8854e4c4d1ab62a42462f956caa8be6487a04869fd1e.
Gate C estas akceptita.

Neniu Stage52, main, merge, publikigo, mana dispatch aŭ duobla rerulo. Scope restas nur DISCOVERY47.


## Gate D — akceptita; fina metadata-markilo kontrolita

Fina metadata-markilo commit: 793196866ff3cea484d0e1a9cd5d4c566c28d12c, parent 08385d476f3451ecd1efbc6f4796c210572aaba9. Ĝi ŝanĝis nur DEVELOPMENT_STAGE.md; neniu produkto aŭ testo estis ŝanĝita.
- Native run 46515188296, job 142188752069: completed/success sur preciza SHA 793196866ff3cea484d0e1a9cd5d4c566c28d12c; 586 passed, no failures; Gleam 1.18.1 / OTP 28 / ERTS 16.4.0.8.
- gleam format --check src test sukcesis read-only. git diff --exit-code, git diff --cached --exit-code, neniu nekonata source/test-dosiero kaj fina HEAD-kontrolo sukcesis.
- Canonical Names Lock run 46515188197, job 142188751106: completed/success sur la sama SHA; la log kontrolas la precizan HEAD kaj CANONICAL_NAMES_LOCK.sha256.
- Artifact 15425421827, 582 bytes; elŝutita ZIP SHA256 a1a41d515bbe06e74b83eaa27323f0c4adec0cdfcd312485795bccdf4435327d, precize kongrua kun GitHub digest; unzip -t OK.
- Interna verification.log SHA256 225c7348883efe0ab40ea4329e609685ccb62b6c5bd1f9845c5d417fad4d3012; 7,122 bytes, enhavas la precizan HEAD, medion kaj 586/586.
- La sama nebloka averto pri neuzata import gleam/list en discovery_13_next_bowl.gleam restas; ĝi ne influas la sukcesajn pordegojn.

Gate D estas akceptita. La fina metadata marker estas GATE_D_VERIFIED.

## Acceptance record — kandidato; propra CI atendata

La pordegoj A, B, C kaj D estas akceptitaj per propraj precizaj SHA-oj kaj Native/Names rezultoj. Ĉi tiu dokumenta commit registras la kompletan pruvĉenon. La acceptance record mem ankoraŭ postulas propran saman-SHA Native 586/586, read-only format/source-integrity/HEAD kaj Canonical Names Lock, kun elŝutita kaj digest-kontrolita artifact. Ĝis tiu CI sukcesos, LAST_COMPLETED_STAGE restas 50.


## Acceptance record — akceptita

Acceptance-record commit 63229e3bf79dce5696049e2076ba7affac303c95 ricevis propran saman-SHA CI:
- Native run 46516166688, job 142192230643: completed/success; preciza HEAD 63229e3bf79dce5696049e2076ba7affac303c95; 586 passed, no failures; Gleam 1.18.1 / OTP 28 / ERTS 16.4.0.8; read-only format/source-integrity/HEAD kontroloj sukcesis.
- Names Lock run 46516166827, job 142192229977: completed/success sur la sama SHA; log konfirmas precizan checkout kaj CANONICAL_NAMES_LOCK.sha256.
- Artifact 15424917906, 582 bytes; elŝutita ZIP SHA256 8defdb940a1b8f68de12b01ea5bc97bb622dcc476fc05884fd70ad9cac912775, egala al GitHub digest; unzip -t OK. verification.log SHA256 d9f4f972b3051deb09ea744fb2c93487ed4de1fd545f376a81f9f0fc10e53dc6, 7,122 bytes; preciza HEAD kaj 586/586.
La acceptance record estas akceptita.

## Fina stato de Stage51

DISCOVERY47 estas akceptita kiel Stage51. LAST_COMPLETED_STAGE=51. Ĉiuj pordegoj A, B, C, D kaj la acceptance record havas proprajn saman-SHA Native/Names pruvojn kaj kontrolitajn artifacts. La fina reconciliation estas nur dokumenta/metadata-kontrolo; ĝia propra Native/Names CI estas la lasta metadata-kontrolo.
Neniu Stage52, main, merge, publikigo aŭ plena datkonverto en ĉi tiu scope.
