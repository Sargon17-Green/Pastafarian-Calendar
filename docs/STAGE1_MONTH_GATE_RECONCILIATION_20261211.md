# Qaammatit misilitsinnerisa uppernarsaatinik misissornerat — 2026-12-11

## HEAD aamma misissuinermi killiliussat

Suliap immikkoortuata branch-i maanna HEAD-ia tassaavoq `78d2139518c461c2ce270ac9010ebc07d1818860` (`SystemVerilog+Kalaallisut`). Misissuinermi CI-run-it ataasiakkaat exact `checked-head.txt`-imut, artifact-ip SHA-256-imut, ZIP-imik misiliinermut, log-imut aamma marker-inut sanilliunneqarput.

## Production Month — siusinnerusukkut RTL

### Run 47709189220

- Commit: `6bf3bbc979c48b872b873111a8e8b55f2f496f73`
- Job: `month`, naammassivoq `success`.
- Artifact: `16012238418`, 2,099 bytes.
- SHA-256: `35de35b1f4ec4d7238be35c157b984f8c959676f94bd065586a2b77b5c841112`.
- `checked-head.txt` commit-imut naapertuuppoq; Icarus Verilog 12.0.
- Compile: exit 0, 0.03 s, RSS 24,920 KiB.
- Simulation: exit 0, 38.02 s, RSS 43,916 KiB.
- `PRODUCTION_MONTH_CASE_PASS` 21/21, ID-it 1–21 tulleriinnerat eqqortoq; final marker ataasiinnaq: `PRODUCTION_MONTH_PASS cases=21 reset_abort=1`.
- ZIP-imik misissuineq naammassivoq; ajoqutitaqanngilaq.

### Run 47913521064 — array-update aaqqiissut

- Commit: `cacff781b5102593b26c1d9d4944973718d2acd2`.
- Job: `month`, naammassivoq `success`.
- Artifact: `16100813536`, 2,106 bytes.
- SHA-256: `a894c6bee928d525e0ae41504ed7f8c12770cb4e1b3ac2bdf4ab5ae431fb421c`; upload digest-imut naapertuuppoq.
- `checked-head.txt` exact commit-imut naapertuuppoq; Icarus Verilog 12.0.
- Compile: exit 0, 0.03 s, RSS 24,968 KiB.
- Simulation: exit 0, 37.73 s, RSS 43,556 KiB.
- Case marker-it 21/21, ID-it 1–21 tulleriinnerat eqqortoq; final marker ataasiinnaq aamma `reset_abort=1`.
- ZIP-imik misissuineq naammassivoq; ajoqutitaqanngilaq.

Run 47913521064-p Month RTL-imi `avail`-array-mut initialization aamma shift-it nonblocking-assignment-imit blocking-assignment-imut allanngortippai. Month RTL aamma testbench maanna HEAD-imi suli allanngorsimanngillat. Kisianni `rtl/pcal_cutlet_engine.sv` commit 479135-ip kingorna allanngortinneqarpoq: `avail`-array-mut initialization aamma shift aamma blocking-assignment-inngortinneqarput. Month workflow-p path-filter-iani taanna dependency ilanngunneqanngilaq. Taamaattumik legacy Month gate-p 479135-ip kingorna current dependency-tree-mut nutaamik ingerlanneqarsimanera uppernarsarneqanngilaq. Run 479135 taamaalilluni exact tested source-imut uppernarsaatitut atuuppoq, kisiannili current legacy dependency-tree-mut tamakkiisumik uppernarsaataanngilaq.

## Wide Month — maanna suli atorneqartoq immikkoortoq

- Run: `48410660446`, workflow `stage1-wide-month.yml`.
- Misilinneqartoq HEAD: `69dbce8b1fd053cd5f0fcb952248775a19884892`.
- Job: `Qaammatit annertusisat`, `success`.
- Artifact: `16338098246`, 2,632 bytes.
- SHA-256: `a02ef33ff2b6533661a34ef2e4b27b41823bf0d8a789a22f71cb86a0a3f77ce7`; upload digest-imut naapertuuppoq.
- ZIP-imi file-it tallimat; CRC-mik misissuineq tamakkiisumik PASS.
- `checked-head.txt` exact HEAD-imut naapertuuppoq; Icarus Verilog 12.0.
- Compile: exit 0, 0.03 s, RSS 22,932 KiB.
- Simulation: exit 0, 60.46 s, RSS 43,340 KiB.
- `WIDE_MONTH_CASE_PASS` 23/23, ID-it 1–23 tulleriinnerat eqqortoq; final marker ataasiinnaq: `WIDE_MONTH_PASS cases=23 reset_abort=1`.
- Artifact-imi source-hash-manifest ilanngunneqarpoq.

