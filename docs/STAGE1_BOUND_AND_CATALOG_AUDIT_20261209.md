# Stage1: killiliussat aamma oqaatsit pillugit misissuinermut uppernarsaatit (2026-12-09)

## 1. HEAD aamma misilitsissutit

Branch: `SystemVerilog+Kalaallisut`.

HEAD `0308d187f99c99a49bbfa88d334660f9648be9d4`. Commit `92b7959ec562f69a6bb6b5e93773f1f7b6a6459d` QA-mut taamaallaat `tests/tb_pcal_date_engine_domain_guards.cpp` ilannguppaa. Commit `0308d187f99c99a49bbfa88d334660f9648be9d4` workflow-ip branch-pattern-ia aaqqippaa. Production RTL allanngortinneqanngilaq.

Run `48254552962`, job `148132935765`: SUCCESS. Artifact `16260161925`, 10,829 bytes, SHA256 `6caafff0fefa2401debc591eab28f6a3c2580a7e818d01fd6ee2b4380ac06744`; ZIP CRC tamarmi PASS; `checked-head.txt` HEAD-imut naapertuuppoq; source-sha256.txt-imi source file-it 13 hash-eqarput.

Verilator 5.020 aamma clang 18.1.3 atorneqartut. Compile 29.22 s, peak RSS 433,332 KiB; test 0.05 s, peak RSS 67,384 KiB.

Input-ip killiliussaa qaangerlugu itigartitsineq sisamanik misilinneqarpoq:
- `creation_day = F-50001`: itigartitsineq, memory write/read 0/0.
- `creation_day = F+50001`: itigartitsineq, memory write/read 0/0.
- `target_day = F-50001`: itigartitsineq, memory write/read 0/0.
- `target_day = F+50001`: itigartitsineq, memory write/read 0/0.

Misilitsissutit sisamat tamarmik `error=1`, `done=0`, `date_valid=0`, `req_ready=0` aamma output-field-it tallimat tamarmik zero-tut uppernarsarpaat. Memory-mut allannermik atuinermilluunniit side effect-imik pisoqanngilaq. Tamanna killiliussap avataani itigartitsinermut uppernarsaat taamaallaat; killiliussap iluaniitillugu endpoint-it akuersaarneqarnissaat uppernarsarneqanngilaq.

Run `48175138697` aamma HEAD `34a318708ffef8f929c03f84733eb30723ea976c`-mi cases #11–14 SUCCESS. Artifact-it sisamat SHA256 upload-digest-imut naapertuupput, ZIP CRC tamarmi PASS, checked HEAD eqqortoq. Tuple-t:
- #11: year 4999, cutlet 15/433, month 32/121; 71,836 H-record write, 8,440 read; 486.52 s; peak RSS 620,056 KiB.
- #12: year 5000, cutlet 15/1, month 18/1; 101,594 write, 0 read; 845.53 s; peak RSS 618,984 KiB.
- #13: year 5000, cutlet 13/218, month 26/105; 101,594 write, 8,740 read; 706.84 s; peak RSS 620,212 KiB.
- #14: year 5001, cutlet 9/1, month 41/1; 129,785 write, 0 read; 651.17 s; peak RSS 618,156 KiB.

Cases #11–14 uteqqinneqanngillat. AC.1, H45, H11, join25007 aamma linked20763 aamma uteqqinneqanngillat.

## 2. Production RTL-ip killiliussai

`pcal_date_engine.sv`-mi production output-it tallimat tamarmik piupput: `year_number`, `cutlet_canonical_index`, `day_in_cutlet`, `month_canonical_index`, `day_in_month`. `date_valid` aatsaat `done`-imut naapertuuppoq.

Killiliussaq pingaarneq `pcal_year_engine.sv`-miippoq:
`F = -15055671`; `creation_day` aamma `target_day` tamarmik `F-50000` aamma `F+50000` akornanniissapput. Tassa `[-15105671, -15005671]`. Taakku avataani `fail()` atorneqartarpoq.

Gate-engine-ip `CAP=1400`-aa aamma `MAXLEN=5778`-aa killiliussamut naleqqupput. `pcal_gate_engine.sv`-mi gap `41 + rank`-iuvoq; rank 1–922, taamaattumik gap 42–963 ullut. Killiliussap iluani `lower/upper`-ip F-imut ungasinnerpaaffia 50,000 + 5,778 = 55,778 ullut. `42 × 1328 = 55,776`; `42 × 1329 = 55,818`. Taamaattumik minnerpaamik gap atorlugu 1,329 gate-step pisariaqarput; CAP 1,400-imi 71 step sinnerupput. Tamanna ±50,000-domain-imut gate-cache-p kisitsisitigut naammassinnaaneranut uppernarsaat, domain-ip tamarmiusup akuersaarneqarnissaanut uppernarsaataanngilaq.

