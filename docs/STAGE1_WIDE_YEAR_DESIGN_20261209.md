# B — Ukiup naatsorsorneqarnerata nutaamik ilusilersorneqarnera (2026-12-09)

## Killiliussat

Suliniummik piginnittup B toqqarpaa: production RTL-imi fields tallimat tamarmik naatsorsorneqassapput. c,t ports signed64-bit; input domain killiligaavoq. Stage1 OPEN/NOT_ACCEPTED.
Creation domain F±50000; target domain F±55778; selected year gate index −1400..+1400.
Sauce 69-bit nutaaq HEAD a9c0730785547df8707edc015f9850d9e808ef6b; Native run 48367435007 suli uppernarsarneqassaaq.

F=-15055671, gap 42..963, ukioq 252..5778 ullut.
- `|G(i)| <= 963*|i|+|F|`; 69-bit signed gate day; index signed64.
- `|t-c| <= 105778` ullut; subtraction signed70-imi naatsorsorneqassaaq. Signed64 port format full signed64 input domain-imik isumaqanngilaq.
- Sauce: 69-bit input-imi day_count < 2^70; sum_days < 2^71; init x < 2^75, x*x < 2^150. Stones, drops, bowls SAVE kingorna <= 2^127-1. Stir/post-stir u < 2^131; u*u + 7*B*B < 2^263. 384-bit naatsorsuutit naammattumik inissaqarput. Pineqartoq width proof, Native PASS-imut taarsiutaanngilaq.
- Ukiup kisitsisaa 5000 aallaavigalugu: `|y| <= floor((2^64-1)/252)+5002 = 73201365371868302`. signed64 naammappoq.
- Ukiup killiffii t±5778 iluani; 69-bit opening_day/closing_day. Difference wide, 1..5778 aatsaat uppernarsarneqareerpat 13-bit.
- Gate-it c±5778 iluani: `floor(11556/42)+1=276`; avataani killiffiit marluk ilanngullugit 278. Ukioq ataaseq: annerpaamik 137 gap, gate-it 138.

## Suliassat tullii

1. Gate cursor F-imit c-mut ingerlatillugu. c±5778 window-imi 278 record-inik amerlanerpaamik toqqorsivik; record = signed64 index + signed69 day. Sentinels ilanngullugit. Window-ip index-ia contiguous, monotonic.
2. Ukiut 5000 kandidatit: a<c<=b, b-a>=6, G(b)-G(a)<=5778. Toqqorsivik atorlugu pair-it naatsorsukkit, histogram 0..5778. Pairs order = length, a, b (RTL pisoqaq naapertorlugu). Choice label10, Sauce(c,c).
3. t ukiup iluaniippat G(a)<t<=G(b), naammassivoq. t>G(b) taava label11, Sauce(c,G(b)), b+6..b+137 eligible closing indices. t<=G(a) taava label12, Sauce(c,G(a)), a-6..a-137 eligible opening indices. Rank isuma allanngortinneqassanngilaq. Window siumut/utimullu nuutsinneqarsinnaavoq; gate cursor-ip killiffianut naapertuuttumik, gate-it pisariaqartinneqartut kisimik toqqorsivimmi.
4. Year result signed64; opening/closing signed69; Cutlet/Month/Rank-p ulluinut wide Sauce, H/lex allanngortinneqassanngillat taamaallaat width audit naammassippat.
5. QA: F-ip eqqaani oracle, initial pair histogram/rank, direction changes, sentinels, signed64 edges synthetic cursor fixtures QA-mi taamaallaat. Production-mi fixture, host gate value, oracle import imaluunniit expected result atorneqassanngilaq. Endpoint date acceptance Native-mi immikkut.

## Piffissaq

Creation/target input bounds gate cursor-ip full signed64 endpoint-imut ingerlaarnissaa pisariaarutsippaat. Creation F±50000; target F±55778; Cutlet selected year index −1400..+1400. Wide Year invalid bounds itigartittarpai; Wide Cutlet index bound aamma uppernarsarpaa. 278-gate local window-imi memory bound tassaavoq storage limit, full-domain performance guarantee-iunngilaq. CI runtimes naammassineqartut taamaallaat test vectors-imut atuupput; allatigut worst-case runtime suli uppernarsarneqanngilaq. Full signed64 input values bounds avataaniittut akuersissutigineqanngillat.
Main, ASIC/Stage2, merge/release allanngortinneqassanngillat.
