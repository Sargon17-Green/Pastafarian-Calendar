# Stage 1 — transaktionit marluk reset-eqanngitsumik: uppernarsaatit 2026-12-10

## Oracle-ip nutaap paasissutissartai

Oracle-source: scripts/stage1_multivector_full_oracle.js, Git blob e228f43f2d33b9af59c5fb232281ca403455ca5c. Input-it marluullutik siornatigut AC.1 imaluunniit #11–14-mi atorneqarsimanngillat.

| Nr. | c | t | Ukioq | Cutlet | Ulloq | Qaammat | Ulloq | Ullut | Qaammatit | H-records | Root bits | Rank bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | -15047671 | -15052471 | 4999 | 5 | 134 | 10 | 67 | 3979 | 38 | 77160 | 20336 | 20333 |
| 2 | -15048671 | -15042671 | 5002 | 13 | 207 | 6 | 17 | 3438 | 40 | 66495 | 17356 | 17355 |

Nr. 1: opening -15054508, closing -15050529, target position 2037, month ordinal 29.  
Nr. 2: opening -15043278, closing -15039840, target position 607, month ordinal 25.

## Native-run

- Commit misilinneqartoq: 9c6b8b8fcf61eea72b953463ea43b3d198c854d0.
- Automatic push run 48509306333, attempt 1: SUCCESS.
- Job 149023149104: setup, compile, run aamma artifact upload tamarmik SUCCESS.
- Artifact 16386446015, 11982 bytes, SHA256 26093ccdd03ecd925fcc49ac7425a764ecc241baecdda310292b332652280542, ZIP CRC 8/8. checked-head.txt commit-imut naapertuuppoq.
- Verilator 5.020; clang 18.1.3.
- Compile: 26.70 s, peak RSS 432552 KiB, exit 0.
- Native simulation: 11:42.05, peak RSS 619924 KiB, CPU 99%, swap 0, exit 0.
- Testbench Git blob 52cbad093c530dfddcba8d20e13108b91757a288; artifact SHA256 bbeba555022946e5ac857fc39445d5d8abf3fc7ef238816053a142fcdb8d034c.

## Native-misissuinerup inerneri

| Nr. | Base | H writes | H reads | Responses | Write stalls | Read stalls | Cycles |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0x00100000 | 77160 | 4340 | 4340 | 21859 | 1018 | 333385 |
| 2 | 0x40000000 | 66495 | 1332 | 1332 | 18838 | 302 | 284103 |

Markerit pingasut ataasiakkaarlutik naammassipput:
- DATE_ENGINE_SEQUENCE_TRANSACTION_PASS id=1
- DATE_ENGINE_SEQUENCE_TRANSACTION_PASS id=2
- DATE_ENGINE_SEQUENCE_PASS transactions=2 reset_pulses=1 base_changes=1 stale_table=0 stale_response=0 stale_outputs=0

Uppernarsaatit:
1. Reset ataasiinnaq aallartinnermi atorneqartoq; transaction-it akornanni resetanngilaq.
2. Request siulleq naammassimmat req_ready uterpoq; request aappaat reset-eqanngitsumik tiguneqarpoq.
3. Request tiguneqareernerata kingorna c, t aamma base_addr allanngortinneqarput; DUT-ip tigusai kisiisa atorpai.
4. Output fields busy-p nalaani zero-upput; transaction-ip naanerani oracle-mut fields tallimat tamarmik naapertuupput.
5. H memory base 0x00100000-mit 0x40000000-mut allanngorpoq. Writes contiguous-upput, reads base nutaaq iluanniipput, record-it allanneqarsimanngitsut atuarneqanngillat.
6. Read responses 5772/5772 tiguneqarput; response utaqqisoqanngilaq. H-table reads 4340 + 1332.
7. Write/read backpressure misissorneqarpoq; transaction-ip naanerani handshake imaluunniit response utaqqisoqanngilaq.
8. Table, response imaluunniit output siornatigut transaction-imeersoq atorneqanngilaq.

## Killiliussat

Misilitsissut QA-only-uvoq; production RTL allanngortinneqanngilaq. H45, H11, join25007, linked20763, AC.1 imaluunniit #11–14 uteqqinneqanngillat. Testip iluani killiliussat F±50000, target F±55778 aamma gate index ±1400 atuupput; signed64 port domain tamarmiusoq imaluunniit worst-case runtime uppernarsarneqanngilaq.

Runtime step-imi timeout 2400 s atuuppoq. 3 GiB ulimit compile-step-imi atuuppoq, kisianni run 48509306333-mi runtime-step-imut ilanngunneqarsimanngilaq; measured peak RSS 619924 KiB-uvoq. Workflow maanna iluarsineqarpoq: runtime-step aamma 3 GiB ulimit atussaaq. Workflow-file kisimi allanngortinneqarmat, taanna nammineq triggerinngilaq; gate uteqqinneqanngilaq.

Stage1 suli OPEN/NOT_ACCEPTED-uvoq. Catalog 64 suli PENDING; freeze imaluunniit independent approval pinngilaq. Oqaasileriffik saaffigineqanngilaq. ASIC, Stage2, main, merge imaluunniit release ingerlanneqanngilaq.

## Misilitsissut tulleq

Oracle-p nutaamik high-load input-imik toqqarpaa: c=-15039004, t=-15080671. Expected tuple: ukioq 4990, cutlet 13, ulloq 217, qaammat 43, ulloq 106. Geometry: 5738 ullut, 47 qaammat, 136302 H-records, target position 5288; root aamma rank 31260 bits. Tamanna bound iluani high-load candidate-uvoq, worst-case tamakkiisumik uppernarsaanertut naatsorsorneqassanngilaq. Native misilitsissut immikkut QA-run-imi, 3 GiB runtime cap aamma 2400 s timeout atorlugit ingerlanneqassaaq. Signed64 domain allanngortinneqassanngilaq.
