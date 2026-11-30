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

## Gate C — dokumenta kandidato; CI ankoraŭ atendata
Ĉi tiu ŝanĝo estas nur dokumenta fermo de Gate B kaj ĝisdatigo de DEVELOPMENT_STAGE.md. Neniu produkta kodo aŭ testdosiero estas ŝanĝita. La akcepto de Gate C postulas propran saman-SHA Native 586/586, Canonical Names Lock success kaj artifact kun digest-kontrolo. La dokumenta commit mem ne estas Gate C PASS; queued/in_progress ne estas PASS.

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
