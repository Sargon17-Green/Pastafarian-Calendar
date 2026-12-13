# Gate-it ungasissusaasa eqqaamaneqarnerat

2026-12-13 · PC-BRANCH-SYSTEMVERILOG-KALAALLISUT · Stage1 OPEN/NOT_ACCEPTED.

## Uppernarsaatit

[Misiliineq 49103818587](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49103818587/job/151047744782) ataasiarluni ingerlanneqarpoq. HEAD `ad4b14cd8d0fa4975ed2765b9bfa7a79ae7eb932`. Icarus 12.0, Node 22.23.5. [ZIP 16672210329](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49103818587/artifacts/16672210329) 10 507 byte. SHA-256 `f6183b2b79dba0b5399c8f5e4355b85d6362e3a3a3490f5a2e7717702d22843a` GitHub-ip nalunaarsugaanut aamma toqqorsinermi kisitsimmut naapertuuppoq. CRC 12/12, HEAD aamma aallaaviit 13/13 misissorneqarput. Misiliinerni marlunni sananeqarnerat ingerlanneqarnertillu tamarmik 0-mik naammassipput. Piffissamut killiliussat 60 s aamma 240 s, VM 3 GiB.

[QA-mi allannguut](../qa/cursor-stage1/cursor.patch) assilinerinnarmut ikkunneqarpoq. RTL atorneqartoq allanngortinneqanngilaq. Oqaatsit pillugit misissuineq immikkut ingerlanneqarpoq. H45, H11, join25007, linked20763, Month aamma Wide Date uteqqinneqanngillat.

## Killeqarfik iluarsisaq

[Siusinnerusukkut naatsorsuinermi](STAGE1_SIGNED64_CURSOR_BOUND_AUDIT_20261213.md) `ceil(55778/42)=1329` ullormut t-mut anngunnissamut naammappoq. Ukiup killeqarfiinut kisimi naammanngilaq. Assersuutigalugu ungasissutsit tamarmik 42-uppata 1328·42 < 55778 ≤ 1465·42, 137·42 = 5754. Ukioq taamatut inissisimasoq +1400 qaangissagaluarpaa. Tamanna ungasissutsinut periarfissanut assersuutaavoq. G piviusoq allaaneruvoq.

- §O naapertorlugu ungasissutsit tamaasa immikkoortillugit JS-imi naatsorsorpavut. G(0)=F. Ukiup aallartiffia a naaneratalu b akornanni a < t ≤ b aamma b−a ≤ 5778. Taamaattumik killeqarfiit F±61556 iluanniipput.
- §Q-mi c±5778 F±55778 iluaniippoq. §R-imi siumut ingerlaarnermi aallarfiusoq t-mit siusinneruvoq, utimullu ingerlaarnermi t-mit siusinnerunngilaq. Killeqarfiup t-mut qanilliartornerani c aamma t akornanniiginnassaaq. Tamatumani periarfissanik misissuiffik F±61556 iluanniiginnassaaq. Killeqarfiup avataani G siulleq ilanngunneqassaaq.
- F-imut sanilliullugit G(−123)−F = −61826, G(−122)−F = −61100, G(115)−F = 60757 aamma G(116)−F = 61566. G qaffakkiartortuarmat ukiup toqqakkap indeksii **−122…115**, qinaasup aqqusaarisinnaasai **−123…116**. Siornatigut apeqqutaasimasup kingorna aallaqqinnermi aamma killeqarfiup iluaniippoq.
- Python-imi c 100 001-it tamaasa pillugit §Q-mi misissugassat killeqarfii kisippavut. Avataaniittut marluk ilanngullugit annerpaamik 28-t, inissaqartitsineq 278. Tamanut atuuppoq killeqarfimmut uppernarsaat. P(c,t) tamarmiusoq 11 155 811 557-riarlugu naatsorsorneqanngilaq.

## Eqqaamanninneq

G(i) aamma G(i±1) akornanni indeksip absolutværdi-migut annerusup ilisarnaataa ilanngullugu toqqorneqarpoq. §O-mi `(F,F+i)`, 1, 1 aamma 922 allanngunngillat. Indeksi tamarmi 64 bit-imik, ungasissuseq 10 bit-imik, uppernarsaat 1 bit-imik toqqorneqarput. Inissat 256-it, katillugit 19 200 bit. Toqqorsivik aallartinnerani atuussinnaasunik imaqanngilaq. Eqqortumik naatsorsorneqareersut 42…963 kisimik toqqorneqarsinnaapput. Inissaq 8 bit atorlugit nassaarineqassaaq. Indeksi tamarmi naapertuuppat aatsaat atorneqaqqissaaq. Taamaattumik 256-imik assigiinngissuteqartut paarlaanneqarsinnaanngillat. Indeksit −123…−1 aamma 1…116 katillugit 239-it inissaq ataaseq ataatsimoorutinngilaat.

