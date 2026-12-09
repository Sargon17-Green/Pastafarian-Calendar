# Stage1: killiliussat aamma oqaatsit pillugit misissuinermut uppernarsaatit (2026-12-09)

## 1. HEAD aamma misilitsissutit

Immikkoortoq: `SystemVerilog+Kalaallisut`.

Run `48254552962`-ip checked HEAD-ia `0308d187f99c99a49bbfa88d334660f9648be9d4`-uvoq. Commit `92b7959ec562f69a6bb6b5e93773f1f7b6a6459d` QA-mut taamaallaat `tests/tb_pcal_date_engine_domain_guards.cpp` ilannguppaa; commit `0308d187f99c99a49bbfa88d334660f9648be9d4` workflow-ip immikkoortup ilisarnaataa aaqqippaa. Production RTL allanngortinneqanngilaq.

Run `48254552962`, job `148132935765`: SUCCESS. Artifact `16260161925`, 10,829 bytes, SHA256 `6caafff0fefa2401debc591eab28f6a3c2580a7e818d01fd6ee2b4380ac06744`; ZIP CRC tamarmi PASS; `checked-head.txt` HEAD-imut naapertuuppoq; `source-sha256.txt`-imi source-file-it 13 hash-eqarput.

Verilator 5.020 aamma clang 18.1.3 atorneqartut. Compile 29.22 s, RSS-ip annerpaaffia 433,332 KiB; misilitsissut 0.05 s, RSS-ip annerpaaffia 67,384 KiB.

Input-ip killiliussaa qaangerlugu itigartitsineq sisamanik misilinneqarpoq:
- `creation_day = F-50001`: itigartitsineq, memory-mut allatat/atuinerit 0/0.
- `creation_day = F+50001`: itigartitsineq, memory-mut allatat/atuinerit 0/0.
- `target_day = F-50001`: itigartitsineq, memory-mut allatat/atuinerit 0/0.
- `target_day = F+50001`: itigartitsineq, memory-mut allatat/atuinerit 0/0.

Misilitsissutit sisamat tamarmik `error=1`, `done=0`, `date_valid=0`, `req_ready=0` aamma output-field-it tallimat tamarmik zero-tut uppernarsarpaat. Memory-mut allannermik atuinermilluunniit sunniuteqartoqanngilaq. Tamanna killiliussap avataani itigartitsinermut uppernarsaat taamaallaat; killiliussap iluani endpoint-it akuersaarneqarnissaat uppernarsarneqanngilaq.

Run `48175138697` aamma HEAD `34a318708ffef8f929c03f84733eb30723ea976c`-mi cases #11–14 SUCCESS. Artifact-it sisamat SHA256 upload-digest-imut naapertuupput, ZIP CRC tamarmi PASS, checked HEAD eqqortoq. Misilitsissutit:
- #11: year 4999, cutlet 15/433, month 32/121; 71,836 H-record allanneqarput, 8,440 atuarlugit; 486.52 s; RSS-ip annerpaaffia 620,056 KiB.
- #12: year 5000, cutlet 15/1, month 18/1; 101,594 allanneqarput, 0 atuarlugu; 845.53 s; RSS-ip annerpaaffia 618,984 KiB.
- #13: year 5000, cutlet 13/218, month 26/105; 101,594 allanneqarput, 8,740 atuarlugit; 706.84 s; RSS-ip annerpaaffia 620,212 KiB.
- #14: year 5001, cutlet 9/1, month 41/1; 129,785 allanneqarput, 0 atuarlugu; 651.17 s; RSS-ip annerpaaffia 618,156 KiB.

Cases #11–14 uteqqinneqanngillat. AC.1, H45, H11, join25007 aamma linked20763 aamma uteqqinneqanngillat.

## 2. Production RTL-ip killiliussai

`pcal_date_engine.sv`-mi production output-it tallimat tamarmik piupput: `year_number`, `cutlet_canonical_index`, `day_in_cutlet`, `month_canonical_index`, `day_in_month`. `date_valid` aatsaat `done`-imut naapertuuppoq.

