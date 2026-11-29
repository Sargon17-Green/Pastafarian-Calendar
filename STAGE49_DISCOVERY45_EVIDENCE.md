# Stadio 49 — DISCOVERY 45: akcepta pruvo por pordegoj A kaj B

PROJECT_ID: PC-BRANCH-GLEAM-ESPERANTO
Branĉo: Gleam+Esperanto. LAST_COMPLETED_STAGE=48.
Kontrakto: STAGE49_DISCOVERY45_CONTRACT.md.
Baza akceptita SHA: c100171e0d6c0fb3e5f032f72ec40a785cca3aca.
Rajtigo: Issue #36 komento 7085562104; daŭra rajtigo ene de la ekzistanta 55-stadia programo.

## Gate A — akceptita

Preciza kontrakta HEAD 891c205a346eab5253eee34071ac98e30322b090; ĉi tiu HEAD enhavis nur la Stage49-kontrakton kaj DEVELOPMENT_STAGE.md-ŝanĝojn. Kontrakta blob 1b246c8d32d8cb24ff9c04870bd1c1c00d85547b; DEVELOPMENT_STAGE blob 395e809750e9f7f17dade77aa8bcf052c8bbfeb6.

Native [46240261266](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46240261266), job 141275236944: completed/success, 550/550, Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; read-only format, source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46240261319](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46240261319), job 141275237276: completed/success sur la sama SHA.
Artifact 15301309358: 580 bytes; ZIP SHA-256 f552a6ed053033ad92e728e8645c74f9b695b70a0266660e304cdc2eb8987f7b, egala al GitHub digest; CRC OK. verification.log SHA-256 6de4157eb8a8d6e2d65753fdab373724c6f2ffdd53a74c97e29ede9644dbb01b; ĝi konfirmas la precizan HEAD kaj la 550 sukcesajn testojn. Gate A akceptita sur tiu preciza SHA.

## Gate B — akceptita

La unua produkta commit estis 501753315575471f409340c61663a4dcbdc322e6. Native [46300746631](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46300746631) haltis ĉe gleam format --check: format-only failure; testoj ne ruliĝis. Names Lock [46300746641](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46300746641) sukcesis. Malsukcesa-run artifact 15326215509: ZIP SHA-256 e2ce641178aacca6e5fd0ee1dd2206e4e2b40e830897702fada8405a7bf02c2f; verification.log SHA-256 68fe6c837da1c35784edbde85f0c33b9294265b22d0feb1347e0c7932655f3d6. La log enhavas nur la precizajn formatter-diferencojn; kompilado kaj testoj ne komenciĝis.

La sola posta koda ŝanĝo estis formatter-only commit 01d35265cafd4252786e3b3df4ae72522730b0f7. La antaŭa kaj posta fonto/testo estis komparitaj post normaligo de blankspacoj kaj la formatter-forigita fina parametrokomo; neniu logika aŭ fixture-enhava ŝanĝo.
- Produkta blob: 964c0dab90e35e7343007d0173bff673150c70ea.
- Testa blob: 92235461ff583b4e5eb3d3818c57c11d9c370c14.
- Precize 12 novaj publikaj testoj: both_empty, left_empty, right_empty, disjoint_nonempty, equal_nonempty, left_subset, right_subset, partial_overlap, asymmetric_and_balanced_overlap, repeated_ids_duplicate_bands, wide_inverted_and_error_priority, matrix.

La produkta modulo vokas Stage48 precize unufoje, konservas previous, repropagas antaŭajn erarojn senŝanĝe, validigas heredajn kardinalecojn kaj reduktitajn CL/CR/J/Q/X/S/D, kontrolas J+Q+X=1, X=raw_d/(b*d), D=u/raw_d kaj B=2D-1 per krucmultipliko. Ĝi ne enumeras fenestrojn, ne vokas Stage21, ne mutacias staton kaj ne aldonas dependecojn. La test-orakolo nur en testoj enumeras Stage21-fenestrojn, uzas originalajn bandojn, konstruas la du buleajn listojn, nombras ordigitajn parojn kaj serĉas la minimuman denominatoron; ĝi ne uzas produktan gcd aŭ produktan formulon.

Native [46300957663](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46300957663), job 141465514376: completed/success sur preciza HEAD 01d35265cafd4252786e3b3df4ae72522730b0f7; Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8; 562 passed, no failures. Read-only formatter, tracked/untracked source-integrity kaj HEAD-kontroloj sukcesis.
Names Lock [46300957683](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46300957683), job 141465514892: completed/success sur la sama SHA; la log konfirmas checkout de tiu preciza SHA kaj sukcesan Canonical Names Lock-paŝon.
Artifact [15326141643](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46300957663/artifacts/15326141643): 581 bytes; ZIP SHA-256 3e7cc2841bb4b8c760e2f6e67c53e9e6e5ab73aa61247d12f3f1ea98f88bc8eb, egala al GitHub digest; CRC OK. verification.log SHA-256 9dd4f7cfed0f2b89e21b04feca63b9a6d909441630b3dc25f1271380df36a3a2; enhavas precizan HEAD, Gleam 1.18.1, OTP 28 / ERTS 16.4.0.8 kaj 562/562.

Sendependa abstrakta re-kontrolo de la 202735 kardinalecaj statoj donis 0 malkongruojn; tio ne estas Native aŭ differential. La Native testoj uzis realajn Stage21-gapojn kaj originalajn bandojn.

## Gate C — dokumenta kandidato, CI ankoraŭ atendata

Ĉi tiu commit enhavas nur STAGE49_DISCOVERY45_EVIDENCE.md kaj la ĝisdatigon de DEVELOPMENT_STAGE.md. Por akcepto necesas propra sama-SHA Native 562/562, read-only format/source integrity, Names Lock success kaj kontrolita job/log/artifact/digest. Ĝis tiu pruvo Gate C restas kandidato.

## Gate D — ne komencita

Nur post akcepto de C: aparta fina metadata-markilo, propra sama-SHA Native 562/562 + Names + artifact; poste aparta acceptance record kun propra exact-SHA CI. LAST_COMPLETED_STAGE=48 ĝis D kaj la acceptance record. Neniu Stage50, main, merge, publikigo aŭ plena datkonverto.