Maanna HEAD `78d2139518c461c2ce270ac9010ebc07d1818860` Wide Month run-ip HEAD-ianit commit-it qulingiluat siuarsimaneruvoq. Commit-inik sanilliussinermi Wide Month RTL, taassuma dependencies-i aamma `tests/tb_month_wide.sv` allanngortinneqarsimanngillat. Taamaattumik 23/23 Wide Month evidence maanna HEAD-imi suli atuuppoq, immikkoortup nammineq killiliussaani.

## Killiliussat

- Legacy Month run 479135 exact source-imut PASS; current `pcal_cutlet_engine.sv` dependency allanngoreernerata kingorna legacy gate nutaamik uppernarsarneqanngilaq.
- Wide Month 23/23 PASS maanna HEAD-imut suli atuuppoq, relevant RTL/testbench allanngorsimanngimmata.
- Wide Month component-test kisimi Stage1-ip field-it tallimat ataatsimoorlutik naatsorsorneqartarnerannik uppernarsaataanngilaq.
- Stage1 suli `OPEN/NOT_ACCEPTED`; production-ikkut akuersissuteqartoqanngilaq.
- H45, H11, join25007 aamma linked20763 uteqqinneqanngillat. Manual dispatch, ASIC, Stage2, main, merge aamma release ingerlanneqarputanngilaq.


## HEAD-ip kingusinnerusukkut misissorneqarnera — 2026-12-11

Misissuinermi HEAD 78d2139518c461c2ce270ac9010ebc07d1818860-miit branch-ip HEAD 3d98b4393f198e983f1d7d608c8f5c593151056e-mut allannguutit misissorneqarput. Git compare naapertorlugu commits pingasut ilanngunneqarput; taakku tamarmik documentation-only: month gate reconciliation, semantic audit aamma 64-inik ataasiakkaarlugit review memo. RTL, testbench imaluunniit workflow dependency allanngortinneqanngilaq. Taamaattumik Wide Month run 48410660446-imi 23/23 PASS maanna HEAD-imut suli atuuppoq, component gate-ip killiliussaaniinnaq.

Wide Month workflow-p trigger paths-ii aamma compile source list-i misissorneqarput: rtl/pcal_sauce_engine_wide.sv, rtl/pcal_choice_engine.sv, rtl/pcal_gate_cursor_wide.sv, rtl/pcal_year_engine_wide.sv, rtl/pcal_cutlet_engine_wide.sv, rtl/pcal_month_engine_wide.sv aamma tests/tb_month_wide.sv. Taakku current HEAD-imi allanngunngillat. Run 48410660446 SUCCESS, checked HEAD 69dbce8b1fd053cd5f0fcb952248775a19884892; artifact stage1-wide-month-evidence suli available.

Legacy Production Month workflow-p paths list-iani rtl/pcal_cutlet_engine.sv ilanngunneqanngilaq, kisianni compile command-imi ilanngunneqarpoq. Current file blob e9050d00f5e979fddabead76d2cb217763968129; run 47913521064-imi tested blob 604c59dd8830e46c9bda20347bb60ef3e76a7843. Taamaattumik dependency taanna allanngorsimagaluartoq workflow trigger-ernagu, run 47913521064 current legacy Month dependency tree uppernarsanngilaq. Legacy Month gate suli NOT_VERIFIED.

Fields tallimat tamarmik ataatsikkut c,t-mit naatsorsorneqartarnerat suli Native production evidence-ikkut uppernarsarneqanngilaq. Stage1 OPEN/NOT_ACCEPTED; production acceptance, ASIC, Stage2, main, merge aamma release pinngillat. H45/H11/join25007/linked20763 uteqqinneqanngillat. Addendum una documentation-only-uvoq.

## 2026-12-12 — Qaammatit naatsorsornerat maanna atorneqartunik misilerneqarpoq

Siusinnerusukkut 47913521064-imi misilinneqartunut sanilliullugu `pcal_cutlet_engine.sv` allanngorsimavoq. [b62837c5](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/b62837c5d168cbaf9bcd70423eb83e48f2387222) qaammatit misilinneqartarnerannut taamaallaat tunngavoq. Icarus-ip atuagai arfineq-marluk tamarmik allanngoraangata misiliineq aallartinneqartarpoq. HEAD, filit SHA-256-it aamma inernerit tulleriinnerat misissorneqartarput. RTL aamma misiliinermi naatsorsuutigisat allanngortinneqanngillat.

