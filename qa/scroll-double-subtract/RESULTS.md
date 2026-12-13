# Rezilta odit QA izole

## Eta

- Modèl Python endepandan: **PASS**.
- Tès Lua yo: **PREPARE, PA EGZEKITE**; pa gen Lua 5.3 nan anviwònman egzekisyon sa a.
- Yon workflow otomatik GitHub Actions, **Canonical Names Lock**, te deklanche pa push branch la: run \`49097346383\`, \`completed/success\`.
- Nan workflow sa a, sèlman travay \`verify\` te egzekite epi li te pase; tout travay Lua Stage yo te \`skipped\`. Pa t gen suite Lua konplè, Native konvètisè oswa Soak.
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

## Kadna sous anvan travay QA a

SHA blob Git ki te li sou branch sous la, baz komèt \`02c0489360fcdd7f3060652ef870c2dbaffb2c0d\`:

| Fichye | Git blob SHA |
|---|---|
| \`src/bigint.lua\` | \`fcff58bcaaf8bb3f205e7a9c624a51069c0e5a5d\` |
| \`src/legacy_save.lua\` | \`86d8bee9f0976c6f0394de96bf0d23d31c505ecd\` |
| \`src/save_patch.lua\` | \`b7231f86ff8503bc9649cf1225b8c80c928d8798\` |
| \`src/short_choice_patch.lua\` | \`c15a61d8c75f2312816bdc1beab3603cf3af4636\` |
| \`src/legacy_biased_choice.lua\` | \`5145cbba53bd8a98e8b48c649b69a214fba24dff\` |

## Limit ki rete

Paj Blogspot angle la ak paj orijinal la pa t aksesib nan zouti lekti ki disponib yo. Kontra a limite ak règ ki transkri nan checkpoint aktyèl la; pa gen reklamasyon verifikasyon mo-pa-mo tèks Woulo a.

Paske pa gen entèprèt Lua 5.3 nan anviwònman sa a, pa gen rezilta pou sentaks oswa egzekisyon modil Lua a. Tès Lua yo egziste pou yon ekzekisyon izole pita; yo pa ranplase verifikasyon an nan runtime reyèl la. Pa gen reklamasyon ke yon etap, Native, pwodiksyon oswa tout P02 aksepte.
