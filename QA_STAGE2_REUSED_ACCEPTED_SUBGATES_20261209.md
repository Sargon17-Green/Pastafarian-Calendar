# Adjudiko di antecedante QA-subpordegi

Projekto: PC-BRANCH-LOGO-IDO (Logo+Ido)  
Dato: 2026-12-09  
Skopo: nur reutilizo di kompleta, verificita pruvi; nula Native-relancho.

## Partitiono di cutlet

Run: `46175653941`  
QA brancho: `qa/logo-ido-stage2-cutlet-partition-20261128`  
HEAD: `2222f8a709deb5f3699a68575fc02021c849b938`

Ambi Native-jobi finishez `completed/success`:
- small-exhaustive: 204 domeni, 1,024 partitioni, 4,528 Native kontroli; 21 invalid-input kontroli.
- large-boundary: 20 domeni, 84 partitioni, 376 Native kontroli.
- Host-oraklo: 650 domeni, 4,095 kompozicioni, 66 vakua domeni, 24,576 lexikografiala index/inverse kontroli; `CP_HOST_ORACLE=PASS`.

Artifakti:
- `15275487519`, SHA-256 `ad847ae1e1d75979361a9886b2fcac75230c6615ea756b9ed87b5b1795a90457`; ZIP-CRC PASS; interna file-hashi 3/3 PASS.
- `15275508254`, SHA-256 `d3e96b0271afd7d5251396a2d49c8656ab8e92176d302e486dbed13c77068df8`; ZIP-CRC PASS; interna file-hashi 3/3 PASS.

La kandidata blob `qa/logo_cutlet_partition_candidate.logo` esas identa en la nuna QA brancho: `a5397270fdba58b364b5ff37bd07168662f17e4e`. Ca subpordego ne aceptas la aparta ASK(2,21) integration wrapper.

## Quinteto di proceduri production e diferenciala E2E-kontrolo

Run: `47435232436`; job: `145398583040`.  
QA brancho: `qa/logo-ido-stage2-production-quintet-20261204`  
HEAD: `0e67293ccd242e34cf6f6485844475c532f62f85`

Rezultati:
- Host CHOOSE.RANK: 4,548 self-tests, 26 validi kazui, 13 invalidi kazui; `QR_HOST_PASS`.
- Native: 70/70 kontroli, exit 0, `UP_NATIVE_PASIS`.
- ASK streams: (2,20), (2,21), (1,11), (1,12), omna PASS.
- `UP_PRODUCTION_QUINTET 5`; `UP_RANK_DISPATCH 1`.
- UCBLogo 6.2.5, commit `a0215433f07384e4c42fe247525867f11e6f32f7`.
- CPU 857.39 s; elapsed 857.46 s; maximum RSS 23,152 KiB.

Artifakto `15894678948`: SHA-256 `b4fe7bcd4de6d80b7c82b3db8431d963c15a0879001244862f2d757b2d626285`; ZIP-CRC PASS; `SHA256SUMS` 11/11 PASS; Native exit 0.

La sekvanta kandidata blob-i konkordas inter la aceptita quintet commit e la nuna QA brancho:
- `qa/logo_production_quintet_driver.logo`: `7275087175c091d742631bf7e72489fa869a70b3`
- `qa/logo_choose_rank_candidate.logo`: `b7d64f4ae8cc6a287f6bdb6b9fe9ac9a0d1fbed7`
- `qa/logo_choose_wide_limb_candidate_v3.logo`: `34a952db7f3bb70a8258f37aee5bf97fc82a575e`
- `qa/logo_cutlet_partition_candidate.logo`: `a5397270fdba58b364b5ff37bd07168662f17e4e`
- `qa/logo_ask21_cutlet_candidate.logo`: `44e0046bb768c56fe8984e41549b389c64ed0f4e`
- `qa/logo_real_sauce_candidate.logo`: `d00b7507f3d36d56bde6e22209dfb3ee1688a874`
- `test/normative_reference.logo`: `1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376`
- `src/exact_integer.logo`: `f2c1a8aa5822423402cd5825255891183f0fc83c`

## Limo di la adjudiko

La cutlet partition QA-subpordego e la kernala production-quintet/E2E QA-subpordego esas aceptita segun la supra pruvi. To ne aceptas la plena kvin-kampa Appendix-A dato, la nomi-integrado, la weaving, Stage 2, production source, kanonika brancho, merge, od publikigo.

## Nomi di la dato finala

Run: `47529146198`; job: `145702222596`.  
QA HEAD: `cad3a975bc37db4304980606bbdc85e602f351b8`.

- Host: 16,064 exhaustive permutation cases, 256 boundary cases, 132 invalid cases; `names-host.log` PASS.
- Native aggregate: 5,679/5,679 kontroli; `ND_NATIVE_PASIS`.
- Exhaustive shard: 2,365 permutations, 4,751 checks; exit 0; 26.48 s wall; maximum RSS 12,116 KiB.
- Boundary shard: 256 cases, 132 invalid cases, 6 guards, 3 catalog checks; 909 checks; exit 0; 12:35.60 wall; maximum RSS 23,388 KiB.
- Integration shard: ASK(5,22) e ASK(5,33), 19 checks; exit 0; 14:01.65 wall; maximum RSS 22,088 KiB.
- UCBLogo 6.2.5, commit `a0215433f07384e4c42fe247525867f11e6f32f7`.

