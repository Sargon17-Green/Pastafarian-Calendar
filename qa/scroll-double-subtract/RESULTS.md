# Rezilta odit QA izole

> **Mizajou 13 desanm 2026.** [Odit aktyèl la](ODIT_P02_20261213.md) konfime tèks orijinal la, distenge antre negatif ak soustraksyon epi esplike poukisa limit 16 MiB ansyen egzekisyon an poko verifye. Nou konsève rapò ki te la anvan an anba a.

## Eta

- Modèl Python endepandan: **PASS**, 5,159 ka.
- Tès Lua izole: **PASS**, Lua 5.3.6, 172 ka ak 60 pozisyon repons PATCH 13; \`stderr\` vid, kòd sòti 0.
- Lua 5.3.6 ak bibliyotèk li yo te telechaje kòm pakè Ubuntu epi ekstrè nan \`/tmp\`; pa gen enstalasyon pèmanan.
- Yon workflow otomatik GitHub Actions, **Canonical Names Lock**, te deklanche pa premye push branch la: run \`49097346383\`, \`completed/success\`. Se sèlman travay \`verify\` ki te egzekite; tout travay Lua Stage yo te \`skipped\`.
- Pa t gen suite CI konplè, Native konvètisè oswa Soak.
- Chanjman nan \`src/\`: **Okenn**.
- Akseptasyon pwodiksyon P02: **PA AKSEPTE**.

## Rezilta modèl Python

\`verify_model.py\` konpare metòd doubman/soustraksyon an ak \`int % int\`, epi verifye tras chak etap:

- 5,159 ka total: 27 ka limit ak siy pou \(M\), 132 ka ak divizè jeneral, 5,000 ka owaza repwodiktib.
- 17,825,844 miltip doubman konstwi.
- 8,915,729 soustraksyon aktyèl.
- 2 divizè ki pa pozitif rejte.
- 60 pozisyon repons SAVE ki soti nan chèn PATCH 13 konpare ak règ aktyèl la.
- Gwo sote rejè PATCH 13: \(85,070,591,730,234,615,865,843,651,857,942,052,862\), pi gran pase \(2^{64}\); repons aksepte ak rank la egal \(N=2^{126}+1\).

Tout ka yo satisfè rès Eklidyen an, lòd doubman an, tras soustraksyon an ak règ SAVE zewo-a-\(M\).

## Rezilta Lua 5.3.6

Kopi travay la te verifye sou HEAD \`1dad94b502776bda38d8b34f8fa476540371455d\`. Tout sis blob sous yo te matche egzakteman ak SHA ki te fikse yo. Tès Lua a te retounen:

\`\`\`
PASS QA doubman/soustraksyon; ka=172; pozisyon PATCH13=60; gwo rejè=85070591730234615865843651857942052862
EXIT=0
STDERR_BYTES=0
\`\`\`

Limit egzekisyon: 30 segonn CPU, 512 MiB memwa vityèl, 16 MiB limit dosye, 60 segonn tan miray. Pa t gen ekzekisyon konvètisè konplè.

Pakè rezilta a nan Downloads:

- Fichye: \`PC_LUA_SCROLL_DOUBLE_SUBTRACT_QA_20261213_1dad94b5/results.zip\`
- SHA-256: \`6207103dcfbeb0a6d397df12c23f1b3f7dc10496471b7fa2d593349a6fcba798\`
- \`SHA256SUMS\`, \`run.log.sha256\` ak \`results.zip.sha256\` te verifye; achiv la te pase tès CRC ZIP anvan li te make kòm fini.

## Kadna sous

SHA blob Git ki te li sou branch sous la, baz komèt \`02c0489360fcdd7f3060652ef870c2dbaffb2c0d\). Menm valè yo te verifye ankò nan kopi WSL la:

| Fichye | Git blob SHA |
|---|---|
| \`src/bigint.lua\` | \`fcff58bcaaf8bb3f205e7a9c624a51069c0e5a5d\` |
| \`src/legacy_save.lua\` | \`86d8bee9f0976c6f0394de96bf0d23d31c505ecd\` |
| \`src/save_patch.lua\` | \`b7231f86ff8503bc9649cf1225b8c80c928d8798\` |
| \`src/short_choice_patch.lua\` | \`c15a61d8c75f2312816bdc1beab3603cf3af4636\` |
| \`src/legacy_biased_choice.lua\` | \`5145cbba53bd8a98e8b48c649b69a214fba24dff\` |
| \`src/monster_base.lua\` | \`7e2ca2cb8b79169a5d0bfa89ab7f7e5d145a5f12\` |

## Limit ki rete

Paj Blogspot angle la ak paj orijinal la pa t aksesib nan zouti lekti ki disponib yo. Kontra a limite ak règ ki transkri nan checkpoint aktyèl la; pa gen reklamasyon verifikasyon mo-pa-mo tèks Woulo a.

PASS sa a limite ak modèl Python ak QA Lua izole a. Li pa aksepte yon etap konplè, Native, pwodiksyon oswa tout P02.