Killiliussaq pingaarneq `pcal_year_engine.sv`-miippoq:
`F = -15055671`; `creation_day` aamma `target_day` tamarmik `F-50000` aamma `F+50000` akornanniissapput. Tassa `[-15105671, -15005671]`. Taakku avataani `fail()` atorneqartarpoq.

Gate-engine-ip `CAP=1400`-aa aamma `MAXLEN=5778`-aa killiliussamut naleqqupput. `pcal_gate_engine.sv`-mi gap `41 + rank`-iuvoq; rank 1–922, taamaattumik gap 42–963 ullut. Killiliussap iluani `lower/upper`-ip F-imut ungasinnerpaaffia 50,000 + 5,778 = 55,778 ullut. `42 × 1328 = 55,776`; `42 × 1329 = 55,818`. Taamaattumik gap-ip minnerpaaffia atorlugu 1,329 gate-step pisariaqarput; CAP 1,400-imi 71 step sinnerupput. Tamanna ±50,000-domain-imut gate-cache-p kisitsisitigut naammassinnaaneranut uppernarsaat, domain-ip tamarmiusup akuersaarneqarnissaanut uppernarsaataanngilaq.

Killiliussat allat:
- Year: `MAXLEN=5778`; gate-index-it akornanni 6–137.
- Cutlet: 6–17 cutlet; ukioq 252–5,778 ullut.
- Month: 3–47 month; tamarmik 4–123 ullut; DP killiliussaq `2^325`.
- H-root: `W=32768`, `C=896`; root-ip bit-count killiliussaa 32,095.
- H-table: annerpaamik 137,660 record; record ataatsip 4,096 bytes; base address 4-KiB-aligned aamma address-overflow misissorneqartarpoq.
- Choice: 253 base-`M` digit; width 32,768 bit.
- Lex: `WIDTH=32768`, `CWIDTH=896`, `DAYS=5778`, `MAX_CHOOSEN=122`.

Najoqqutassami `README.md`-p `main`-branch-iani allassimavoq ordered pair `(c,t)` tamarmik immikkut inerneq ataasiinnaq pissarsiarisassagaat; ±50,000 killiliussaq tassani nassuiarneqanngilaq. Taamaattumik production RTL maannakkut output-field-it tallimat naatsorsorsinnaavai taamaallaat killiliussaq taanna iluani. Najoqqutassamut tamarmut naammassinninnera suli uppernarsarneqanngilaq. `year_number` aamma 32-bit signed-iuvoq.

Killiliussap iluani endpoint-it akuersaarneqarnissaat suli misilinneqanngilaq. Killiliussap avataani c aamma t tamarmik immikkut qaangerneri QA-misilitsissutini sisamatigut uppernarsarneqarput. Killiliussap iluani endpoint-it aamma year-engine-ip CAP-ip killiliussap tamakkerlugu naammassinerat immikkut misilittariaqarput.

## 3. Catalog aamma Ordbogit

`catalog/catalog_review_queue.csv`-mi 64 row piupput: cutlet 17 aamma month 47. `NORMATIVE_NAME_WITNESS.csv`-mut canonical key-it 64/64 tulleriinnerat naapertuuppoq. Queue-mi siunnersuutit 8; inissat 56 suli imaqanngillat. Status 64/64 `PENDING`; `APPROVED` 0; `reviewer` aamma `decision` field-it tamarmik suli imaqanngillat.

`STAGE1_CONSOLIDATED_REVIEW_WORKSHEET_20261205.md`-mi key-it 64/64 tulleriinnerat aamma naapertuuppoq. Oqaasertat siunnersuutigineqartut 50-t tamarmik NFC-upput aamma immikkuullarissuullutik: `lexical` 41, `proper name` 7, `invented name` 2. Inissat 14 suli amigaataapput: `lexical` 12 aamma `fraction` 2. `month:12` (`tipigissaat`) aamma `month:43` (`ilupaassiassaq`) misissugassatut taamaallaat siunnersuutaapput; akuerisaanngillat. T0-import-it 9-t suli inaarutaasumik akuersissutigineqanngillat.

