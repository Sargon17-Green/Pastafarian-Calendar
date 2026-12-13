# Signed64 gate-cursor iteration audit — 2026-12-13

## Code-ip killiffia

Misissorneqartut HEAD `babf2fa1aae885336ff41db810a59fd28c79e4d2`-imi:

- [`pcal_gate_cursor_wide.sv`](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/babf2fa1aae885336ff41db810a59fd28c79e4d2/rtl/pcal_gate_cursor_wide.sv)
- [`pcal_year_engine_wide.sv`](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/babf2fa1aae885336ff41db810a59fd28c79e4d2/rtl/pcal_year_engine_wide.sv)
- [`pcal_cutlet_engine_wide.sv`](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/babf2fa1aae885336ff41db810a59fd28c79e4d2/rtl/pcal_cutlet_engine_wide.sv)

Gate cursor-imi Foundation day `F=-15,055,671`-imit aallartittoq, gate-gap `41 + choice_rank`-itut naatsorsorneqartarpoq. Choice rank 1-imiit 922-mut killilerneqarpoq:

[
42 \leq g(i) \leq 963
]

Cursor-ip gate ataasiakkaarlugit ingerlaarnerani `cursor_index` aamma `cursor_day` tamarmik iteration-imut ataatsimut ataatsimik alloriartarput. Gap-ip nalinga index-imut/sauce/choice inerneranut attuumassuteqarpoq; constant step-inngilaq.

## Signed64 endpoint-it naatsorsorneri

`INT64_MIN=-9,223,372,036,854,775,808` aamma `INT64_MAX=9,223,372,036,854,775,807` atorlugit:

| Uuttuut | Positive endpoint | Negative endpoint |
|---|---:|---:|
| F-imit ungasissuseq | 9,223,372,036,869,831,478 | 9,223,372,036,839,720,137 |
| Gap 963 tamatigut angussagaluarpat minnerpaamik iteration | 9,577,748,740,259,431 | 9,577,748,740,228,163 |
| Gap 42 tamatigut angussagaluarpat worst-case iteration | 219,604,096,115,948,369 | 219,604,096,115,231,432 |

RTL-imi cursor limit `220,000,000,000,000,000`-uvoq. Worst-case bound-ip qaangerneqannginneranut margin:

- Positive: 395,903,884,051,631 iteration.
- Negative: 395,903,884,768,568 iteration.

Taamaattumik cursor LIMIT mathematically signed64 endpoint-it angunissaannut naammappoq, gap-minimum 42 upper-bound-itut atuutsillugu.

69-bit `cursor_day`-ip worst-case displacement at limit:

[
220,000,000,000,000,000 \times 963
=211,860,000,000,000,000,000
]

69-bit signed positive maximum `295,147,905,179,352,825,855`-imit mikineruvoq. Width bound naammappoq.

## Iteration reduction pillugu aalajangiineq

`ceil(distance/963)` taamaallaat minimum iteration count-imut lower bound-iuvoq. Guarantee-uvoq iteration count taanna naammattoqanngilaq. Gap-ip 42–963 akornanni index-imiit index-imut allanngornera pissutigalugu 963 ullunik constant step-imik skip-ahead-qarneq gate positions eqqortut annaassavai.

Gate index `n`-ip ullua prefix sum-ikkut aatsaat eqqortumik pissarsiarineqarsinnaavoq:

[
D(n)=F+\sum_{i=1}^{n}g(i)
]

Current RTL-imi exact prefix-sum formula, proven periodicity imaluunniit verified jump-ahead table soqanngilaq. Taamaattumik 963 divisor atorlugu index estimate imaluunniit constant jump exact algorithm-inngilaq.

Worst-case bound LIMIT-ip iluaniippoq, kisianni best-case-immaalluunniit signed64 endpoint-imut minnerpaamik `9.58×10^15` sequential gate transitions pisariaqarput. 100 MHz clock-imi transition-imut ataatsimut clock cycle ataasiinnaq pisariaqaraluarpat, tamanna minnerpaamik 3.04 ukiut missaaniissaaq; tamanna theoretical lower bound kisiat, measured runtime-inngilaq. Actual sauce/choice latency annertuneruvoq.

## Bounded QA domain aamma full signed64 assigiinngissutaat

Current year engine:

- Creation day: `F±50,000`.
- Target day: `F±55,778`.
- Maximum year geometry: 5,778 days.
- Cutlet gate-index bounds: `±1400`.

Gap minimum 42 atorlugu:

[
\lceil 55,778/42 \rceil=1,329 < 1,400
]

Taamaattumik ±1400 bound current bounded QA domain-imut naammappoq. Tamanna full signed64 input domain-imut uppernarsaataanngilaq. Year engine-ip input guards F±50,000/F±55,778 suli atuupput; cutlet engine-ip ±1400 guard-ia aamma atuuppoq.

## Inerneq

1. Cursor `LIMIT=2.2×10^17` mathematically signed64 endpoints-imut worst-case gate-count bound-ip iluaniippoq.
2. Tamanna iteration reduction-inngilaq; sequential walk suli O(n)-iuvoq.
3. `963`-imik divide-erluni gate index skip-erlugu ingerlaarneq mathematically valid-inngilaq.
4. Practical full signed64 production support uppernarsarneqanngilaq.
5. Exact prefix-sum/jump-ahead formula, proven period imaluunniit equivalent exact block-sum algorithm pisariaqarpoq. Taakkua arlaannaalluunniit HEAD-imi implementerneqarlunilu verified-ernikuunngilaq.

RTL allanngortinneqanngilaq. Native accepted tests uteqqinneqanngillat. Stage1 OPEN/NOT_ACCEPTED; Stage2/main/merge/release pinngillat.