Killiliussat allat:
- Year: `MAXLEN=5778`; gate-index-it akornanni 6–137.
- Cutlet: 6–17 cutlet; ukioq 252–5,778 ullut.
- Month: 3–47 month; tamarmik 4–123 ullut; DP limit `2^325`.
- H-root: `W=32768`, `C=896`; root-ip bit-count killiliussaa 32,095.
- H-table: annerpaamik 137,660 record; record ataatsip 4,096 bytes; base address 4-KiB-aligned aamma address-overflow misissorneqartarpoq.
- Choice: 253 base-`M` digit; width 32,768 bit.
- Lex: `WIDTH=32768`, `CWIDTH=896`, `DAYS=5778`, `MAX_CHOOSEN=122`.

Najoqqutassami `README.md`-p `main`-branch-iani allassimavoq ordered pair `(c,t)` tamarmik immikkut inerneq ataasiinnaq pissarsiarisassagaat; ±50,000 killiliussaq tassani nassuiarneqanngilaq. Taamaattumik production RTL maannakkut output-field-it tallimat naatsorsorsinnaavai taamaallaat killiliussaq taanna iluani. Najoqqutassamut tamarmut naammassinninnera suli uppernarsarneqanngilaq. `year_number` aamma 32-bit signed-iuvoq.

Killiliussap iluani endpoint-it akuersaarneqarnissaat suli misilinneqanngilaq. Killiliussap avataani c aamma t tamarmik immikkut qaangerneri QA-test-imi sisamatigut uppernarsarneqarput. Killiliussap iluani endpoint-it aamma year-engine-ip CAP-ip killiliussap tamakkerlugu naammassinerat immikkut misilittariaqarput.

## 3. Catalog aamma Ordbogit

`catalog/catalog_review_queue.csv`-mi 64 row piupput: cutlet 17 aamma month 47. `NORMATIVE_NAME_WITNESS.csv`-mut canonical key-it 64/64 tulleriinnerat naapertuuppoq. Queue-mi candidate-it 8; inissaq 56 suli imaqanngilaq. Status 64/64 `PENDING`; `APPROVED` 0; reviewer aamma decision field-it tamarmik suli imaqanngillat.

`STAGE1_CONSOLIDATED_REVIEW_WORKSHEET_20261205.md`-mi key-it 64/64 tulleriinnerat aamma naapertuuppoq. Candidate-string-it 50-t tamarmik NFC-upput aamma immikkuullarissuullutik: lexical 41, proper name 7, invented name 2. Inissat 14 suli amigaataapput: lexical 12 aamma fraction 2. `month:12` (`tipigissaat`) aamma `month:43` (`ilupaassiassaq`) review-only-upput; approved candidate-inngillat. T0-import-it 9-t suli provisional-upput.

Ordbogit/DAKA 2018-mi indexed evidence-p misissornerani:
- `arsat`: ash/ashes, plural noun. Singular/mass-form aamma target sense suli uppernarsarneqanngillat.
- `pujoq`: `pujoq alikkarpoq`-imut indexed example fog-lifting-imik nassuiaavoq. Smoke/fog polysemy aamma meteorological sense suli misissorneqassapput.
- `qulleq`: noun gloss lamp. Generic lamp aamma traditional oil lamp immikkoortinneqarnerat suli aalajangerneqanngilaq.
- `aqerloq`: DAKA-mi lead aamma tin. `aqerloq manngertoq` secondary-source compound-iuvoq; official term-bank approval-eqanngilaq. `aqerloq` kisimi tin-imut atorneqassanngilaq.

DAKA-mi `https://daka.gl/2018-kal-eng/` search interface takuneqarsinnaavoq, kisianni query-string-imik aamma form-imik atuisinnaaneq uani uppernarsarneqarsinnaanngilaq; term-level result-it nutaat pissarsiarineqanngillat. Tamanna retrieval-failure-uvoq, zero-result-imik uppernarsaataanngilaq. Kandidatit arlaannaalluunniit status-imik allanngortinneqanngilaq. 64/64 `PENDING`-imiiginnarput; catalog freeze imaluunniit external enquiry pinngilaq.

## 4. Stage1-ip killiffia

Stage1 suli `OPEN/NOT_ACCEPTED`. Production RTL-imi killiliussaq pillugu najoqqutassap domain-ia suli aaqqinneqanngilaq. Catalog-imi 64-it tamarmik suli qualified review pisariaqartippaat. Matrix-imut imaluunniit production RTL-imut allanngortitsisoqanngilaq; QA-test aamma audit una kisimik ilanngunneqarput.

H45, H11, join25007 aamma linked20763 uppernarsaatit atuuttut attatiinnarneqarput; uteqqinneqanngillat. Manual dispatch, catalog freeze, external enquiry, ASIC, Stage2, main, merge imaluunniit release akuersissutigineqanngilaq.
