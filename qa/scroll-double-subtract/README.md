# QA izole — doubman ak soustraksyon desandan

Pake sa a teste, apa de pwodiksyon, metòd pou jwenn rès la lè nou bati miltip \(M,2M,4M,\ldots\), epi soustrè yo nan lòd desandan.

- \`double_subtract.lua\` se aplikasyon QA a sèlman.
- \`tests.lua\` konpare aplikasyon an ak \`BigInt.mod\`, \`LegacySave\`, \`SavePatch\`, epi verifye tras ak konpòtman PATCH 13.
- \`verify_model.py\` se yon modèl endepandan Python ki sèvi ak \`int % int\` kòm oracle.
- \`CONTRACT.md\` defini antre, sòti, siy, SAVE, tras ak limit.
- \`RESULTS.md\` se dosye rezilta ak limit verifikasyon aktyèl yo.

## Egzekisyon lokal limite

Sou yon anviwònman ki gen Lua 5.3:

\`\`\`sh
lua5.3 qa/scroll-double-subtract/tests.lua .
python3 qa/scroll-double-subtract/verify_model.py
\`\`\`

Sa yo se tès izole pou modil QA a; yo pa lanse konvètisè konplè a, CI, Soak oswa Native. Pa enpòte modil sa a nan \`src/\`.
