# ምዕራፍ 1 — Zech በክፍል (2026-12-13)

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ሰማዕተ ቀዳማይ

- HEAD: 4401ec0582c1b66890a18b99b69a8963e968456e
- CI 48994575982: 28/28 completed/success; job 150696655091።
- artifact 16626446979: 18749841 B; SHA256 24be1808dcc5730b63c0b9ecb73251ecb32202cd1d2e0290292a04561edb85c3። CRC 39/39; SHA256SUMS 38/38; SOURCE_SHA; 21/21 ምንጭ፡ 7/7 JSON ተአጽንዖ ምስለ Git blob።
- https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48994575982/artifacts/16626446979
- ኪዳን ዘቀዳማይ፡ [V32_TX_20261212.md](V32_TX_20261212.md)።

## ስሌት ወፍትነት

n=p−1; h=n/2; g ሥር፡ g^h=−1 mod p። አስተዳሉ Z[d]=log_g(1+g^d) ለ0≤d<h፤ ዕቀብ d በክፍለ ሐውልት D በአሐተ ጊዜ። ምርመራ x=g^e ወp−x በሕብረት፡ e ወe+h። ለd=h ድምር ዜሮ፤ ለd>h ውላጤ ወንሳእ n−d። ዝክር ዘዝንቱ ስሌት፡ n+2w+7974 B; w=min(n,floor((98134−7974−n−4096)/2))። 4096 B ወሰን ዘተኀርየ ለፍትነት፡ አኮ ሰማዕተ ምሉእ SRAM። ድኅረ ምጥፋአ D፡ F[0..5778] በ11558 B። ለp≤5778 አልተወለጠም።

| mode | መጠን p | ብዝኃ ክፍላት | scanMul | ዝክር B |
|---|---:|---:|---:|---:|
| 0 | 5785 | 27260 | 1832663351 | 89878 |
| 1 | 5785 | 27260 | 1255152250 | 89878 |
| 2 | 5785 | 13675 | 717933134 | 94038 |

100130048 Z በነፍስ ወከፍ mode። rootTrial=236654; rootPowers=37821; rootMul=732194; init=333821659; writes=reads=267111556። ዝ ቍጽረ ግብር በምሉእ ዝርዝር p፡ አኮ ዋጋ ዘተኀርዩ q፡ አኮ T ዘSM83። ለሠለስቱ mode 17355 መስመራት ምሉአን ተረክቡ፤ መጸበይ ዘግብር ተቋረጸ በወሰነ ጊዜ፡ exit 0 ኢተጸንዐ። አልቦ PASS ለዝንቱ ምሉእ ግብር። ቀዳማይ ፍትነተ 2 ስልት፡ 11570 መስመራት፡ ተፈጸመ።

- sm83_v32_zech_segment.txt SHA256 723ac361ace23c159685f00ebc1329315013a609e0d109daeddd6a2d624682cf
- zech_segment.txt SHA256 1c6820d2e1efbd23d593ca0bb0bc01c9f0fe07d9a8c77f5497a29bc41162e31c
- sm83_v32_zech_segment_qa.json SHA256 2e977f9b19df7b121a4bf7837918d8028d91925edd4f6938f12c4455160630e8
- SM83-Zech-20261213-evidence.zip SHA256 f6f7d938b7da1e2b2c53054d5821175f77cae0a823e22a090167010e0306967b

## ፍሬ ዘተአጽንዐ

Python QA exit 0፡ 14 p፡ 2656/2656 event_count፡ 1012/1012 DOT.txt። 5360313 ድምራት፡ 6060 zeroInput፡ 371 cancel፡ 5353882 zRead። CRT 1990/2231 q፡ 6634+6634=13268 ትራፋት፤ 11 p ለነፍስ ወከፍ ምእትው ተተክኡ በፍሬ ሐዲስ፡ ካልኦት እም INVERSE.txt ዘቀዳማይ። 0<N≤B<M ተጸንዐ። እሉ ኢኮኑ ምሉእ Zech-DOT በኵሉ p።
- residuesSHA256: 92c0455d0d9b29f3eda210929e876732c664587b7b91fa044c6507d421619871
- S1252 countSHA256: 6814cd24a82c70a1cfc8746dad6094c683f542b0d06eff92d38a1a514f5ef55e
- L5778 countSHA256: c1f3717b130c67081d043b6c562fa61002cabe880e39fb6974b60ee9f4978bc0

## መልሰ ፍትነት

አውጽእ ጥማር 16626446979 ውስተ ማኅደር። አንብብ ምንጨ ፍትነት እም tests።

~~~sh
g++ -O3 -std=c++17 tests/sm83_v32_zech_segment.cpp -o /tmp/sm83_zech_segment
timeout 300s /tmp/sm83_zech_segment > /tmp/sm83_zech_segment.txt
PYTHONPATH=/path/to/extracted/artifact timeout 120s python -B tests/sm83_v32_zech_segment_qa.py /path/to/extracted/artifact
~~~

## ኵነት ወNEXT

ምዕራፍ 1 ዘተርኅወ። አልቦ ፍርደ Native፡ አልቦ ውላጤ ሥርዓተ ምንጭ። አጽንዕ exit 0 ለምሉእ ፍትነት በወሰነ ጊዜ። ቈጽር ዋጋ ዘምስናየ Z፡ F፡ ምስናየ ሥር፡ ንባበ Z፡ ድምረ ወምንሳአ፡ ዜሮ፡ ምምላሰ ኃይል፡ ወምሕባረ ወገን፤ አነጻጽር ለኵሉ p,u፡ ምርጫ ዘq፡ M>B፡ p^e≤65535፡ 98134 B፡ 8426880000 T፡ 120000 frames። ዕቀብ p≤5778። ወሰን ዝክር ኢተጸንዐ ለምሉእ ግብር፡ ወልክዐ T ገና። ምዕራፍ 2 ኢተርኅወ።
