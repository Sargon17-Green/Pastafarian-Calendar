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