[Misiliineq 48987602241](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987602241), suliassaq 150674579871, iluatsippoq. ZIP 16622436518 (2578 byte) SHA-256 `4254a64d4030dd80d35afc4db59ac2b69602bf35a46fb1714a44e984e094c921` nassiunneqartumut naapertuuppoq. CRC 5/5, HEAD eqqortoq, SHA-256 7/7. `source-sha256.txt` SHA-256 `ad7ca0367edc6cba187fddafb5270575f7a1db069ea8f4a3d9c7945cf80eff8e`. Cutlet blob `e9050d00f5e979fddabead76d2cb217763968129`.

Icarus 12.0-p katiterinera 0.05 s (24804 KiB), misiliineq 55.05 s (43580 KiB), tamarmik 0-mik naammassipput. Misiliinerit 1–21 tulleriillutik tamarmik ataasiarlutik takkupput. `PRODUCTION_MONTH_PASS cases=21 reset_abort=1` ataasiarluni takkuppoq. Nalinginnaasut 18-it iluanni qaammatit takissusii aqqisalu normui 785-it, killiliussanik qaangiinerit marluk, unitsitsinerullu kingorna uteqqinneq ataaseq misilinneqarput. Qaammatit aamma ukiup immikkoortuisa paasissutissaat immikkoorlugit kisinneqarput. Ukioq ammarnerata aqaguani aallartippoq matuneranilu naalluni, tassa `op < t <= cl`. Siullermik nammineerluni sanilliussinermi killinga illuatungilerneqarsimavoq. §S malillugu iluarsereernerani 18/18 aamma 785/785 naapertuupput. Nalunaarutinik misissuut misilitsinerup siulliup allagaannik akuersivoq, allanngortitat arfinillit itigartippai.

### Inernerit tallimat pillugit siusinnerusukkut nalunaarutip iluarsineqarnera

[Misiliineq 48410657089](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48410657089) `69dbce8b1fd053cd5f0fcb952248775a19884892`-mi ingerlanneqarpoq. ZIP-it 16338631195, 16337586932, 16337552707 aamma 16339211839 misiliineq uteqqinnagu misissorneqarput. SHA-256 4/4, CRC 32/32, HEAD 4/4, aallaaviit 14/14 b62837c5-mut naapertuupput. Allattorsimaffiup SHA-256-ia `d0c521a6337579ceff00e3695cbc62ecd895d23072a687e66495f6a7a660f247`. Inernerit tallimat ataatsikkut ukiup killingini misilinneqarsimapput, 20/20 eqqortuullutik.

| Misiliineq | Ukioq | Immikkoortup normua | Ullua | Qaammatip normua | Ullua |
|---|---:|---:|---:|---:|---:|
| 11 | 4999 | 15 | 433 | 32 | 121 |
| 12 | 5000 | 15 | 1 | 18 | 1 |
| 13 | 5000 | 13 | 218 | 26 | 105 |
| 14 | 5001 | 9 | 1 | 41 | 1 |

### Killiliussat

`pcal_year_engine_wide.sv`-imi c = F ± 50000 aamma t = F ± 55778, `pcal_cutlet_engine_wide.sv`-imi indeksit −1400…1400 suli atuupput. Signed64 tamarmi misilinneqanngilaq. Killiliussat piiaannassagaanni `pcal_gate_cursor_wide.sv`-imi ingerlaarneq naammassinnissamut suli aporfiussaaq. Aallaqqaataani F-imit aallarluni ingerlaarnermi ataatsimi ullut annerpaamik 963-it qaangerneqartarput. Taamaattumik c-mut 5778-inik qanilliniarluni minnerpaamik `ceil(max(0, abs(c−F)−5778)/963)`-riarluni ingerlaartariaqarpoq. c = 2^63−1-imut 9 577 748 740 259 425, c = −2^63-imut 9 577 748 740 228 157. Ingerlaarneq ataaseq nalunaaquttap nikinneranit ataatsimit sivikinnerusinnaanngilaq. Misiliinermi nikinnerit 1 500 000-it killiliunneqarput. Naatsorsuut taanna periutsimut matumunnga taamaallaat atuuppoq. Misiliinerit sivisuut aallartinneqanngillat. Inernerit tamaasa allanngortinnagit sukkanerusumik naatsorsuisinnaaneq suli uppernarsarneqanngilaq.

Stage1 `OPEN/NOT_ACCEPTED`. H45, H11, join25007 aamma linked20763 uteqqinneqanngillat.
