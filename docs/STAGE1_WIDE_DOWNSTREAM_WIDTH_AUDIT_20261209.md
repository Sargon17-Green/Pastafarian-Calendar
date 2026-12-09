# Stage1 — Wide Year → Cutlet → Month → Date (2026-12-09)

## Misilitsinerup siulliup inernera

Run 48368696125, HEAD 682bca75ce9d789d06ae2561d6b96080735d5e35.
Artifact 16316915834: 2537 bytes, SHA256 e84a2ed98cc55511abd19b3ad514dc76129ef1d8ece1372f98277f58a9845ec8, CRC 5/5.
Native 20/20 siulliit PASS; reset abort FATAL, case 21 NOT_RUN. Compile exit0, run exit1, 45.40s, RSS8776 KiB.
RTL-imi req_ready=reset_n && phase==IDLE; testbench reset_n=0-imi req_ready=1 piumasaraa.
Testbench kisimi allanngortinneqarpoq: reset_n=0-imi req_ready=0, reset_n=1 kingorna req_ready=1, done/error/outputs=0.
Commit 88fb66038040a24c634e368ff2170b61785030c6, run48390357696. Inernera suli uppernarsarneqanngilaq. RTL allanngortinneqanngilaq.

## Cutlet-imut paasissutissat

Gate cursor alla F-imit aallarteqqissanngilaq. Wide Year-ip toqqorsiviani ukiup toqqarneqartup gate-it pigineqarput:
- Label10: g[a..b] ascending; a,b toqqarneqartut.
- Label11: g[0..selected] ascending; anchor=opening.
- Label12: g[0..selected] descending; anchor=closing.
- Ukiup gate count G = closing_index-opening_index, 6..137. G+1 <=138.
- Paasissutissat nutaat: gate_count[7:0], gate_offsets_packed[1793:0] (138*13). Offset 0..5778; siulleq 0, kingullerpaaq closing_day-opening_day. Offset-it strictly increasing; 42..963 gap. Atorneqanngitsut zero. 69-bit absolute day arrays Cutlet-imut nuunneqarnissaat pisariaqanngilaq.
- PUBLISH_GEOMETRY state: year result aamma gate offset-it tamarmik ataatsikkut saqqummiunneqassapput; done=1 aatsaat naammassippat. Stale output/reset/backpressure immikkut misilitsinneqassapput. Label12-imi ascending order-imut utertitsineq pisariaqarpoq.
- Cutlet-imi c-opening aamma t-opening signed70 atorlugu naatsorsorneqassapput. c ukioq iluani gate-imut naapertuuppat boundary; t 1..5778 iluani uppernarsarneqassaaq, kingorna bounded integer. Gate absolute day-ip 64-bit-imut truncation-ia atorneqassanngilaq.

## Width audit

| File | Blob | Allannguut |
|---|---|---|
| rtl/pcal_cutlet_engine.sv | e9050d00f5e979fddabead76d2cb217763968129 | Year signed64, op/cl signed69, first/last index signed64; gate offsets, bounded counts; -1400..1400 guard peerneqassaaq; Sauce wide(c,op+1) |
| rtl/pcal_month_engine.sv | 25a08e202b7963a6e8ef077d90a60b577e4b6e65 | Year signed64, op/cl signed69, wide Cutlet/Sauce; span subtraction signed70 |
| rtl/pcal_month_h_table_pipeline.sv | 79fe92fa5a71f93582c9d99ee0703ae57569a2fd | Year signed64, op/cl signed69; external memory address 64-bit allanngortinneqassanngilaq |
| rtl/pcal_weave_rank_engine.sv | 370684375f484c38d41f09d174615245e591175b | calculation_day/first_day signed69; wide Sauce |
| rtl/pcal_date_engine.sv | 81099e9306e6af7c754bf0a353932e888654bdc8 | signed64 input c,t; signed64 year output, po/pc signed69, position/span signed70; wide pipeline/rank; memory interface unchanged |

H/lex-imut ullut absolutit pisariaqanngillat; interfaces aamma arithmetic immikkut misissorneqassapput. 64-bit memory address aamma signed64 day assigiinngitsuupput; global width replacement atorneqassanngilaq.

## Piffissaq aamma QA

Gate offsets nuunneratigut F-imit ingerlaarneq aappassaanik pinngitsoortinneqassaaq. Prefix sum/jump-ahead-imik uppernarsaat sulianngilaq. Choice count annikitsunut reduction sukkatsinneqarsinnaavoq, kisianni gate/year traversal asymptotic allanngunngilaq. Signed64 endpoint-inut piffissaq suli aaqqinneqanngilaq.
Wide Year Native PASS aatsaat uppernarsarneqareerpat gate offsets implementation + geometry QA. Pineqartut pilersaarutaapput, code-mi suli atuutilersinneqanngillat.
Stage1 OPEN/NOT_ACCEPTED. Catalog64 PENDING. Main, ASIC, Stage2, merge/release/freeze allanngortinneqanngillat.