Artifakto `15937751984`: SHA-256 `19baa83412e27fabc32e1a424e51ea2f3f5a2718029656d8ce7deb5c520bd5ef`; ZIP-CRC PASS; interna manifesto 16/16 PASS.

La kandidata e sua driver blobs konkordas kun la nuna QA brancho:
- `qa/logo_final_date_names_candidate.logo`: `ec5271945286741866cc5ae7dd0ca4ddf1a89d24`
- `qa/logo_final_date_names_driver.logo`: `c5108f3f5823f568e6854f729712d8f761ffdb91`
- `qa/logo_final_date_names_host_audit.js`: `48b214754b19f1a5341db4cf87ec576963dfcea0`
- `test/normative_reference.logo`: `1c6665771bcb1b1ebec5ee0be0b861bb1c3cf376`
- `src/exact_integer.logo`: `f2c1a8aa5822423402cd5825255891183f0fc83c`

La nomi-subpordego esas aceptita; to ne aceptas weaving ASK(4,32), cutlet materialization, la kompleta kvin-kampa dato, od Stage 2.

## Geometrio di monati per ASK(3,30) e ASK(3,31)

Adjudiko: run `47911425908`, job `146949617434`, HEAD `047a34fa1d59bf1009232df271fe11ce20f656f0`.

La Native-pruvo di 21 kontroli esis importita sen relancho de run `47892156370`, job `146885002261`, artifact `16094403057`, SHA-256 `93f350cc7980f32a46b4bd39c4dd9bf157b1cae6f6565a0e68eddd40cf290c8a`; ZIP-CRC, manifesto 20/20, driver e source locks PASS. La originala workflow falis nur en adjudikala parser; la importita Native log havas exit 0 e `MGI_NATIVE_PASIS`.

La adjudikala host-oraklo raportis:
- 629 month-geometry self-tests;
- 1,250 CHOOSE.RANK self-tests;
- 6 stream-parser kazui;
- independent DP differential PASS;
- monthCount=45, span=4,244;
- month-lengths: `115 108 119 109 106 81 115 114 117 120 98 52 81 97 121 97 115 96 107 61 106 115 119 39 84 103 115 107 55 119 97 50 122 110 81 54 101 83 88 40 25 77 98 122 105`.

La Native exekuto: exit 0; 1,326.99 s CPU; 22:07.11 wall; maximum RSS 26,864 KiB. La CHOOSE.RANK shard: 39 kazui, 156 kontroli, exit 0; 112.88 s CPU; 1:52.99 wall; maximum RSS 22,388 KiB. UCBLogo 6.2.5, SHA `a0215433f07384e4c42fe247525867f11e6f32f7`.

Adjudikala artifakto `16101476521`: SHA-256 `51ec9605967a5e785cf07505d351d99a06f45147f7a781f8923182603b4d43af`; ZIP-CRC PASS; interna manifesto 23/23 PASS.

La source- e kandidata blob-i konkordas kun la nuna brancho:
- `qa/logo_month_geometry_candidate_v2.logo`: `99e8c1477500d997ab3f8885c54f699b96d04ac8`
- `qa/logo_month_geometry_ask_candidate.logo`: `312eb2b863e9fb5b7ee38174c3bbcd888858b775`
- `qa/logo_month_geometry_ask_driver.logo`: `13ea673b50d200f5313e1ceadaf946a13c65992d`
- `qa/logo_month_geometry_ask_gate.js`: `7934a4adbd0dba020fbc125b74432e689852b2c0`
- `qa/logo_choose_rank_candidate.logo`: `b7d64f4ae8cc6a287f6bdb6b9fe9ac9a0d1fbed7`
- `qa/logo_choose_wide_limb_candidate_v3.logo`: `34a952db7f3bb70a8258f37aee5bf97fc82a575e`
- `qa/logo_real_sauce_candidate.logo`: `d00b7507f3d36d56bde6e22209dfb3ee1688a874`

La month-geometry subpordego esas aceptita; to ne aceptas weaving ASK(4,32) od la kompleta Appendix-A dato.

## Kontrolo di signo

Run: `46200641982`, QA HEAD `d2af703ae0944c59e1d1a6b2000c7718307df45c`. Ambi Native jobi finishez SUCCESS:
- direction -1: 10/10 kontroli, gap 503, exit 0.
- direction +1: 10/10 kontroli, gap 345, exit 0.
- UCBLogo 6.2.5; candidate `qa/logo_gate_year_candidate.logo` blob `8436275f5cb80e76d13b95c71b686d62e5ae0be7`, identa en la nuna QA brancho.

Artifakti:
- `15286061875`: SHA-256 `bf81e89af80030adb160452132df193560cbbd1aecf8fcd569ef6ed7a6576b8a`; ZIP-CRC PASS; manifesto 5/5 PASS.
- `15286020686`: SHA-256 `068ecc7d782d34bfc161852c7c6142684b4cf04a641807195b9ac93ad3e8b298`; ZIP-CRC PASS; manifesto 5/5 PASS.

Ca aceptas nur la signo-gap kontrolon por ±1. La plena tabelo-cover por Year-5000 (calc ±5778), la adjacenta-yara promenado e la plena Native validigo restas ne-acceptita.
