# QA izole — doubman ak soustraksyon desandan

Pake sa a teste, apa de pwodiksyon, metòd pou jwenn rès la lè nou bati miltip \(M,2M,4M,\ldots\), epi soustrè yo nan lòd desandan.

- `double_subtract.lua` se aplikasyon QA a sèlman.
- `tests.lua` konpare aplikasyon an ak `BigInt.mod`, `LegacySave`, `SavePatch`, epi verifye tras ak konpòtman PATCH 13.
- `verify_model.py` se yon modèl endepandan Python ki sèvi ak `int % int` kòm oracle.
- `CONTRACT.md` defini antre, sòti, siy, SAVE, tras ak limit.
- `RESULTS.md` se dosye rezilta ak limit verifikasyon aktyèl yo.

## P02 · 13 desanm 2026

Gade [odit aktyèl la](ODIT_P02_20261213.md) pou sous orijinal la, limit ansyen ZIP la ak kontwòl repwodiktib yo. `chenn_qa.lua` prepare yon nouvo konparezon. Sèlman sentaks li verifye. `prevol.py` tcheke limit pwosesis Python an ansanm ak modèl ak analiz sentaks yo.

Ansyen tès izole yo deja gen rezilta. Pa relanse yo. Pa enpòte okenn modil QA nan `src/`.