Siulleq G(0) eqqortuuvoq. Indeksimi ataatsimi ungasissuseq naatsorsoreeraanni aqqut taanna illuatungaanit aamma taama ungasitsigaaq. Eqqaamasap atorneqarnissaa ilanngussinermut ilanngaanermulluunniit sunniuteqanngilaq. Taamaalilluni alloriarneq ataaseq eqqortuugaangat tulleq aamma eqqortuuvoq. Misiliinermi −132 → +132 → −132 ingerlatillugu, G(0)-miit aallarluni tassungalu uterluni, alloriarnerit 792/792 eqqortuupput. Eqqaamasat 519, naatsorsukkat 273, taakkunannga inissamik allamit atorneqareersumik taarsiinerit 18. Aallarteqqinnermi eqqaamasat atorunnaarput, ingerlasumillu unitsitsineq misilinneqarpoq.

## Ukiup naatsorsornera

Apeqqutit tulleriipput. Eqqaamasat apeqqutit akornanni attatiinnarneqarput. Ukioq, indeksit, ullut killeqarfii aamma killeqarfiit tamarmik ukiup aallartiffianut sanilliullugit misilinneqarput. Aallaaviusoq allannguutitalillu immikkoortillugit ingerlanneqarput. Marluullutik killiliussat avataanni apeqqutit marluk itigartippaat.

| c−F | t−F | Ukioq | Indeksit | Alloriarnerit | Nutaamik naatsorsukkat | Nikinnerit siornatigut | Nikinnerit QA-mi |
|---:|---:|---:|---|---:|---:|---:|---:|
| −50000 | 55778 | 5026 | 102…111 | 534 | 224 | 147714 | 73848 |
| 50000 | −55778 | 4976 | −115…−109 | 442 | 10 | 124789 | 21551 |
| 50000 | 55778 | 5002 | 102…110 | 268 | 0 | 77161 | 13109 |
| −50000 | −55778 | 4998 | −119…−111 | 291 | 1 | 82833 | 13524 |
| 73 | −55555 | 4986 | −114…−108 | 367 | 0 | 104388 | 16675 |
| 73 | −55555 | 4986 | −114…−108 | 366 | 0 | 104145 | 16671 |
| **Katillugit** | | | | **2268** | **235** | **641030** | **155378** |

Nikingassut apeqqutini tamani `240 × eqqaamasat − alloriarnerit`-imut naapertuuppoq. Nalunaaquttap nikinneri taamaallaat sanilliunneqarput. Piffissaq tamarmiusoq aallaaviusumi 48.66 s, RSS 8792 KiB. QA-mi 13.16 s, RSS 9112 KiB, tassani alloriarnerit 792 immikkut ilanngunneqarput.

## Misissuinermik uteqqiineq

ZIP-i tigoreerlugu `python3 scripts/verify_stage1_cursor_receipt.py run.zip` atorlugu misissorneqarsinnaavoq. ZIP-ip imai toqqorsivimmut immikkut ammarneqarpata `node --max-old-space-size=256 qa/cursor-stage1/verify.cjs proof` aamma atorneqarsinnaavoq, proof toqqorsiviuppat. ZIP-i naalisagaq itigartinneqarpoq.

## Signed64

Inissamit nutaamit siumut ingerlaannarnermi ungasissutsit tamarmik siullermeertumik naatsorsorneqassapput. Toqqorsivik misissorlugu alloriarnermut ataatsimut nikinnerit ataatsimik ilassapput. Signed64-ip isuinut G(0)-miit alloriarnerit minnerpaamik 9.57·10^15-it suli pisariaqarput. §R-imi ukiut ataasiakkaarlugit aamma ingerlaartoqassaaq. Tamanna Signed64-imut tamarmut aaqqiissutaanngilaq. Killeqarfiit piiaannarneqassanngillat. Misiligassaq tulleq tassaavoq §O-mi ungasissutsit assigiinngitsut naatsorsorneqarnerisa ataatsikkut ingerlanneqarsinnaanerannik misissuineq, inernerit tulleriinnerat, §R aamma killiliussat allanngortinnagit. Ukiup naatsorsorneqarnerata sukkanerulernera inernerit tallimat tamarmik sukkanerulernerannik uppernarsaataanngilaq.
