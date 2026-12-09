# Adjudiko di antecedante QA-subpordegi

Projekto: PC-BRANCH-LOGO-IDO (Logo+Ido)  
Dato: 2026-12-09  
Skopo: nur reutilizo di kompleta, verificita pruvi; nula Native-relancho.

## Cutlet partition

Run: `46175653941`  
QA brancho: `qa/logo-ido-stage2-cutlet-partition-20261128`  
HEAD: `2222f8a709deb5f3699a68575fc02021c849b938`

Ambi Native jobs finesis `completed/success`:
- small-exhaustive: 204 domeni, 1,024 partitioni, 4,528 Native kontroli; 21 invalid-input kontroli.
- large-boundary: 20 domeni, 84 partitioni, 376 Native kontroli.
- Host-oraklo: 650 domeni, 4,095 kompozicioni, 66 vakua domeni, 24,576 lexikografiala index/inverse kontroli; `CP_HOST_ORACLE=PASS`.

Artifakti:
- `15275487519`, SHA-256 `ad847ae1e1d75979361a9886b2fcac75230c6615ea756b9ed87b5b1795a90457`; ZIP-CRC PASS; interna file-hashi 3/3 PASS.
- `15275508254`, SHA-256 `d3e96b0271afd7d5251396a2d49c8656ab8e92176d302e486dbed13c77068df8`; ZIP-CRC PASS; interna file-hashi 3/3 PASS.

La kandidata blob `qa/logo_cutlet_partition_candidate.logo` esas identa en la nuna QA brancho: `a5397270fdba58b364b5ff37bd07168662f17e4e`. Ca subpordego ne aceptas la aparta ASK(2,21) integration wrapper.

## Production quintet e E2E differential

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

## Final-date names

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
