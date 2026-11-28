# Stadio 48 — DISCOVERY 44: akcepta pruvo por pordegoj A kaj B

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto. LAST_COMPLETED_STAGE=47.
Kontrakto: STAGE48_DISCOVERY44_CONTRACT.md.

## Gate A — akceptita (antaŭe kontrolita)

Preciza SHA 23f8741f1a876a27f70c9720ed361c03dec4805f. Native [46187092004](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46187092004), job 141109316419: 538/538, format/source integrity PASS. Names [46187091865](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46187091865), job 141109316477: success. Artifact 15280042593, ZIP SHA-256 4c351487747fa70742c41f98171ea85ce58495c20b073d9d7262661921523e3f; verification.log SHA-256 b913b7afedaae618027f008105e8c074e88580cc8878e6e7d09c9a50385ebea0. Antaŭkontrolo 202735/202735 abstraktaj kardinalecoj, ne Native aŭ translingva differential.

## Gate B — akceptita

Origina SHA 836fab0c1f20e982af36f919f01e0332af4658c8: Native 46189973165, job 141118309347, format-only failure; testoj ne ruliĝis. Names 46189973163, job 141118309537, success. Artifact 15281123514, ZIP SHA-256 cbd065c0c322948b47a380b03da132913d057f797ebd0ab5c22d87386f4a63c6. Unu formatter-hunk korektita ĉe 6fcd894de672a6e518629c460be1dcefe30b651b; neniu semantika ŝanĝo laŭ antaŭa kontrolita diff.

Fonto `src/pastafari/discovery_44_conditional_discordant_direction.gleam` blob 7da6dbe7dac418b1d4a467287d054523862440bd; testoj `test/discovery_44_test.gleam` blob 8e7abd8819b01274f8b99a1b94980b9dc27f5a15. 12 unikaj testoj: both_empty, left_empty, right_empty, disjoint_nonempty, equal_nonempty, left_subset, right_subset, partial_overlap, asymmetric_overlap, repeated_ids_duplicate_bands, wide_inverted_and_error_priority, matrix. La test-orakolo enumeras indeksajn fenestrojn el Stage21-gapoj kaj ordigitajn buleajn parojn kun originalaj bandoj; minimuma denominatoro per serĉo, ne produkta gcd. La produkta modulo vokas Stage47 unufoje, konservas previous kaj erarojn, ne enumeras fenestrojn. Samlingva oracle, ne translingva differential.

Native [46194807654](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46194807654), job 141133487603, push attempt 1 completed/success sur preciza HEAD 6fcd894de672a6e518629c460be1dcefe30b651b; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 550 passed, no failures; read-only format, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names [46194807656](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46194807656), job 141133487948, completed/success sur sama SHA; checkout kaj Canonical Names Lock kontrolitaj.
Artifact [15283336212](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46194807654/artifacts/15283336212): 581 bytes, ZIP SHA-256 c6608c8df554bfc7f8b5cc28fd991306228464228521d371741ba6235d152e87 egalas al GitHub digest, CRC OK; verification.log SHA-256 fb568ccb7601ad3ab229c2ac4a40be56db7ac527a2e32db09602df5ce060f89e konfirmas precizan HEAD kaj 550/550. Antaŭekzistanta unused gleam/list import kaj Node20 avertoj neblokaj.

## Gate C — dokumenta fermo, CI atendata

Nur ĉi tiu dokumento kaj DEVELOPMENT_STAGE.md. Necesas propra sama-SHA Native 550/550, read-only format/source integrity, Names Lock success kaj kontrolita job/log/artifact/digest. Gate C ne akceptita ĝis pruvo.

## Gate D — ne komencita

Nur post C: aparta fina metadata-markilo kaj propra sama-SHA Native 550/550 + Names + artifact, poste acceptance record kun propra exact-SHA CI. LAST_COMPLETED_STAGE=47 ĝis D. Neniu Stage49, main, merge, publikigo aŭ plena datkonverto.