Ordbogit/DAKA-mi indekserneqarsimasuni paasissutissat misissorneqarneranni:
- `arsat`: qasseersiutitut allassimavoq; kisimiittoq imaluunniit ataatsimoortumik isuma suli uppernarsarneqanngilaq.
- `pujoq`: `pujoq alikkarpoq`-imik atuisoqarpoq, pujoq annikilliartorneranik nassuiaasumik. Pujoq aamma pujup assigiinngitsumik isumaqarsinnaanerat suli misissorneqassaaq.
- `qulleq`: qullermik nalinginnaasumik imaluunniit uuliamik qullermik isumaqarsinnaanera suli erseqqissarneqanngilaq.
- `aqerloq`: DAKA-mi lead aamma tin isumaqarsinnaasutut allassimavoq. `aqerloq manngertoq` allamik oqaatsinik paasissutissanik katersat aallaavigalugit compound-iuvoq; official term-bank-imi akuersissutigineqanngilaq. `aqerloq` kisimi tin-imut atorneqassanngilaq.

DAKA-mi `https://daka.gl/2018-kal-eng/` ujarlertarfik takuneqarsinnaavoq, kisianni query-string-imik aamma immersugassamik atuisinnaaneq uani uppernarsarneqarsinnaanngilaq; oqaasip ataasiakkaap inernera nutaaq pissarsiarineqanngilaq. Tamanna paasissutissanik aallersinnaannginneruvoq, inerneqannginneranik uppernarsaataanngilaq. Siunnersuutit arlaannaalluunniit status-imik allanngortinneqanngilaq. 64/64 `PENDING`-imiiginnarput; catalog freeze imaluunniit avataanit paasiniaaneq pinngilaq.

## 4. Acceptance matrix-ip killiffia

`docs/STAGE01_ACCEPTANCE_MATRIX.md`-mi gate-it 1.2–1.5 suli `WRITTEN_NOT_SIMULATED`, 1.8 `NOT_STARTED`, 1.9 `NO_RUN_RECORDED`-itut allassimapput. Taakku ullumikkut uppernarsaatinik nutaanik ersersitsinngillat: Native run `39773684223`, production component-run-it `47560092707` (Sauce 12/12), `47564019176` (Choice 22/22), `47574676674` (Gate 31/31), `47698669877` (Year 23/23), `47706348273` (Cutlet 21/21), kiisalu production date-engine run-it `48175138697` aamma domain-guard run `48254552962` uppernarsaatitut piupput. Taamaattumik matrix-ip status-it pisoqaanerupput. Matrix-ip status-i allanngortinneqanngilaq; uppernarsaatit immikkoortumi uani nalunaarsorneqarput. 1.6/1.7 catalog-imi akuersissutit aamma freeze amigaataapput; 1.10 suli `OPEN/NOT_ACCEPTED`.

## 5. Stage1-ip killiffia

Stage1 suli `OPEN/NOT_ACCEPTED`. Production RTL-imi killiliussaq pillugu najoqqutassap domain-ia suli aaqqinneqanngilaq. Catalog-imi 64-it tamarmik suli kalaallisut oqaatsinik immikkut ilisimasalimmik attuumassuteqanngitsumik misissorneqartariaqarput. Matrix-imut imaluunniit production RTL-imut allanngortitsisoqanngilaq; QA-misilitsissut aamma audit una kisimik ilanngunneqarput.

H45, H11, join25007 aamma linked20763 uppernarsaatit atuuttut attatiinnarneqarput; uteqqinneqanngillat. Manual dispatch, catalog freeze, avataanit paasiniaaneq, ASIC, Stage2, main, merge imaluunniit release akuersissutigineqanngilaq.
